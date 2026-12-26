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
        self._urls = None
        self._clicks = None
        self._table = None

        if self.provider == "cosmos":
            from azure.cosmos import CosmosClient
            from azure.identity import DefaultAzureCredential

            endpoint = os.environ["COSMOS_ENDPOINT"]
            database_name = os.getenv("COSMOS_DATABASE", "linkforge")

            credential = DefaultAzureCredential()
            client = CosmosClient(endpoint, credential=credential)

            database = client.get_database_client(database_name)

            self._urls = database.get_container_client(
                os.getenv("COSMOS_URLS_CONTAINER", "url")
            )

            self._clicks = database.get_container_client(
                os.getenv("COSMOS_CLICKS_CONTAINER", "clicks")
            )

        elif self.provider == "dynamodb":
            import boto3

            dynamodb = boto3.resource(
                "dynamodb",
                region_name=os.getenv("AWS_REGION", "eu-west-2")
            )
            self._table = dynamodb.Table(
                os.getenv("DYNAMODB_TABLE", "url-shortener-records")
            )

        elif self.provider != "memory":
            raise ValueError(
                "DATABASE_PROVIDER must be memory, cosmos, or dynamodb"
            )

    def put(self, item: dict[str, Any]) -> None:
        item = {**item, "created_at": item.get("created_at", _now())}

        if self.provider == "memory":
            _memory[item["id"]] = item

        elif self.provider == "cosmos":
            item["shortCode"] = item.get(
                "shortCode", item.get("code")
            )

            if not item["shortCode"]:
                raise ValueError("Cosmos DB item requires a shortCode")

            if item.get("kind") == "url":
                self._urls.upsert_item(item)

            elif item.get("kind") == "click":
                self._clicks.upsert_item(item)

            else:
                raise ValueError("Cosmos DB item kind must be url or click")

        else:
            self._table.put_item(Item=item)

    def get(self, item_id: str) -> dict[str, Any] | None:
        if self.provider == "memory":
            return _memory.get(item_id)

        if self.provider == "cosmos":
            from azure.cosmos.exceptions import CosmosResourceNotFoundError

            if not item_id.startswith("url#"):
                return None

            short_code = item_id.removeprefix("url#")

            try:
                return self._urls.read_item(
                    item=item_id,
                    partition_key=short_code
                )
            except CosmosResourceNotFoundError:
                return None

        try:
            return self._table.get_item(
                Key={"pk": item_id}
            ).get("Item")
        except Exception:
            return None

    def all_items(self, kind: str) -> list[dict[str, Any]]:
        if self.provider == "memory":
            return [
                item for item in _memory.values()
                if item.get("kind") == kind
            ]

        if self.provider == "cosmos":
            if kind == "url":
                container = self._urls
            elif kind == "click":
                container = self._clicks
            else:
                return []

            query = "SELECT * FROM c WHERE c.kind = @kind"

            return list(container.query_items(
                query=query,
                parameters=[
                    {"name": "@kind", "value": kind}
                ],
                enable_cross_partition_query=True
            ))

        response = self._table.scan()
        items = response.get("Items", [])

        while response.get("LastEvaluatedKey"):
            response = self._table.scan(
                ExclusiveStartKey=response["LastEvaluatedKey"]
            )
            items.extend(response.get("Items", []))

        return [
            item for item in items
            if item.get("kind") == kind
        ]


store = Store()
