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
