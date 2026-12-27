\# LinkForge — Azure Cost Management



\## 1. Overview



This document describes the cost-management considerations for the LinkForge Azure deployment.



The project uses several Azure services with different billing models.



The objective is to understand the resources that can generate charges, identify cost-control opportunities, and avoid unnecessary spending during development and testing.



\*\*Important:\*\* This document describes the deployed architecture and cost-management recommendations. It does not claim a specific monthly cost or measured savings because a verified billing report has not been included.



\## 2. Azure Resources and Regions



The following resources were provisioned for LinkForge.



| Resource | Name | Region |

|---|---|---|

| Resource Group | `rg-linkforge-azure` | Resource group |

| Azure Cosmos DB | `linkforge-cosmos` | East US 2 |

| Azure Container Registry | `linkforgeacr2026` | East US |

| Container Apps Environment | `managedEnvironment-rglinkforgeazur-ad1c` | West US 2 |

| Frontend Container App | `linkforge-frontend` | West US 2 |

| URL API Container App | `linkforge-url-api` | West US 2 |

| Redirect Container App | `linkforge-redirect` | West US 2 |

| Analytics Container App | `linkforge-analytics` | West US 2 |

| Azure Key Vault | `kv-linkforge-gb2026` | East US |



The restored Cosmos DB account `linkforge-restore-test` is an additional resource created for recovery validation.



\## 3. Main Cost Considerations



\### 3.1 Azure Cosmos DB



The production Cosmos DB account uses the Serverless capacity mode.



Serverless billing is based on consumption rather than provisioned throughput.



Relevant cost considerations include:



\- Request Units consumed by database operations.

\- Data storage.

\- Backup configuration and associated charges.

\- Data transfer and applicable regional pricing.



The application uses two containers:



\- `url`

\- `clicks`



Click-event recording can increase database operations as application traffic grows.



The Continuous7Days backup configuration should also be included in the database cost review.



\### 3.2 Azure Container Apps



The four application services run in an Azure Container Apps Consumption environment.



Potential cost factors include:



\- vCPU consumption.

\- Memory consumption.

\- Request volume.

\- Active and idle replica behavior.

\- Minimum replica configuration.

\- Network and data transfer usage.



The URL API has a minimum replica count of one.



This was configured to reduce cold-start delays in the redirect workflow.



However, keeping a replica available can affect ongoing consumption costs.



The other applications should be reviewed to ensure their scaling settings match actual traffic requirements.



\### 3.3 Azure Container Registry



Azure Container Registry uses the Standard SKU.



Cost considerations include:



\- Registry tier.

\- Stored image data.

\- Image retention.

\- Network transfer.

\- Build and push activity.



Old deployment tags and unused images should be reviewed periodically.



The registry admin account remains disabled; this is a security setting rather than a cost-control feature.



\### 3.4 Azure Key Vault



The project has a provisioned Key Vault.



Potential costs depend on the operations and features used, including secret operations and other enabled capabilities.



Application-level secret retrieval has not yet been verified.



\### 3.5 Restored Cosmos DB Account



The recovery test created an additional account:



```text

linkforge-restore-test

```



This account is separate from the production database.



It may generate additional charges while it remains provisioned.



Once recovery evidence has been captured and the test is no longer needed, the account should be considered for deletion.



Do not delete the production account as part of test cleanup.



\## 4. Cost-Control Measures



The following measures are recommended for this project.



\### 4.1 Monitor Resource Usage



Use Azure Cost Management to review:



\- Actual charges.

\- Daily and monthly spending.

\- Resource-level cost distribution.

\- Forecast spending.

\- Budget alerts.



Cost review should be performed regularly, especially after deployment changes.



\### 4.2 Review Container App Scaling



Inspect the URL API scaling configuration:



```powershell

az containerapp show `

&#x20; --name linkforge-url-api `

&#x20; --resource-group rg-linkforge-azure `

&#x20; --query "properties.template.scale" `

&#x20; --output json

```



The minimum replica count is currently one.



Do not reduce it automatically without retesting redirect latency and reliability.



Any scale-to-zero experiment should be performed deliberately and validated against the application's response-time requirements.



\### 4.3 Remove Unused Resources



After completing deployment or recovery testing:



\- Remove unused test resources.

\- Review old Container App revisions.

\- Remove obsolete container image tags where safe.

\- Delete temporary resources that are no longer required.

\- Avoid leaving duplicate database accounts running unnecessarily.



Always verify resource names and dependencies before deleting anything.



\### 4.4 Monitor Container Registry Storage



List repositories:



```powershell

az acr repository list `

&#x20; --name linkforgeacr2026 `

&#x20; --output table

```



Inspect tags for a repository:



```powershell

az acr repository show-tags `

&#x20; --name linkforgeacr2026 `

&#x20; --repository frontend `

&#x20; --output table

```



Keep the image versions required for rollback and documentation.



Remove only images that are confirmed to be obsolete.



\### 4.5 Review Backup Costs



The production Cosmos DB account uses Continuous Backup with the Continuous7Days tier.



Backup retention is important for recovery, but the associated cost should be reviewed as part of the overall database budget.



Do not disable backup protection simply to reduce costs without assessing the recovery requirements.



\## 5. Resource Inspection Commands



List resources in the project resource group:



```powershell

az resource list `

&#x20; --resource-group rg-linkforge-azure `

&#x20; --output table

```



Inspect the Cosmos DB account:



```powershell

az cosmosdb show `

&#x20; --name linkforge-cosmos `

&#x20; --resource-group rg-linkforge-azure `

&#x20; --output table

```



Inspect the Container Registry:



```powershell

az acr show `

&#x20; --name linkforgeacr2026 `

&#x20; --resource-group rg-linkforge-azure `

&#x20; --output table

```



List Container Apps:



```powershell

az containerapp list `

&#x20; --resource-group rg-linkforge-azure `

&#x20; --output table

```



Inspect the Key Vault:



```powershell

az keyvault show `

&#x20; --name kv-linkforge-gb2026 `

&#x20; --resource-group rg-linkforge-azure `

&#x20; --output table

```



\## 6. Budget and Alerts



A recommended operational improvement is to configure an Azure budget for the project.



A budget should include:



\- Monthly spending limit.

\- Actual cost alerts.

\- Forecast cost alerts.

\- Notification recipients.



The budget should reflect the user's actual spending limit and the current Azure pricing for the deployed regions.



No budget threshold or alert configuration is claimed as deployed in this project documentation.



\## 7. Cost Review Checklist



Before and after deployment changes:



\- \[ ] Review Azure Cost Management.

\- \[ ] Check Cosmos DB consumption.

\- \[ ] Review Container Apps replica settings.

\- \[ ] Check Container Registry storage.

\- \[ ] Inspect unused Container Apps revisions.

\- \[ ] Review the restored Cosmos DB test account.

\- \[ ] Verify that backup protection remains enabled.

\- \[ ] Review the monthly spending forecast.

\- \[ ] Check for unexpected resource deployments.



\## 8. Cost-Management Limitations



This document does not provide:



\- A verified monthly Azure bill.

\- A measured cost-per-user calculation.

\- A measured cost-per-URL calculation.

\- A before-and-after savings comparison.

\- A formal production capacity estimate.



These require actual billing and usage data.



\## 9. Conclusion



LinkForge uses Azure services with consumption-based and tier-based billing models.



Cost management therefore requires monitoring Cosmos DB operations, Container Apps consumption, registry storage, backup configuration, and temporary recovery resources.



Regular resource reviews and budget alerts will help control spending as the application develops.
