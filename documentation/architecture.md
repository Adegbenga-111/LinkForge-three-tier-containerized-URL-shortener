# LinkForge — System Architecture

## 1. Project Overview

LinkForge is a multi-language URL-shortening platform built with four application components using React, Python, C++, and Java.

The application demonstrates containerization, service communication, REST API integration, URL redirection, click tracking, persistent cloud storage, identity-based security, and cloud infrastructure deployment.

The project has two deployment environments:

- Local development using Docker Compose.
- Microsoft Azure deployment using Azure Container Apps and Azure Cosmos DB.

An AWS implementation is planned as a subsequent phase.

## 2. Technology Stack

| Component | Technology | Responsibility |
|---|---|---|
| Frontend | React, Vite, Nginx | User interface |
| URL API | Python, FastAPI | URL creation, lookup, storage |
| Redirect | C++, Crow | Short-link resolution and HTTP redirection |
| Analytics | Java, Spring Boot | Analytics endpoints and statistics |
| Containerization | Docker | Container image builds |
| Local orchestration | Docker Compose | Local multi-container deployment |
| Cloud hosting | Azure Container Apps | Hosting application services |
| Image registry | Azure Container Registry | Container image storage |
| Storage | Azure Cosmos DB for NoSQL | Persistent URL and click-event storage |
| Identity | Azure Managed Identity | Passwordless service authentication |
| Secrets management | Azure Key Vault | Centralized secrets management |
| Backup | Cosmos DB Continuous Backup | Seven-day point-in-time recovery |

## 3. Local Architecture

The local development environment uses Docker Compose.

```mermaid
flowchart TB
    U["User Browser"]
    F["React Frontend :5173"]
    A["Python FastAPI :8000"]
    R["C++ Redirect :8081"]
    J["Java Analytics :8082"]
    D[("Storage Provider")]

    U --> F
    F --> A
    F --> R
    F --> J
    R --> A
    J --> A
    A --> D
```

## 4. Azure Cloud Architecture

The Azure deployment uses independently deployed Container Apps.

```mermaid
flowchart TB
    U["User Browser"]

    subgraph AZ["Microsoft Azure"]
        subgraph CA["Azure Container Apps Environment"]
            F["Frontend - React / Nginx"]
            A["URL API - Python / FastAPI"]
            R["Redirect - C++ / Crow"]
            J["Analytics - Java / Spring Boot"]
        end

        ACR["Azure Container Registry"]
        C[("Azure Cosmos DB<br/>linkforge")]
        KV["Azure Key Vault"]
        MI["Managed Identity and RBAC"]
        B["Continuous Backup<br/>7-Day PITR"]
        T[("Separate Restored Cosmos DB Account")]
    end

    U --> F
    F --> A
    F --> R
    F --> J
    R --> A
    J --> A
    A --> C

    ACR -. "Container images" .-> CA
    MI -. "Identity-based authorization" .-> A
    KV -. "Secrets management integration" .-> CA
    C --> B
    B -. "Point-in-time restore" .-> T
```

**Architecture notes:**

- The URL API is the only application service with direct Cosmos DB access.
- Redirect and analytics services communicate with the URL API.
- Container images are stored in Azure Container Registry.
- Managed Identity provides passwordless Cosmos DB authentication.
- Key Vault is provisioned for secrets management; application-level secret retrieval remains to be verified.
- Cosmos DB Continuous Backup protects the database with a seven-day recovery window.
- Restores create a separate Cosmos DB account.

## 5. Component Responsibilities

### React Frontend

Provides the user interface and communicates with the URL API, redirect service, and analytics service.

The Azure deployment uses a production build served through Nginx.

### Python URL API

Handles:

- URL creation.
- URL lookup.
- Click-event recording.
- Aggregate statistics.
- Individual URL analytics.
- Storage-provider integration.

Main endpoints:

| Method | Endpoint | Purpose |
|---|---|---|
| GET | `/health` | Health check |
| POST | `/api/urls` | Create a short URL |
| GET | `/api/urls/{code}` | Retrieve a destination URL |
| POST | `/api/events/click` | Record a click |
| GET | `/api/stats` | Aggregate statistics |
| GET | `/api/analytics/{code}` | Per-link analytics |

### C++ Redirect Service

Validates short codes, requests destination URLs from Python, records click events, and returns HTTP 302 redirects.

### Java Analytics Service

Provides health, aggregate statistics, per-link statistics, and click-event forwarding through the Python API.

## 6.
