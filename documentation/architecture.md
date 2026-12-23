# LinkForge — System Architecture

## 1. Project Overview

LinkForge is a multi-language URL shortening platform built with four
application components and Docker Compose.

The project demonstrates containerization, service networking, REST API
communication, URL redirection, click tracking, and cloud infrastructure
integration.

## 2. Technology Stack

| Component | Technology | Responsibility |
|---|---|---|
| Frontend | React and Vite | User interface |
| URL API | Python and FastAPI | URL creation, resolution and storage |
| Redirect | C++ and Crow | Short-link resolution and HTTP redirection |
| Analytics | Java and Spring Boot | Analytics endpoints and statistics |
| Containerization | Docker and Docker Compose | Container builds and orchestration |
| Storage | Memory, Cosmos DB, DynamoDB | Data persistence options |

## 3. High-Level Architecture

```mermaid
flowchart TB
    U[User Browser]
    F[React Frontend :5173]
    A[Python FastAPI :8000]
    R[C++ Redirect :8081]
    J[Java Analytics :8082]
    D[(Storage Provider)]

    U --> F
    F --> A
    F --> R
    F --> J
    R --> A
    J --> A
    A --> D
4. Component Responsibilities
React Frontend
Provides the user interface and communicates with the API, redirect
service and analytics service.
Python URL API
Handles URL creation, URL lookup, click events and statistics.

Main endpoints:
Method	Endpoint	Purpose
GET	/health	Health check
POST	/api/urls	Create a short URL
GET	/api/urls/	Resolve a short code
POST	/api/events/click	Record a click
GET	/api/stats	Aggregate statistics
GET	/api/analytics/	Per-link analytics
C++ Redirect Service
Validates short codes, requests destination URLs from Python,
records click events and returns HTTP 302 redirects.
Java Analytics Service
Provides health, aggregate statistics, per-link statistics
and click-event forwarding through the Python API.
5. Data Flow
URL Creation
1. User submits a URL through React.
2. React sends the request to Python.
3. Python validates the URL and generates a seven-character code.
4. The storage layer saves the record.
5. Python returns the generated short code.
URL Redirection
1. Visitor opens a short link.
2. C++ receives and validates the code.
3. C++ requests the destination from Python.
4. C++ submits a click event.
5. C++ returns an HTTP 302 redirect.
Analytics
1. React requests analytics from Java.
2. Java forwards the request to Python.
3. Python retrieves URL and click-event records.
4. Java returns the results.
6. Storage Architecture
The Python storage layer supports three modes:
Provider	Configuration	Current status
Memory	DATABASE_PROVIDER=memory	Used by current Compose deployment
Azure Cosmos DB	DATABASE_PROVIDER=cosmos	Integration implemented; cloud deployment unverified
AWS DynamoDB	DATABASE_PROVIDER=dynamodb	Integration implemented; cloud deployment unverified
Memory storage is temporary and does not provide durable persistence
across application restarts.
7. Docker Compose Networking
Service	Container port	Published host port
Frontend	5173	5173
Python API	8000	8000
C++ Redirect	8081	8081
Java Analytics	8082	8082
The backend services communicate over the Docker Compose network.

The API has a health check. The redirect and analytics services wait
for the API to become healthy before starting.
8. Current Limitations
- Current Compose deployment uses in-memory storage.
- All four service ports are published on the host.
- Java CORS currently uses a hardcoded frontend origin.
- Click events use a generic user-agent value from the redirect service.
- DynamoDB statistics currently use table scans.
- Cloud high availability, autoscaling, backups and monitoring
  have not yet been demonstrated.
9. Planned Cloud Architecture
Microsoft Azure
Proposed services:
- Azure Container Registry
- Azure Container Apps or another suitable container platform
- Azure Cosmos DB
- Azure Virtual Network
- Azure Key Vault
- Azure Monitor and Log Analytics
Amazon Web Services
Proposed services:
- Amazon ECR
- Amazon ECS with Fargate
- Amazon DynamoDB
- Amazon VPC
- Application Load Balancer
- AWS Secrets Manager
- Amazon CloudWatch
These are proposed deployment components, not confirmed live deployments.
10. Future Engineering Objectives
1. Deploy persistent cloud storage.
2. Secure container deployment and network access.
3. Configure centralized logging and monitoring.
4. Implement backup and recovery.
5. Automate cloud infrastructure deployment.
6. Document Azure and AWS deployment procedures.
   

