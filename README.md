# LinkForge
### Multi-Language URL Shortener | Azure Container Apps | Cloud Infrastructure

LinkForge is a multi-language, containerized URL shortening platform built with React, Python, C++ and Java.

The application consists of four independently deployed services hosted on Microsoft Azure Container Apps. It uses Azure Cosmos DB for persistent storage, Azure Container Registry for container image management, and Microsoft Entra Managed Identity for passwordless database authentication.

This project demonstrates practical cloud infrastructure engineering, container deployment, service communication, identity and access management, database persistence, and backup and recovery.

## Azure Deployment Architecture

```mermaid
flowchart TB
    U["User Browser"]

    subgraph Azure["Microsoft Azure"]
        subgraph ACA["Azure Container Apps"]
            FE["Frontend<br/>React + Nginx"]
            API["URL API<br/>Python + FastAPI"]
            RED["Redirect Service<br/>C++ + Crow"]
            ANA["Analytics Service<br/>Java + Spring Boot"]
        end

        ACR["Azure Container Registry"]
        DB[("Azure Cosmos DB<br/>linkforge")]
        ID["System-assigned Managed Identity"]
        KV["Azure Key Vault"]
        BK["Continuous Backup<br/>Continuous7Days"]
        RT[("Separate Restore Test Account")]
    end

    U --> FE
    FE --> API
    FE --> RED
    FE --> ANA
    RED --> API
    ANA --> API
    API --> DB

    ACR -. "Container images" .-> ACA
    ID -->|"Data-plane RBAC"| DB
    DB --> BK
    BK -. "Point-in-time restore" .-> RT
    KV -. "Provisioned; application retrieval unverified" .-> ACA
```

## Deployed Application Services

The application is deployed as four independent Azure Container Apps.

| Service | Technology | Port | Responsibility |
|---|---|---:|---|
| Frontend | React, Vite, Nginx | 80 | User interface and URL management |
| URL API | Python, FastAPI | 8000 | URL creation, resolution, database operations and click-event storage |
| Redirect | C++, Crow | 8081 | Short-code resolution, click-event submission and HTTP redirects |
| Analytics | Java, Spring Boot | 8082 | Aggregate and individual URL analytics |

### Public Azure Endpoints

| Service | Endpoint |
|---|---|
| Frontend | [Open LinkForge](https://linkforge-frontend.yellowground-fcf075e9.westus2.azurecontainerapps.io) |
| URL API | [URL API](https://linkforge-url-api.yellowground-fcf075e9.westus2.azurecontainerapps.io) |
| Redirect | [Redirect Service](https://linkforge-redirect.yellowground-fcf075e9.westus2.azurecontainerapps.io) |
| Analytics | [Analytics Service](https://linkforge-analytics.yellowground-fcf075e9.westus2.azurecontainerapps.io) |

## Azure Infrastructure

| Azure Service | Resource | Purpose |
|---|---|---|
| Azure Container Apps | Four application instances | Application hosting |
| Azure Container Registry | `linkforgeacr2026` | Container image storage |
| Azure Cosmos DB for NoSQL | `linkforge-cosmos` | Persistent application data |
| Microsoft Entra Managed Identity | URL API system-assigned identity | Passwordless database authentication |
| Cosmos DB Data-plane RBAC | Built-in Data Contributor | Database access authorization |
| Azure Key Vault | `kv-linkforge-gb2026` | Provisioned secrets management |
| Cosmos DB Continuous Backup | Continuous7Days | Point-in-time recovery |

## Security and Identity

The URL API uses a system-assigned Managed Identity to authenticate to Azure Cosmos DB through Azure Identity's `DefaultAzureCredential`.

Implemented security controls include:

- Passwordless Cosmos DB authentication using Managed Identity.
- Cosmos DB Built-in Data Contributor data-plane role assignment.
- Azure Container Registry admin account disabled.
- Repository-level permissions for container image access.
- Separation of application services and their identities.

**Key Vault limitation:** Azure Key Vault has been provisioned, but application-level secret retrieval has not yet been verified. This is documented as outstanding work, not a completed integration.

## Backup and Recovery

The production Cosmos DB account uses Continuous Backup with the `Continuous7Days` tier.

A separate account, `linkforge-restore-test`, was used to validate point-in-time recovery.

The recovery exercise verified:

| Recovery validation | Result |
|---|---|
| Continuous Backup policy | Verified |
| Seven-day recovery tier | Verified |
| Separate restore account | Provisioned successfully |
| Database recovered | `linkforge` |
| URL container recovered | 5 records |
| Clicks container recovered | 10 records |
| Recovered records inspected | Successful |
| Original production account | Left untouched |

The exercise demonstrates database restoration and data verification without disrupting the original production database.

It does not claim a completed production failover or formal RTO/RPO validation.

See [Backup and Recovery Documentation](docs/backup-and-recovery.md).

## Technology Stack

| Layer | Technology |
|---|---|
| Frontend | React, Vite, Nginx |
| Backend API | Python, FastAPI |
| Redirect Service | C++, Crow, libcurl |
| Analytics | Java, Spring Boot |
| Containerization | Docker |
| Local Orchestration | Docker Compose |
| Cloud Hosting | Azure Container Apps |
| Container Registry | Azure Container Registry |
| Database | Azure Cosmos DB for NoSQL |
| Identity | Microsoft Entra ID, Managed Identity |
| Backup | Cosmos DB Continuous Backup |
| Secrets Management | Azure Key Vault (provisioned; retrieval unverified) |

## Application Features

- Generate short URLs from destination URLs.
- Resolve short codes and redirect visitors.
- Record click events.
- Display aggregate link and click statistics.
- Retrieve analytics for individual short links.
- Support multiple storage backends in the Python storage implementation, including memory, Azure Cosmos DB and AWS DynamoDB.

## Local Development

The application can also be built and run locally using Docker Compose.

### Prerequisites

- Docker Engine
- Docker Compose plugin
- Git

### Clone the repository

```bash
git clone https://github.com/Adegbenga-111/LinkForge-three-tier-containerized-URL-shortener.git
cd LinkForge-three-tier-containerized-URL-shortener
```

### Start the application

```bash
docker compose up -d --build
```

### Check running services

```bash
docker compose ps
```

### View service logs

```bash
docker compose logs -f
```

### Stop the application

```bash
docker compose down
```

**Note:** The local Docker Compose configuration is separate from the Azure deployment. Its default demonstration storage configuration may use in-memory storage, which does not provide durable data across application restarts.

## Project Documentation

Detailed implementation and operational documentation:

| Document | Description |
|---|---|
| [System Architecture](docs/architecture.md) | Application components, architecture and data flow |
| [Azure Deployment Guide](docs/azure-deployment-guide.md) | Azure resources, container images, deployment and validation |
| [Security and Identity](docs/security-and-identity.md) | Managed Identity, Cosmos DB RBAC, ACR permissions and Key Vault status |
| [Backup and Recovery](docs/backup-and-recovery.md) | Continuous Backup and recovery validation |
| [Testing and Validation](docs/testing-and-validation.md) | Application and deployment validation |
| [Troubleshooting](docs/troubleshooting.md) | Deployment issues and resolutions |
| [Command Log](docs/command-log.md) | Deployment and operational commands |
| [Cost Management](docs/cost-management.md) | Azure resource cost considerations |

## Future Improvements

- Verify application-level Key Vault secret retrieval.
- Implement centralized monitoring, logging and alerting.
- Introduce GitHub Actions CI/CD.
- Add automated integration and end-to-end testing.
- Evaluate private endpoints and more restrictive ingress controls.
- Implement infrastructure as code using Bicep or Terraform.
- Document and test production disaster-recovery cutover.

## Project Objectives

LinkForge demonstrates practical experience with:

- Multi-service application architecture.
- Docker containerization and deployment.
- Azure Container Apps and Azure Container Registry.
- Azure Cosmos DB and persistent data storage.
- Microsoft Entra Managed Identity and RBAC.
- Cloud backup, restoration and recovery validation.
- Troubleshooting and cloud operations.

## Author

**Adelaja Oluwagbenga Ayomide**

- GitHub: [Adegbenga-111](https://github.com/Adegbenga-111)
- LinkedIn: [Adelaja Oluwagbenga](https://www.linkedin.com/in/adelaja-oluwagbenga-8a2173211/)
