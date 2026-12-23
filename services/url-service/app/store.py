import os
from datetime import datetime, timezone
from typing import Any

PROVIDER = os.getenv("DATABASE_PROVIDER", "memory").lower()
_memory: dict[str, dict[str, Any]] = {}

def _now() -> str:
    return datetime.now(timezone.utc).isoformat()

class Store:
    def __init__(self):
        self.provider = PROVIDER
        self._container = None
        self._table = None
        if self.provider == "cosmos":
            from azure.cosmos import CosmosClient, PartitionKey
            endpoint = os.environ["COSMOS_ENDPOINT"]
            key = os.environ["COSMOS_KEY"]
            client = CosmosClient(endpoint, credential=key)
            db = client.create_database_if_not_exists(os.getenv("COSMOS_DATABASE", "urlshortener"))
            self._container = db.create_container_if_not_exists(
                id=os.getenv("COSMOS_CONTAINER", "records"),
                partition_key=PartitionKey(path="/pk"),
                offer_throughput=400
            )
        elif self.provider == "dynamodb":
            import boto3
            dynamodb = boto3.resource("dynamodb", region_name=os.getenv("AWS_REGION", "eu-west-2"))
            self._table = dynamodb.Table(os.getenv("DYNAMODB_TABLE", "url-shortener-records"))
        elif self.provider != "memory":
            raise ValueError("DATABASE_PROVIDER must be memory, cosmos, or dynamodb")

    def put(self, item: dict[str, Any]) -> None:
        item = {**item, "created_at": item.get("created_at", _now())}
        if self.provider == "memory":
            _memory[item["id"]] = item
        elif self.provider == "cosmos":
            self._container.upsert_item(item)
        else:
            self._table.put_item(Item=item)

    def get(self, item_id: str) -> dict[str, Any] | None:
        if self.provider == "memory":
            return _memory.get(item_id)
        if self.provider == "cosmos":
            try:
                return self._container.read_item(item=item_id, partition_key=item_id)
            except Exception:
                return None
        try:
            return self._table.get_item(Key={"pk": item_id}).get("Item")
        except Exception:
            return None

    def all_items(self, kind: str) -> list[dict[str, Any]]:
        if self.provider == "memory":
            return [v for v in _memory.values() if v.get("kind") == kind]
        if self.provider == "cosmos":
            query = "SELECT * FROM c WHERE c.kind = @kind"
            return list(self._container.query_items(
                query=query, parameters=[{"name": "@kind", "value": kind}],
                enable_cross_partition_query=True
            ))
        response = self._table.scan()
        items = response.get("Items", [])
        while response.get("LastEvaluatedKey"):
            response = self._table.scan(ExclusiveStartKey=response["LastEvaluatedKey"])
            items.extend(response.get("Items", []))
        return [v for v in items if v.get("kind") == kind]

store = Store()
