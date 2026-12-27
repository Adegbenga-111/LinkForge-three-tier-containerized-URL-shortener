# LinkForge
### Multi-Language URL Shortener | Three-Tier Containerized Architecture

LinkForge is a containerized URL shortening platform built with React,
Python, C++ and Java. It demonstrates multi-service application
architecture, Docker containerization, service communication,
URL redirection, click tracking and cloud infrastructure integration.

The project is focused on cloud infrastructure engineering, deployment,
networking, security, monitoring and operational reliability.

---

## Architecture

```mermaid
flowchart TB
    U["User Browser"]
    F["React Frontend"]
    A["Python FastAPI URL API"]
    R["C++ Redirect Service"]
    J["Java Spring Boot Analytics"]

    subgraph Azure["Microsoft Azure"]
        subgraph Apps["Azure Container Apps"]
            F
            A
            R
            J
        end

        C[("Azure Cosmos DB<br/>Database: linkforge")]
        K["Azure Key Vault<br/>Secrets Management"]
        M["Managed Identity<br/>Identity and RBAC"]

        B["Continuous Backup<br/>7-Day Point-in-Time Recovery"]
        T[("Restored Cosmos DB Account<br/>Recovery Test")]

        A --> C
        C --> B
        B -. "Point-in-time restore" .-> T

        M -. "Identity-based access" .-> A
        K -. "Secret access when configured" .-> Apps
    end

    U --> F
    F --> A
    F --> R
    F --> J
    R --> A
    J --> A
```

### Azure Backup and Recovery

- Cosmos DB Continuous Backup with a seven-day recovery window.
- Point-in-time restore into a separate Cosmos DB account.
- Recovery of the `linkforge` database and its `url` and `clicks` containers.
- Recovery test verified 5 URL records and 10 click records.
- Original production account remained untouched during the test.

### Azure Key Vault and Identity

- Azure Key Vault: `kv-linkforge-gb2026`.
- Managed identity is used for passwordless authentication to Cosmos DB.
- Cosmos DB access is controlled through data-plane RBAC.
- Key Vault is provisioned for secrets management. Application-level Key Vault secret retrieval has not yet been verified.

## Technology Stack

| Layer | Technology | Purpose |
|---|---|---|
| Frontend | React, Vite, Nginx | User interface |
| URL API | Python, FastAPI | URL management |
| Redirect | C++, Crow | Short-link resolution |
| Analytics | Java, Spring Boot | Statistics and analytics |
| Containers | Docker | Application containerization |
| Database | Azure Cosmos DB | Persistent storage |
| Secrets | Azure Key Vault | Secrets management |
| Identity | Azure Managed Identity | Passwordless authentication |
| Backup | Cosmos DB Continuous Backup | Seven-day point-in-time recovery |
| Registry | Azure Container Registry | Container image storage |
| Hosting | Azure Container Apps | Application hosting |

Features
- Generate short URLs from destination URLs.
- Resolve short codes and redirect visitors.
- Record click events.
- Display aggregate link and click statistics.
- Retrieve analytics for individual short links.
- Run four application services using Docker Compose.
- Support memory, Azure Cosmos DB and AWS DynamoDB storage modes
  in the Python storage implementation.
Current Deployment
The application has been deployed to an Ubuntu cloud VM using Docker Compose.
Service	Technology	Port
Frontend	React	5173
URL API	Python FastAPI	8000
Redirect	C++ Crow	8081
Analytics	Java Spring Boot	8082
The current demonstration deployment uses in-memory storage.
Data is not durable across application restarts.
Getting Started
Prerequisites
- Docker Engine
- Docker Compose plugin
- Git
Clone the repository
git clone https://github.com/Adegbenga-111/LinkForge-three-tier-containerized-URL-shortener.git
cd LinkForge-three-tier-containerized-URL-shortener


Start the application
docker compose up -d --build


Check running services
docker compose ps


View service logs
docker compose logs -f


Stop the application
docker compose down


The current Compose configuration defaults to the demonstration host
address 84.8.219.92. For a different host, set PUBLIC_HOST
before starting the application.

Example:
PUBLIC_HOST=YOUR_SERVER_IP docker compose up -d --build


Replace YOUR_SERVER_IP with your actual server IP address.
API Endpoints
Method	Endpoint	Description
GET	/health	API health check
POST	/api/urls	Create a short URL
GET	/api/urls/{code}	Resolve a short code
POST	/api/events/click	Record a click event
GET	/api/stats	Aggregate statistics
GET	/api/analytics/{code}	Individual link analytics
Cloud Infrastructure Roadmap
Microsoft Azure
Planned integration and deployment work:
- Azure Container Registry
- Azure Container Apps or suitable container hosting
- Azure Cosmos DB
- Azure networking and controlled ingress
- Azure Key Vault
- Azure Monitor and Log Analytics
Amazon Web Services
Planned integration and deployment work:
- Amazon Elastic Container Registry
- Amazon ECS with Fargate
- Amazon DynamoDB
- Amazon VPC
- Application Load Balancer
- AWS Secrets Manager
- Amazon CloudWatch
These are roadmap items. They are not represented as completed
cloud deployments.
Security and Operations Roadmap
- Secure management of environment variables and credentials.
- Restrict public access to internal services.
- Configure HTTPS and controlled ingress.
- Implement persistent storage and backup procedures.
- Centralize logs, metrics and alerts.
- Document incident troubleshooting and recovery.
Documentation
Project documentation:
- System Architecture
- Deployment Guide — planned
- Azure Infrastructure Plan — planned
- AWS Infrastructure Plan — planned
- Networking and Security — planned
- Monitoring and Logging — planned
- Troubleshooting — planned
Project Objectives
LinkForge is an infrastructure-focused portfolio project intended
to demonstrate practical understanding of:
- Linux server administration
- Docker and containerized applications
- Multi-service networking
- Cloud deployment architecture
- Azure and AWS infrastructure
- Monitoring, security and reliability
Author
Adelaja Oluwagbenga Ayomide
- GitHub: Adegbenga-111
- LinkedIn: Adelaja Oluwagbenga
