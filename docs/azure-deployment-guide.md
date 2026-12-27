\# LinkForge — Azure Deployment Guide



\## 1. Overview



This document describes the deployment of LinkForge to Microsoft Azure.



The application consists of four independently deployed containerized services:



\- React frontend

\- Python FastAPI URL API

\- C++ redirect service

\- Java Spring Boot analytics service



The deployment uses Azure Container Apps, Azure Container Registry, Azure Cosmos DB for NoSQL, and Microsoft Entra Managed Identity.



\*\*Important:\*\* This guide documents the architecture and deployment configuration used for this project. Commands are provided as reproducible examples. Where a command was not retained as part of the deployment record, verify the current Azure resource configuration before running it.



\## 2. Prerequisites



Install and configure:



\- Azure CLI

\- Docker Desktop with the Linux container engine

\- Git

\- PowerShell

\- An active Azure subscription



Verify the tools:



```powershell

az version

docker --version

git --version

```



Sign in to Azure:



```powershell

az login

```



Check the active subscription:



```powershell

az account show --output table

```



Set the subscription if necessary:



```powershell

az account set --subscription "<SUBSCRIPTION\_ID>"

```



\## 3. Project Configuration



Local project directory:



```text

C:\\Users\\user\\LinkForge

```



Azure resource group:



```text

rg-linkforge-azure

```



Azure Container Registry:



```text

linkforgeacr2026

```



Container Registry login server:



```text

linkforgeacr2026.azurecr.io

```



Cosmos DB account:



```text

linkforge-cosmos

```



Cosmos DB database:



```text

linkforge

```



\## 4. Azure Resource Provisioning



\### 4.1 Resource Group



The project resources are organized under:



```text

rg-linkforge-azure

```



Inspect the resource group:



```powershell

az group show `

&#x20; --name rg-linkforge-azure `

&#x20; --output table

```



List its resources:



```powershell

az resource list `

&#x20; --resource-group rg-linkforge-azure `

&#x20; --output table

```



\### 4.2 Azure Container Registry



The container registry stores the four application images.



Inspect the registry:



```powershell

az acr show `

&#x20; --name linkforgeacr2026 `

&#x20; --resource-group rg-linkforge-azure `

&#x20; --output table

```



Retrieve its login server:



```powershell

az acr show `

&#x20; --name linkforgeacr2026 `

&#x20; --query loginServer `

&#x20; --output tsv

```



The registry admin account is disabled. Repository-level permissions and Managed Identity are used for image-pull access.



\### 4.3 Azure Cosmos DB



The production database account is:



```text

linkforge-cosmos

```



Database:



```text

linkforge

```



Containers:



| Container | Partition key |

|---|---|

| url | `/shortCode` |

| clicks | `/shortCode` |



Inspect the Cosmos DB account:



```powershell

az cosmosdb show `

&#x20; --name linkforge-cosmos `

&#x20; --resource-group rg-linkforge-azure `

&#x20; --output json

```



List databases:



```powershell

az cosmosdb sql database list `

&#x20; --account-name linkforge-cosmos `

&#x20; --resource-group rg-linkforge-azure `

&#x20; --output table

```



List containers:



```powershell

az cosmosdb sql container list `

&#x20; --account-name linkforge-cosmos `

&#x20; --resource-group rg-linkforge-azure `

&#x20; --database-name linkforge `

&#x20; --output table

```



\### 4.4 Azure Key Vault



The project includes a provisioned Key Vault:



```text

kv-linkforge-gb2026

```



Inspect it:



```powershell

az keyvault show `

&#x20; --name kv-linkforge-gb2026 `

&#x20; --resource-group rg-linkforge-azure `

&#x20; --output table

```



The Key Vault resource is provisioned, but application-level secret retrieval has not yet been verified. Do not assume the application currently retrieves its secrets from this vault.



\## 5. Container Image Preparation



Each application component is packaged as a Docker image.



The four image repositories are:



```text

frontend

url-service

redirect-service

analytics-service

```



\### 5.1 Authenticate to Azure Container Registry



```powershell

az acr login --name linkforgeacr2026

```



\### 5.2 Build the Frontend



The frontend requires the public service endpoints at build time.



```powershell

docker build `

&#x20; --build-arg VITE\_API\_URL=https://linkforge-url-api.yellowground-fcf075e9.westus2.azurecontainerapps.io `

&#x20; --build-arg VITE\_REDIRECT\_URL=https://linkforge-redirect.yellowground-fcf075e9.westus2.azurecontainerapps.io `

&#x20; --build-arg VITE\_ANALYTICS\_URL=https://linkforge-analytics.yellowground-fcf075e9.westus2.azurecontainerapps.io `

&#x20; -t linkforgeacr2026.azurecr.io/frontend:azure-v2 `

&#x20; ./frontend

```



\### 5.3 Build the URL API



```powershell

docker build `

&#x20; -t linkforgeacr2026.azurecr.io/url-service:azure-v2 `

&#x20; ./services/url-service

```



\### 5.4 Build the Redirect Service



```powershell

docker build `

&#x20; -t linkforgeacr2026.azurecr.io/redirect-service:azure-v4 `

&#x20; ./services/redirect

```



\### 5.5 Build the Analytics Service



```powershell

docker build `

&#x20; -t linkforgeacr2026.azurecr.io/analytics-service:azure-v1 `

&#x20; ./services/analytics

```



\## 6. Push Images to Azure Container Registry



Push each image:



```powershell

docker push linkforgeacr2026.azurecr.io/frontend:azure-v2

docker push linkforgeacr2026.azurecr.io/url-service:azure-v2

docker push linkforgeacr2026.azurecr.io/redirect-service:azure-v4

docker push linkforgeacr2026.azurecr.io/analytics-service:azure-v1

```



List repositories:



```powershell

az acr repository list `

&#x20; --name linkforgeacr2026 `

&#x20; --output table

```



Inspect a repository's tags:



```powershell

az acr repository show-tags `

&#x20; --name linkforgeacr2026 `

&#x20; --repository url-service `

&#x20; --output table

```



Repeat for the other repositories as required.



\## 7. Managed Identity and Access Control



\### 7.1 URL API Identity



The URL API uses a system-assigned Managed Identity.



The identity principal ID recorded during deployment was:



```text

723335f6-1c08-4fca-9181-a5b01a8ab4c3

```



The URL API identity was assigned the Cosmos DB Built-in Data Contributor role.



Role definition ID:



```text

00000000-0000-0000-0000-000000000002

```



The role assignment was made at the Cosmos DB account scope.



This allows the application to authenticate through `DefaultAzureCredential` without embedding a Cosmos DB account key in the application configuration.



Inspect the URL API identity:



```powershell

az containerapp identity show `

&#x20; --name linkforge-url-api `

&#x20; --resource-group rg-linkforge-azure `

&#x20; --output json

```



\### 7.2 Container Registry Image-Pull Permissions



The registry admin account remains disabled.



Managed Identity and repository-level permissions were configured for the Container Apps and their environment to pull images.



Inspect the registry permission mode:



```powershell

az acr show `

&#x20; --name linkforgeacr2026 `

&#x20; --resource-group rg-linkforge-azure `

&#x20; --query roleAssignmentMode `

&#x20; --output tsv

```



The registry uses the `AbacRepositoryPermissions` mode.



\## 8. Container Apps Deployment



The Container Apps environment is:



```text

managedEnvironment-rglinkforgeazur-ad1c

```



Region:



```text

West US 2

```



The four deployed applications are:



| Container App | Container port | Image |

|---|---:|---|

| linkforge-frontend | 80 | frontend:azure-v2 |

| linkforge-url-api | 8000 | url-service:azure-v2 |

| linkforge-redirect | 8081 | redirect-service:azure-v4 |

| linkforge-analytics | 8082 | analytics-service:azure-v1 |



\### 8.1 Inspect Container Apps



List the applications:



```powershell

az containerapp list `

&#x20; --resource-group rg-linkforge-azure `

&#x20; --output table

```



Inspect an individual application:



```powershell

az containerapp show `

&#x20; --name linkforge-url-api `

&#x20; --resource-group rg-linkforge-azure `

&#x20; --output json

```



Repeat for the other applications.



\### 8.2 URL API Configuration



The URL API uses the following environment configuration:



```text

DATABASE\_PROVIDER=cosmos

COSMOS\_ENDPOINT=https://linkforge-cosmos.documents.azure.com:443/

COSMOS\_DATABASE=linkforge

COSMOS\_URLS\_CONTAINER=url

COSMOS\_CLICKS\_CONTAINER=clicks

FRONTEND\_ORIGIN=https://linkforge-frontend.yellowground-fcf075e9.westus2.azurecontainerapps.io

```



The application uses its Managed Identity for Cosmos DB authentication.



The URL API was configured with a minimum replica count of one to reduce cold-start delays in the redirect workflow.



Inspect the current replica settings:



```powershell

az containerapp show `

&#x20; --name linkforge-url-api `

&#x20; --resource-group rg-linkforge-azure `

&#x20; --query "properties.template.scale" `

&#x20; --output json

```



\### 8.3 Public Endpoints



| Service | URL |

|---|---|

| Frontend | https://linkforge-frontend.yellowground-fcf075e9.westus2.azurecontainerapps.io |

| URL API | https://linkforge-url-api.yellowground-fcf075e9.westus2.azurecontainerapps.io |

| Redirect | https://linkforge-redirect.yellowground-fcf075e9.westus2.azurecontainerapps.io |

| Analytics | https://linkforge-analytics.yellowground-fcf075e9.westus2.azurecontainerapps.io |



\## 9. Deployment Verification



\### 9.1 Frontend



```powershell

Invoke-WebRequest `

&#x20; -Uri "https://linkforge-frontend.yellowground-fcf075e9.westus2.azurecontainerapps.io"

```



The frontend returned HTTP 200 OK during deployment validation.



\### 9.2 URL API



Health endpoint:



```powershell

Invoke-RestMethod `

&#x20; -Uri "https://linkforge-url-api.yellowground-fcf075e9.westus2.azurecontainerapps.io/health"

```



Create a test URL:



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



Retrieve a URL using its returned short code:



```powershell

Invoke-RestMethod `

&#x20; -Uri "$api/api/urls/<SHORT\_CODE>"

```



Replace `<SHORT\_CODE>` with the code returned by the creation request.



\### 9.3 Redirect Service



Test a redirect:



```powershell

$redirect = "https://linkforge-redirect.yellowground-fcf075e9.westus2.azurecontainerapps.io"



try {

&#x20;   Invoke-WebRequest `

&#x20;     -Uri "$redirect/<SHORT\_CODE>" `

&#x20;     -MaximumRedirection 0 `

&#x20;     -ErrorAction Stop

} catch {

&#x20;   $\_.Exception.Response.StatusCode

&#x20;   $\_.Exception.Response.Headers.Location

}

```



A successful redirect should return HTTP 302 and a `Location` header containing the original destination URL.



\### 9.4 Analytics Service



Health endpoint:



```powershell

Invoke-RestMethod `

&#x20; -Uri "https://linkforge-analytics.yellowground-fcf075e9.westus2.azurecontainerapps.io/health"

```



Overall statistics:



```powershell

Invoke-RestMethod `

&#x20; -Uri "https://linkforge-analytics.yellowground-fcf075e9.westus2.azurecontainerapps.io/stats"

```



Statistics for a short code:



```powershell

Invoke-RestMethod `

&#x20; -Uri "https://linkforge-analytics.yellowground-fcf075e9.westus2.azurecontainerapps.io/stats/<SHORT\_CODE>"

```



Replace `<SHORT\_CODE>` with a valid short code.



\## 10. Local Docker Build Validation



All four application Docker images were successfully built locally using validation tags.



The following builds completed successfully:



| Component | Validation image | Result |

|---|---|---|

| Frontend | `linkforge-frontend:validation` | Successful |

| URL API | `linkforge-url-api:validation` | Successful |

| Redirect | `linkforge-redirect:validation` | Successful |

| Analytics | `linkforge-analytics:validation` | Successful |



The analytics Maven packaging command used `-DskipTests package`. Therefore, this result confirms successful packaging, not execution of the application's automated test suite.



These image builds are separate from the Azure deployment image tags.



\## 11. Deployment Notes



\- The frontend is served through Nginx in production.

\- The URL API uses Cosmos DB rather than local in-memory storage.

\- The URL API uses Managed Identity for Cosmos DB access.

\- The ACR admin account is disabled.

\- The redirect service communicates with the URL API.

\- The analytics service retrieves statistics through the URL API.

\- The URL API minimum replica count was set to one to reduce cold-start delays.

\- Key Vault is provisioned, but application secret retrieval remains unverified.



\## 12. Further Deployment Improvements



Potential future improvements include:



\- GitHub Actions CI/CD.

\- Automated integration tests.

\- Centralized logs, metrics and alerting.

\- Verified Key Vault secret integration.

\- Custom domain configuration.

\- Deployment health checks and rollback procedures.

\- Infrastructure as Code using Bicep or Terraform.

\- Automated backup recovery exercises.



\## 13. Conclusion



The Azure deployment demonstrates how a multi-language application can be packaged into independent Docker images, stored in Azure Container Registry, and hosted through Azure Container Apps.



It also demonstrates persistent NoSQL storage, Managed Identity, repository-level registry permissions, service communication, deployment validation, and practical cloud troubleshooting.
