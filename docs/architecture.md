\# LinkForge — System Architecture



\## 1. Project Overview



LinkForge is a multi-language URL shortening platform built using a containerized, service-oriented architecture.



The application allows users to create shortened URLs, redirect visitors to their original destinations, and collect click events for analytics.



The platform consists of four application services:



1\. React frontend

2\. Python FastAPI URL service

3\. C++ redirect service

4\. Java Spring Boot analytics service



The application runs locally using Docker Compose and has been deployed to Microsoft Azure using Azure Container Apps.



The Azure deployment uses Azure Cosmos DB for persistent data storage and Azure Container Registry (ACR) for container image management.



\## 2. Technology Stack



| Component | Technology | Responsibility |

|---|---|---|

| Frontend | React, Vite, Nginx | User interface and production web hosting |

| URL API | Python, FastAPI | URL creation, resolution, and click-event storage |

| Redirect service | C++, Crow, libcurl | Resolves short codes and redirects visitors |

| Analytics service | Java, Spring Boot | Retrieves and presents URL analytics |

| Containerization | Docker | Packages application services |

| Local orchestration | Docker Compose | Runs services locally |

| Container registry | Azure Container Registry | Stores application container images |

| Application hosting | Azure Container Apps | Hosts the four application services |

| Database | Azure Cosmos DB for NoSQL | Persistent URL and click-event storage |

| Identity | Microsoft Entra ID, Managed Identity | Passwordless service authentication |

| Secrets management | Azure Key Vault | Provisioned for secrets management; application retrieval integration remains to be verified |

| Backup | Azure Cosmos DB Continuous Backup | Point-in-time recovery capability |



\## 3. High-Level Architecture



The following diagram represents the deployed Azure architecture.



```mermaid

flowchart TB

&#x20;   U\[User / Browser]



&#x20;   subgraph AZURE\["Microsoft Azure"]

&#x20;       subgraph ACA\["Azure Container Apps Environment"]

&#x20;           FE\["Frontend<br/>React + Nginx"]

&#x20;           API\["URL API<br/>Python + FastAPI"]

&#x20;           RED\["Redirect Service<br/>C++ + Crow"]

&#x20;           ANA\["Analytics Service<br/>Java + Spring Boot"]

&#x20;       end



&#x20;       DB\[("Azure Cosmos DB<br/>NoSQL")]

&#x20;       ACR\[("Azure Container Registry")]

&#x20;       KV\["Azure Key Vault"]

&#x20;   end



&#x20;   U --> FE

&#x20;   FE --> API

&#x20;   FE --> RED

&#x20;   FE --> ANA

&#x20;   RED --> API

&#x20;   RED --> U

&#x20;   ANA --> API

&#x20;   API --> DB



&#x20;   ACR -. "Container images" .-> ACA

&#x20;   KV -. "Provisioned for secrets management" .-> ACA

```



\## 4. Application Components



\### 4.1 Frontend



\*\*Technology:\*\* React, Vite and Nginx.



The frontend provides the interface through which users submit original URLs, receive shortened links, copy links, and view analytics.



For production deployment, Vite builds the frontend into static files. Nginx serves these files inside the production container.



The frontend receives the following configuration at build time:



\- `VITE\_API\_URL`

\- `VITE\_REDIRECT\_URL`

\- `VITE\_ANALYTICS\_URL`



The production container listens on port 80.



\### 4.2 URL API



\*\*Technology:\*\* Python and FastAPI.



The URL API is responsible for:



\- Creating shortened URLs.

\- Generating unique short codes.

\- Retrieving original URLs using short codes.

\- Recording click events.

\- Providing URL and click statistics.

\- Interacting with the configured database provider.



The service supports multiple storage backends in the application implementation. The Azure deployment uses Cosmos DB.



The application uses `DefaultAzureCredential` to authenticate to Cosmos DB, allowing the Azure-hosted service to use its system-assigned Managed Identity.



The service listens on port 8000.



\### 4.3 Redirect Service



\*\*Technology:\*\* C++, Crow and libcurl.



The redirect service handles incoming requests containing short codes.



Its responsibilities include:



1\. Receive a request for a short code.

2\. Contact the URL API to resolve the code.

3\. Obtain the original destination URL.

4\. Submit a click event to the URL API.

5\. Return an HTTP redirect response to the visitor.



The service uses libcurl for HTTP communication with the URL API.



A longer request timeout and diagnostic error handling were added during Azure deployment troubleshooting.



The service listens on port 8081.



\### 4.4 Analytics Service



\*\*Technology:\*\* Java and Spring Boot.



The analytics service retrieves click and URL statistics through the URL API.



It provides endpoints for overall statistics and statistics associated with individual short codes.



The frontend origin is configurable through the `FRONTEND\_ORIGIN` environment variable rather than being hardcoded to a development address.



The service listens on port 8082.



\## 5. Request and Data Flow



\### 5.1 URL Creation



1\. A user submits an original URL through the frontend.

2\. The frontend sends a request to the URL API.

3\. The URL API generates a short code.

4\. The URL API stores the URL record in Cosmos DB.

5\. The API returns the short code.

6\. The frontend displays the shortened URL.



\### 5.2 URL Redirection



1\. A visitor opens a shortened URL.

2\. The request reaches the redirect service.

3\. The redirect service requests the original destination from the URL API.

4\. The URL API retrieves the corresponding record from Cosmos DB.

5\. The redirect service receives the original URL.

6\. A click event is submitted to the URL API.

7\. The redirect service returns an HTTP 302 response.



\### 5.3 Analytics



1\. A user requests analytics from the frontend.

2\. The frontend contacts the analytics service.

3\. The analytics service retrieves statistics through the URL API.

4\. The URL API reads the relevant records from Cosmos DB.

5\. Analytics information is returned to the frontend.



\## 6. Data Storage Design



The Azure deployment uses Azure Cosmos DB for NoSQL.



\*\*Database:\*\* `linkforge`



Two containers are configured:



| Container | Partition key | Purpose |

|---|---|---|

| `url` | `/shortCode` | Stores shortened URL records |

| `clicks` | `/shortCode` | Stores click-event records |



The application maps its internal URL identifiers to the Cosmos DB data model.



URL records contain information such as:



\- Short code

\- Original URL

\- Click count

\- Record type



Click-event records contain information such as:



\- Event identifier

\- Short code

\- User agent

\- Creation timestamp

\- Record type



The database account was configured for serverless capacity.



\## 7. Azure Infrastructure



The Azure deployment uses the following resources:



| Resource | Azure resource name | Region |

|---|---|---|

| Resource Group | `rg-linkforge-azure` | Resource group |

| Cosmos DB | `linkforge-cosmos` | East US 2 |

| Container Registry | `linkforgeacr2026` | East US |

| Container Apps Environment | `managedEnvironment-rglinkforgeazur-ad1c` | West US 2 |

| Frontend Container App | `linkforge-frontend` | West US 2 |

| URL API Container App | `linkforge-url-api` | West US 2 |

| Redirect Container App | `linkforge-redirect` | West US 2 |

| Analytics Container App | `linkforge-analytics` | West US 2 |

| Key Vault | `kv-linkforge-gb2026` | East US |



\### 7.1 Public Application Endpoints



| Service | Endpoint |

|---|---|

| Frontend | https://linkforge-frontend.yellowground-fcf075e9.westus2.azurecontainerapps.io |

| URL API | https://linkforge-url-api.yellowground-fcf075e9.westus2.azurecontainerapps.io |

| Redirect | https://linkforge-redirect.yellowground-fcf075e9.westus2.azurecontainerapps.io |

| Analytics | https://linkforge-analytics.yellowground-fcf075e9.westus2.azurecontainerapps.io |



\## 8. Container Image Management



Azure Container Registry stores the container images used by the Container Apps.



Registry:



`linkforgeacr2026.azurecr.io`



Application image repositories:



\- `frontend`

\- `url-service`

\- `redirect-service`

\- `analytics-service`



The registry admin account is disabled.



Managed Identity and repository-level permissions are used for the Container Apps image-pull configuration.



\## 9. Identity and Security Architecture



The URL API uses a system-assigned Managed Identity to authenticate to Azure Cosmos DB.



The identity has the Cosmos DB Built-in Data Contributor data-plane role.



The Container Apps also use Managed Identity for their configured Azure Container Registry access.



The registry uses repository-level permissions rather than enabling its admin credentials.



The Key Vault resource has been provisioned as part of the secrets-management architecture. Application-level Key Vault secret retrieval has not yet been verified and should not be considered a completed integration.



\## 10. Backup and Disaster Recovery



The production Cosmos DB account uses Continuous Backup with the Continuous7Days tier.



A separate Cosmos DB account named `linkforge-restore-test` was created to test recovery.



The restore operation recovered:



\- Database: `linkforge`

\- Container: `url`

\- Container: `clicks`



The restored account was inspected through Azure Cosmos DB Data Explorer. The recovered data included five URL records and ten click-event records at the time of inspection.



The restored account is a recovery test environment. The production application remains connected to the original Cosmos DB account.



\## 11. Availability and Operational Considerations



The URL API was configured with a minimum replica count of one to reduce cold-start delays affecting the redirect workflow.



The redirect service has an increased HTTP request timeout when communicating with the URL API.



Application-level error diagnostics were added to improve troubleshooting.



The current architecture uses independently deployed Container Apps for the four services.



\## 12. Known Limitations and Future Improvements



The following are potential improvements beyond the verified deployment:



\- Complete and verify application-level Key Vault secret retrieval.

\- Implement centralized application monitoring and alerting.

\- Configure automated deployment through GitHub Actions.

\- Add automated integration and end-to-end tests.

\- Evaluate custom domains and managed TLS configuration.

\- Review production scaling and availability requirements.

\- Document and execute a controlled recovery cutover procedure.

\- Deploy an equivalent AWS architecture for cloud-platform comparison.



\## 13. Architecture Summary



LinkForge demonstrates the deployment of a multi-language, containerized application on Microsoft Azure.



The project combines frontend hosting, independently deployed backend services, persistent NoSQL storage, container image management, Managed Identity, role-based access control, and tested database recovery.



The architecture provides practical experience with Docker, service-to-service communication, Azure Container Apps, Azure Cosmos DB, Azure Container Registry, and cloud identity management.
