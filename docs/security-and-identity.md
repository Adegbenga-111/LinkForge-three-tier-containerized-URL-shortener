\# LinkForge — Security and Identity



\## 1. Overview



This document describes the security controls implemented in the LinkForge Azure deployment.



The security design focuses on:



\- Microsoft Entra ID and Managed Identity.

\- Azure Cosmos DB data-plane role-based access control.

\- Azure Container Registry repository permissions.

\- Disabled registry admin credentials.

\- Separation of application services.

\- Azure Key Vault provisioning.

\- Secure handling of application configuration.



The objective is to minimize embedded credentials and use Azure-native identity and access management wherever supported.



\## 2. Security Architecture



The deployment uses Microsoft Entra ID to authenticate Azure identities.



The URL API uses a system-assigned Managed Identity to access Azure Cosmos DB. Container Apps also use Managed Identity for configured image-pull access to Azure Container Registry.



```mermaid

flowchart TB

&#x20;   API\["URL API Container App"]

&#x20;   ID\["System-assigned Managed Identity"]

&#x20;   DB\[("Azure Cosmos DB")]

&#x20;   ACR\["Azure Container Registry"]

&#x20;   KV\["Azure Key Vault"]



&#x20;   API --> ID

&#x20;   ID -->|"Cosmos DB Built-in Data Contributor"| DB

&#x20;   ID -.->|"Identity-based access"| ACR

&#x20;   KV -.->|"Provisioned; application retrieval unverified"| API

```



\## 3. Microsoft Entra Managed Identity



\### 3.1 URL API Identity



The URL API has a system-assigned Managed Identity.



Recorded identity details:



| Property | Value |

|---|---|

| Container App | `linkforge-url-api` |

| Principal ID | `723335f6-1c08-4fca-9181-a5b01a8ab4c3` |

| Client ID | `f35337f7-8366-472d-bc8b-8c7ce8ca2b5e` |

| Identity type | System-assigned |



The identity is associated with the lifecycle of the URL API Container App.



Inspect the identity:



```powershell

az containerapp identity show `

&#x20; --name linkforge-url-api `

&#x20; --resource-group rg-linkforge-azure `

&#x20; --output json

```



\### 3.2 Authentication in the Application



The URL API uses Azure Identity's `DefaultAzureCredential` to authenticate to Cosmos DB.



This allows the application to obtain an Azure credential from its hosting environment without embedding the Cosmos DB account key in the application code.



The production configuration uses:



```text

DATABASE\_PROVIDER=cosmos

COSMOS\_ENDPOINT=https://linkforge-cosmos.documents.azure.com:443/

COSMOS\_DATABASE=linkforge

COSMOS\_URLS\_CONTAINER=url

COSMOS\_CLICKS\_CONTAINER=clicks

```



The Cosmos DB endpoint is configuration information, not an authentication secret.



\## 4. Cosmos DB Role-Based Access Control



The URL API Managed Identity was assigned the Cosmos DB Built-in Data Contributor data-plane role.



| Property | Value |

|---|---|

| Role | Cosmos DB Built-in Data Contributor |

| Role definition ID | `00000000-0000-0000-0000-000000000002` |

| Principal ID | `723335f6-1c08-4fca-9181-a5b01a8ab4c3` |

| Scope | `/` |

| Role assignment ID | `bb35dc93-9928-4422-8477-e86553bb4d9f` |



This role allows the application identity to perform the required data operations against Cosmos DB.



The assignment is a data-plane role assignment, not a general Azure subscription Owner or Contributor role.



Inspect Cosmos DB role assignments:



```powershell

az cosmosdb sql role assignment list `

&#x20; --account-name linkforge-cosmos `

&#x20; --resource-group rg-linkforge-azure `

&#x20; --output table

```



\## 5. Azure Container Registry Security



The project uses Azure Container Registry:



```text

linkforgeacr2026.azurecr.io

```



The registry admin account is disabled.



Inspect its status:



```powershell

az acr show `

&#x20; --name linkforgeacr2026 `

&#x20; --resource-group rg-linkforge-azure `

&#x20; --query adminUserEnabled `

&#x20; --output tsv

```



Expected result:



```text

false

```



\### 5.1 Repository-Level Permissions



The registry uses:



```text

AbacRepositoryPermissions

```



This permission mode supports repository-level access control.



Managed Identities were configured with repository reader access for image pulls. The deployment identity used for publishing images has repository writer access.



This separates image-publishing permissions from runtime image-pull permissions.



Inspect the registry permission mode:



```powershell

az acr show `

&#x20; --name linkforgeacr2026 `

&#x20; --resource-group rg-linkforge-azure `

&#x20; --query roleAssignmentMode `

&#x20; --output tsv

```



\## 6. Container App Managed Identities



The following Container Apps have system-assigned identities recorded during deployment:



| Container App | Principal ID |

|---|---|

| Frontend | `3736944d-11d6-407d-a033-ef47375c0b23` |

| URL API | `723335f6-1c08-4fca-9181-a5b01a8ab4c3` |

| Redirect | `d2b63dce-ec85-4ea1-a121-7ce7b6286cc9` |

| Analytics | `93b40d60-304f-46a1-a88d-f0330be8fcf9` |



The Container Apps environment also has a system identity:



```text

bf9ca826-2f3a-41a1-9262-7c0bb6b1fc75

```



These identities were used in configuring the registry's repository-level image-pull access.



Inspect an application's identity using:



```powershell

az containerapp identity show `

&#x20; --name linkforge-redirect `

&#x20; --resource-group rg-linkforge-azure `

&#x20; --output json

```



Change the application name to inspect another service.



\## 7. Azure Key Vault



The project includes a provisioned Key Vault:



```text

kv-linkforge-gb2026

```



Inspect the resource:



```powershell

az keyvault show `

&#x20; --name kv-linkforge-gb2026 `

&#x20; --resource-group rg-linkforge-azure `

&#x20; --output table

```



The vault is part of the intended secrets-management architecture.



\*\*Current implementation status:\*\* Application-level Key Vault secret retrieval has not been verified. This project therefore does not claim that the running services currently retrieve secrets from Key Vault.



Future work should include:



1\. Identifying the application secrets that require storage.

2\. Assigning the appropriate Key Vault data-plane role to the relevant Managed Identity.

3\. Configuring the Container App to retrieve secrets securely.

4\. Testing secret retrieval without exposing secret values in logs.

5\. Documenting rotation and access-revocation procedures.



\## 8. Application Configuration and Secret Handling



The application uses environment variables for service configuration.



Examples include:



\- Database provider.

\- Cosmos DB endpoint.

\- Database and container names.

\- Frontend origin.

\- Backend service URLs.



Configuration values should be separated from source code.



Sensitive values such as passwords, tokens, private keys, and account credentials must not be committed to Git.



The repository `.gitignore` excludes common environment files, private keys, credentials, and secret directories.



Before committing changes, inspect staged files:



```powershell

git status --short

```



Review staged changes:



```powershell

git diff --cached

```



Never include access tokens, passwords, private keys, or secret values in screenshots or command logs.



\## 9. Network and Service Boundaries



The application is split into four independently deployed services.



This separation allows each service to have its own deployment configuration and runtime identity.



The frontend communicates with the URL API, redirect service, and analytics service through their configured public endpoints.



The redirect and analytics services communicate with the URL API.



The URL API communicates with Cosmos DB.



The current deployment exposes public Container Apps endpoints. Private networking, private endpoints, and more restrictive ingress policies are potential future security improvements.



\## 10. Security Validation



The following checks can be used to inspect the deployed security configuration.



\### Check 1 — Registry Admin Account



```powershell

az acr show `

&#x20; --name linkforgeacr2026 `

&#x20; --resource-group rg-linkforge-azure `

&#x20; --query adminUserEnabled `

&#x20; --output tsv

```



\### Check 2 — Registry Permission Mode



```powershell

az acr show `

&#x20; --name linkforgeacr2026 `

&#x20; --resource-group rg-linkforge-azure `

&#x20; --query roleAssignmentMode `

&#x20; --output tsv

```



\### Check 3 — URL API Managed Identity



```powershell

az containerapp identity show `

&#x20; --name linkforge-url-api `

&#x20; --resource-group rg-linkforge-azure `

&#x20; --output json

```



\### Check 4 — Cosmos DB Data-Plane Role Assignments



```powershell

az cosmosdb sql role assignment list `

&#x20; --account-name linkforge-cosmos `

&#x20; --resource-group rg-linkforge-azure `

&#x20; --output table

```



\### Check 5 — Key Vault Provisioning



```powershell

az keyvault show `

&#x20; --name kv-linkforge-gb2026 `

&#x20; --resource-group rg-linkforge-azure `

&#x20; --output table

```



\## 11. Security Limitations and Future Improvements



The following improvements remain potential future work:



\- Verify application-level Key Vault integration.

\- Review and reduce public ingress exposure where appropriate.

\- Consider private endpoints for supported Azure services.

\- Add centralized monitoring for authentication and application failures.

\- Review role assignments periodically.

\- Implement automated secret rotation where applicable.

\- Add vulnerability scanning for container images.

\- Add security checks to the CI/CD pipeline.

\- Document incident response and credential-revocation procedures.



\## 12. Conclusion



LinkForge demonstrates Azure-native identity and access management through Managed Identity and Cosmos DB data-plane RBAC.



The deployment also uses repository-level ACR permissions and keeps the registry admin account disabled.



Key Vault has been provisioned, while application-level secret retrieval remains an explicit integration task rather than a claimed completed control.
