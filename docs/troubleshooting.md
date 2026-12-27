\# LinkForge — Troubleshooting and Deployment Lessons



\## 1. Overview



This document records significant issues encountered while deploying LinkForge to Microsoft Azure.



The deployment involved four containerized services, Azure Container Registry, Azure Container Apps, Azure Cosmos DB, and Managed Identity.



Several issues required investigation and configuration changes before the application operated successfully.



The purpose of this document is to preserve the symptoms, diagnostic steps, resolutions, and lessons learned.



\## 2. Azure Container Registry Push Access Denied



\### Symptom



Docker image pushes initially failed with:



```text id="v7rjpw"

push access denied, repository does not exist or may require authorization

```



Some image layers remained in a waiting state.



\### Investigation



The deployment required authentication to Azure Container Registry and appropriate permissions to publish images.



The registry was configured to use repository-level permissions through:



```text id="8ohk9w"

AbacRepositoryPermissions

```



The registry admin account was disabled.



\### Resolution



The registry access configuration was reviewed and repository writer permissions were used for the publishing identity.



Registry login:



```powershell id="5t6zxd"

az acr login --name linkforgeacr2026

```



Inspect registry permission mode:



```powershell id="4cd6w7"

az acr show `

&#x20; --name linkforgeacr2026 `

&#x20; --resource-group rg-linkforge-azure `

&#x20; --query roleAssignmentMode `

&#x20; --output tsv

```



\### Lesson Learned



A successful Azure login does not automatically guarantee permission to push images.



The publishing identity must have the appropriate repository-level permission.



The registry admin account should not be enabled merely to bypass an access-control problem.



\## 3. Container App Managed Identity and Registry Access



\### Symptom



An attempt to configure Container App registry access encountered an identity operation error.



The issue occurred while configuring the identity used to retrieve images from Azure Container Registry.



\### Investigation



The registry used repository-level permissions rather than the traditional registry admin credentials.



The deployment involved multiple identities:



\- Container Apps environment identity.

\- Frontend identity.

\- URL API identity.

\- Redirect identity.

\- Analytics identity.



The relevant identities needed appropriate repository reader access.



\### Resolution



Repository-level reader permissions were configured for the identities used by the Container Apps image-pull configuration.



The registry admin account remained disabled.



\### Lesson Learned



Identity configuration must be evaluated alongside the registry's permission mode.



A valid Managed Identity alone is insufficient if it does not have the required registry permissions.



\## 4. Invalid Container App Image Configuration



\### Symptom



A Container App update failed with an error similar to:



```text id="3v7rhk"

Invalid value for container image

```



The update attempted to provision a new revision.



\### Investigation



The image reference supplied to the Container App was invalid or incomplete.



Container Apps require a valid image reference that identifies the registry, repository, and tag.



The expected format is:



```text id="21e7fy"

REGISTRY\_LOGIN\_SERVER/REPOSITORY:TAG

```



For example:



```text id="ad3l8u"

linkforgeacr2026.azurecr.io/redirect-service:azure-v4

```



\### Resolution



The image name and tag were checked against the images available in Azure Container Registry.



The application was then updated using a valid image reference.



Example inspection:



```powershell id="2ct4qp"

az acr repository list `

&#x20; --name linkforgeacr2026 `

&#x20; --output table

```



Inspect image tags:



```powershell id="5t2vzl"

az acr repository show
