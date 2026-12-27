\# LinkForge — Azure Command Log



\## 1. Purpose



This document records the important Azure CLI, Docker, PowerShell, and Git commands used during the LinkForge deployment and validation process.



It serves as a practical reference for reproducing deployment steps, inspecting resources, troubleshooting failures, and reviewing the recovery process.



This is a curated command reference, not an exhaustive terminal transcript.



Commands are grouped by purpose. Some commands were executed successfully; others are included as reusable inspection or troubleshooting commands. Their inclusion does not imply that every command was executed successfully.



\*\*Security note:\*\* Subscription IDs, personal account details, access tokens, passwords, secret values, and other credentials should not be included in committed command logs.



\## 2. Environment and Repository



\### Check Git status



```powershell

git status -sb

```



\### Inspect branch and remote configuration



```powershell

git branch -vv

git remote -v

```



\### Retrieve remote updates



```powershell

git fetch origin

```



\### Review pending changes



```powershell

git diff --stat

git diff --check

```



\### Commit application changes



```powershell

git commit -m "Prepare application services for Azure deployment"

```



\## 3. Azure Resource Inspection



\### List resources in the project resource group



```powershell

az resource list `

&#x20; --resource-group rg-linkforge-azure `

&#x20; --output table

```



\### Inspect the Cosmos DB account



```powershell

az cosmosdb show `

&#x20; --name linkforge-cosmos `

&#x20; --resource-group rg-linkforge-azure `

&#x20; --output json

```



\### Inspect Azure Container Registry



```powershell

az acr show `

&#x20; --name linkforgeacr2026 `

&#x20; --resource-group rg-linkforge-azure `

&#x20; --output json

```



\### List Container Apps



```powershell

az containerapp list `

&#x20; --resource-group rg-linkforge-azure `

&#x20; --output table

```



\### Inspect Key Vault



```powershell

az keyvault show `

&#x20; --name kv-linkforge-gb2026 `

&#x20; --resource-group rg-linkforge-azure `

&#x20; --output table

```



\## 4. Docker Build and Registry Operations



The following image builds were successfully completed during local validation.



\### Frontend



```powershell

docker build `

&#x20; --build-arg VITE\_API\_URL=https://linkforge-url-api.yellowground-fcf075e9.westus2.azurecontainerapps.io `

&#x20; --build-arg VITE\_REDIRECT\_URL=https://linkforge-redirect.yellowground-fcf075e9.westus2.azurecontainerapps.io `

&#x20; --build-arg VITE\_ANALYTICS\_URL=https://linkforge-analytics.yellowground-fcf075e9.westus2.azurecontainerapps.io `

&#x20; -t linkforge-frontend:validation `

&#x20; ./frontend

```



\### URL API



```powershell

docker build `

&#x20; -t linkforge-url-api:validation `

&#x20; ./services/url-service

```



\### Redirect service



```powershell

docker build `

&#x20; -t linkforge-redirect:validation `

&#x20; ./services/redirect

```



\### Analytics service



```powershell

docker build `

&#x20; -t linkforge-analytics:validation `

&#x20; ./services/analytics

```



All four image builds completed successfully.



The Analytics Docker build used Maven with tests skipped. These results establish image-build validation, not a complete local integration test.



\### List ACR repositories



```powershell

az acr repository list `

&#x20; --name linkforgeacr2026 `

&#x20; --output table

```



\### Inspect repository tags



```powershell

az acr repository show-tags `

&#x20; --name linkforgeacr2026 `

&#x20; --repository frontend `

&#x20; --output table

```



\## 5. Container Apps Inspection



\### Inspect the URL API



```powershell

az containerapp show `

&#x20; --name linkforge-url-api `

&#x20; --resource-group rg-linkforge-azure `

&#x20; --output json

```



\### Inspect URL API scaling



```powershell

az containerapp show `

&#x20; --name linkforge-url-api `

&#x20; --resource-group rg-linkforge-azure `

&#x20; --query "properties.template.scale" `

&#x20; --output json

```



The URL API was configured with a minimum replica count of one to reduce cold-start delays in the redirect workflow.



\### Inspect application revisions



```powershell

az containerapp revision list `

&#x20; --name linkforge-url-api `

&#x20; --resource-group rg-linkforge-azure `

&#x20; --output table

```



\### Inspect application logs



```powershell

az containerapp logs show `

&#x20; --name linkforge-url-api `

&#x20; --resource-group rg-linkforge-azure `

&#x20; --follow

```



Use the appropriate application name when inspecting another service.



\## 6. Application Validation



The deployed application was tested through its public HTTPS endpoints.



\### Frontend



```powershell

Invoke-WebRequest `

&#x20; -Uri "https://linkforge-frontend.yellowground-fcf075e9.westus2.azurecontainerapps.io"

```



The frontend returned HTTP 200 OK.



\### URL API health check



```powershell

Invoke-RestMethod `

&#x20; -Uri "https://linkforge-url-api.yellowground-fcf075e9.westus2.azurecontainerapps.io/health"

```



The health response confirmed the Cosmos DB storage provider.



\### Create a shortened URL



```powershell

$api = "https://linkforge-url-api.yellowground-fcf075e9.westus2.azurecontainerapps.io"



$body = @{

&#x20;   url = "https://www.microsoft.com"

} | ConvertTo-Json



Invoke-RestMethod `

&#x20; -Method Post `

&#x20; -Uri "$api/api/urls" `

&#x20; -ContentType "application/json" `

&#x20; -Body $body

```



A test shortened URL was created with the short code `NvW6MJK`.



\### Retrieve a shortened URL



```powershell

Invoke-RestMethod `

&#x20; -Uri "$api/api/urls/NvW6MJK"

```



The API returned the original destination URL.



\### Record a click event



```powershell

$body = @{

&#x20;   shortCode = "NvW6MJK"

} | ConvertTo-Json



Invoke-RestMethod `

&#x20; -Method Post `

&#x20; -Uri "$api/api/events/click" `

&#x20; -ContentType "application/json" `

&#x20; -Body $body

```



The API accepted the click event.



\### Retrieve application statistics



```powershell

Invoke-RestMethod `

&#x20; -Uri "$api/api/stats"

```



\### Retrieve analytics for a short code



```powershell

Invoke-RestMethod `

&#x20; -Uri "https://linkforge-analytics.yellowground-fcf075e9.westus2.azurecontainerapps.io/stats/NvW6MJK"

```



The analytics service returned click information for the test short code.



\### Validate redirect response



```powershell

$redirect = "https://linkforge-redirect.yellowground-fcf075e9.westus2.azurecontainerapps.io"



try {

&#x20;   Invoke-WebRequest `

&#x20;     -Uri "$redirect/NvW6MJK" `

&#x20;     -MaximumRedirection 0 `

&#x20;     -ErrorAction Stop

} catch {

&#x20;   $\_.Exception.Response.StatusCode

&#x20;   $\_.Exception.Response.Headers.Location

}

```



The redirect service returned HTTP 302 Found with the expected destination in the Location header.



\## 7. Managed Identity and Access Control



The URL API uses a system-assigned managed identity to authenticate to Cosmos DB.



The Cosmos DB Built-in Data Contributor role definition ID is:



```text

00000000-0000-0000-0000-000000000002

```



The following is the role assignment command used for the URL API identity. The principal ID is the URL API managed identity principal ID.



```powershell

az cosmosdb sql role assignment create `

&#x20; --account-name linkforge-cosmos `

&#x20; --resource-group rg-linkforge-azure `

&#x20; --role-definition-id "00000000-0000-0000-0000-000000000002" `

&#x20; --principal-id "<URL\_API\_MANAGED\_IDENTITY\_PRINCIPAL\_ID>" `

&#x20; --scope "/"

```



The actual principal ID should be retrieved from Azure when reproducing the deployment.



\### Inspect managed identity configuration



```powershell

az containerapp identity show `

&#x20; --name linkforge-url-api `

&#x20; --resource-group rg-linkforge-azure `

&#x20; --output json

```



\## 8. Cosmos DB Backup Configuration



The production Cosmos DB account was migrated from Periodic Backup to Continuous Backup.



\### Update backup configuration



```powershell

az cosmosdb update `

&#x20; --name linkforge-cosmos `

&#x20; --resource-group rg-linkforge-azure `

&#x20; --backup-policy-type Continuous `

&#x20; --continuous-tier Continuous7Days

```



The migration completed successfully.



\### Verify backup configuration



```powershell

az cosmosdb show `

&#x20; --name linkforge-cosmos `

&#x20; --resource-group rg-linkforge-azure `

&#x20; --query "backupPolicy" `

&#x20; --output json

```



The verified configuration reported:



```json

{

&#x20; "continuousModeProperties": {

&#x20;   "tier": "Continuous7Days"

&#x20; },

&#x20; "migrationState": null,

&#x20; "type": "Continuous"

}

```



\## 9. Cosmos DB Point-in-Time Restore



A separate Cosmos DB account was created to validate recovery without modifying the production database.



\### Restore command



```powershell

az cosmosdb restore `

&#x20; --account-name linkforge-cosmos `

&#x20; --resource-group rg-linkforge-azure `

&#x20; --target-database-account-name linkforge-restore-test `

&#x20; --location eastus2 `

&#x20; --restore-timestamp "2026-12-27T12:47:08Z" `

&#x20; --databases-to-restore name=linkforge collections=url clicks

```



The timestamp must be within the available backup window and must not be in the future relative to Azure service time.



An earlier attempt failed because the supplied timestamp was ahead of Azure service time. A corrected timestamp was subsequently used.



\### Check restore account provisioning state



```powershell

az cosmosdb show `

&#x20; --name linkforge-restore-test `

&#x20; --resource-group rg-linkforge-azure `

&#x20; --query "{name:name, provisioningState:provisioningState}" `

&#x20; --output json

```



The restored account eventually reached `Succeeded`.



\### Verify restored database



```powershell

az cosmosdb sql database list `

&#x20; --account-name linkforge-restore-test `

&#x20; --resource-group rg-linkforge-azure `

&#x20; --output table

```



The `linkforge` database was present.



\### Verify restored containers



```powershell

az cosmosdb sql container list `

&#x20; --account-name linkforge-restore-test `

&#x20; --resource-group rg-linkforge-azure `

&#x20; --database-name linkforge `

&#x20; --output table

```



The `url` and `clicks` containers were present.



\### Grant read-only access to the restored account



The Cosmos DB Built-in Data Reader role definition ID is:



```text

00000000-0000-0000-0000-000000000001

```



The following command granted the user's Entra identity read-only data access to the restored account:



```powershell

az cosmosdb sql role assignment create `

&#x20; --account-name linkforge-restore-test `

&#x20; --resource-group rg-linkforge-azure `

&#x20; --role-definition-id "00000000-0000-0000-0000-000000000001" `

&#x20; --principal-id "<ENTRA\_USER\_OBJECT\_ID>" `

&#x20; --scope "/"

```



\### Recovery verification



The restored account was inspected using Cosmos DB Data Explorer.



Observed recovered records:



| Container | Observed records |

|---|---:|

| `url` | 5 |

| `clicks` | 10 |



This confirmed that both database containers and their records were recovered.



The record counts are observations from the recovery test, not a claim of exact parity with a single earlier application-statistics snapshot.



\## 10. Troubleshooting Reference



\### Check Container App revisions



```powershell

az containerapp revision list `

&#x20; --name linkforge-redirect `

&#x20; --resource-group rg-linkforge-azure `

&#x20; --output table

```



\### Inspect Container App logs



```powershell

az containerapp logs show `

&#x20; --name linkforge-redirect `

&#x20; --resource-group rg-linkforge-azure `

&#x20; --follow

```



\### Inspect a Container App's configured image



```powershell

az containerapp show `

&#x20; --name linkforge-redirect `

&#x20; --resource-group rg-linkforge-azure `

&#x20; --query "properties.template.containers\[].image" `

&#x20; --output json

```



\### Check Docker images



```powershell

docker images

```



\### Check Docker engine



```powershell

docker version

```



\### Check Azure CLI version



```powershell

az version

```



\## 11. Documentation and Evidence



The command log should be read together with the following documents:



\- `architecture.md`

\- `azure-deployment-guide.md`

\- `security-and-identity.md`

\- `backup-and-recovery.md`

\- `testing-and-validation.md`

\- `troubleshooting.md`

\- `cost-management.md`



Screenshots of important Azure configurations, test responses, and recovery evidence should be stored in:



```text

docs/evidence/

```



Terminal transcripts may provide additional raw evidence, but they must be reviewed for credentials, tokens, personal information, and other sensitive values before being committed.



\## 12. Final Notes



The commands in this document provide a practical reference for inspecting and validating the LinkForge Azure deployment.



For repeat deployments, verify the current subscription, resource names, regions, permissions, image tags, and application configuration before executing commands.



Avoid blindly repeating destructive operations, especially database deletion, resource-group deletion, and backup or restore operations.
