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
    D[("Azure Cosmos DB")]

    U --> F
    F --> A
    F --> R
    F --> J
    R --> A
    J --> A
    A --> D
```

## Technology Stack

| Layer | Technology | Purpose |
|---|---|---|
| Frontend | React, Vite, Nginx | User interface |
| URL API | Python, FastAPI | URL management and data operations |
| Redirect | C++, Crow | Short-link resolution and redirects |
| Analytics | Java, Spring Boot | Statistics and analytics |
| Containers | Docker | Application containerization |
| Database | Azure Cosmos DB | Persistent data storage |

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
