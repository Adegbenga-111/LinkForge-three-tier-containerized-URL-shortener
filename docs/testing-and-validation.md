\# LinkForge — Testing and Validation



\## 1. Overview



This document records the validation activities performed during the development and Azure deployment of LinkForge.



Testing covered:



\- Docker image builds.

\- Frontend availability.

\- URL API health and functionality.

\- URL creation and retrieval.

\- Redirect behavior.

\- Click-event recording.

\- Analytics retrieval.

\- Azure Cosmos DB persistence.

\- Recovery validation.



The purpose is to distinguish verified deployment results from tests that remain outstanding.



\## 2. Testing Environment



| Item | Configuration |

|---|---|

| Operating system | Windows 11 |

| Shell | Windows PowerShell |

| Container engine | Docker Desktop |

| Cloud platform | Microsoft Azure |

| Application hosting | Azure Container Apps |

| Database | Azure Cosmos DB for NoSQL |

| Container registry | Azure Container Registry |



The local project directory is:



```text

C:\\Users\\user\\LinkForge

```



\## 3. Docker Image Build Validation



All four application components were built successfully using local validation tags.



\### 3.1 Frontend Build



Command:



```powershell

docker build `

&#x20; --build-arg VITE\_API\_URL=https://linkforge-url-api.yellowground-fcf075e9.westus2.azurecontainerapps.io `

&#x20; --build-arg VITE\_REDIRECT\_URL=https://linkforge-redirect.yellowground-fcf075e9.westus2.azurecontainerapps.io `

&#x20; --build-arg VITE\_ANALYTICS\_URL=https://linkforge-analytics.yellowground-fcf075e9.westus2.azurecontainerapps.io `

&#x20; -t linkforge-frontend:validation `

&#x20; ./frontend

```



Result:



\- Docker build completed successfully.

\- Vite production build completed.

\- Nginx production image was exported.



\### 3.2 URL API Build



Command:



```powershell

docker build `

&#x20; -t linkforge-url-api:validation `

&#x20; ./services/url-service

```



Result:



\- Docker build completed successfully.



\### 3.3 Redirect Service Build



Command:



```powershell

docker build `

&#x20; -t linkforge-redirect:validation `

&#x20; ./services/redirect

```



Result:



\- Docker build completed successfully.



\### 3.4 Analytics Service Build



Command:



```powershell

docker build `

&#x20; -t linkforge-analytics:validation `

&#x20; ./services/analytics

```



Result:



\- Docker build completed successfully.

\- Maven packaging used `-DskipTests package`.



\*\*Important:\*\* The analytics build validated packaging and compilation. It did not execute the automated test suite.



\### 3.5 Build Summary



| Service | Image tag | Result |

|---|---|---|

| Frontend | `linkforge-frontend:validation` | Passed |

| URL API | `linkforge-url-api:validation` | Passed |

| Redirect | `linkforge-redirect:validation` | Passed |

| Analytics | `linkforge-analytics:validation` | Passed |



All four Docker image builds completed successfully.



\## 4. Frontend Availability Test



The deployed frontend was checked using PowerShell.



Command:



```powershell

Invoke-WebRequest `

&#x20; -Uri "https://linkforge-frontend.yellowground-fcf075e9.westus2.azurecontainerapps.io"

```



Observed result:



```text

HTTP 200 OK

```



This confirmed that the frontend endpoint was reachable and returned a successful HTTP response.



\## 5. URL API Validation



\### 5.1 Health Check



The URL API health endpoint was checked.



Endpoint:



```text

https://linkforge-url-api.yellowground-fcf075e9.westus2.azurecontainerapps.io/health

```



The health response confirmed that the application was running with Cosmos DB configured as its storage provider.



\### 5.2 URL Creation



A test URL was submitted:



```text

https://www.microsoft.com

```



The API returned the short code:



```text

NvW6MJK

```



The creation operation succeeded.



\### 5.3 URL Retrieval



The newly created record was retrieved using:



```text

GET /api/urls/NvW6MJK

```



The API returned the original destination URL:



```text

https://www.microsoft.com

```



This validated URL creation and retrieval through the deployed API.



\## 6. Redirect Service Validation



The redirect service was tested using the generated short code.



Endpoint:



```text

https://linkforge-redirect.yellowground-fcf075e9.westus2.azurecontainerapps.io/NvW6MJK

```



The first test returned:



```text

BadGateway

```



The issue was investigated during deployment troubleshooting.



The URL API minimum replica count was configured to one to reduce cold-start delays in the redirect workflow.



A subsequent test returned:



```text

HTTP 302 Found

```



The response included the destination:



```text

https://www.microsoft.com/

```



A successful redirect response was measured at approximately 1.468 seconds.



This measurement describes the redirect request response, not the time required for the destination website to finish loading.



\## 7. Click-Event Validation



The URL API click-event endpoint was tested.



Endpoint:



```text

POST /api/events/click

```



The API returned:



```json

{

&#x20; "accepted": true

}

```



This confirmed that the click-event request was accepted.



\## 8. Analytics Validation



\### 8.1 Analytics Health Check



Endpoint:



```text

https://linkforge-analytics.yellowground-fcf075e9.westus2.azurecontainerapps.io/health

```



The response confirmed:



```json

{

&#x20; "service": "ok",

&#x20; "status": "java-analytics"

}

```



\### 8.2 Overall Statistics



The analytics endpoint was queried:



```text

GET /stats

```



One recorded response was:



```json

{

&#x20; "total\_links": 1,

&#x20; "total\_clicks": 4

}

```



\### 8.3 Short-Code Analytics



The short-code analytics endpoint was tested:



```text

GET /stats/NvW6MJK

```



The response included:



\- Short code.

\- Original URL.

\- Click count.

\- Click-event information.



A subsequent click-event test was accepted, and another query reported an increased click count.



The recorded click count reached five during this validation sequence.



These values are observations from the test session, not fixed expected production totals.



\## 9. Cosmos DB Persistence Validation



The production database was configured with:



```text

Database: linkforge

```



Containers:



```text

url

clicks

```



The URL API used Cosmos DB as its storage provider.



Successful URL creation, retrieval, and click-event operations provided application-level evidence that the API was communicating with its configured persistent storage.



The separate recovery exercise also confirmed that the database and both containers could be restored and inspected.



\## 10. Cross-Service Validation



The following application flows were validated during deployment:



\### URL Creation



```text

Frontend → URL API → Cosmos DB

```



\### URL Redirection



```text

Visitor → Redirect Service → URL API → Cosmos DB

```



The redirect service returned HTTP 302 after the deployment troubleshooting changes.



\### Analytics



```text

Frontend → Analytics Service → URL API → Cosmos DB

```



The analytics service returned overall and short-code statistics.



These results demonstrate successful operation of the tested service paths. They do not constitute a complete automated end-to-end test suite.



\## 11. Test Results Summary



| Test | Expected result | Observed result |

|---|---|---|

| Frontend availability | HTTP 200 | Passed |

| URL API health | Healthy response | Passed |

| URL creation | Short code returned | Passed |

| URL retrieval | Original URL returned | Passed |

| Redirect | HTTP 302 | Passed after troubleshooting |

| Click event | Accepted response | Passed |

| Analytics health | Healthy response | Passed |

| Overall analytics | Statistics returned | Passed |

| Short-code analytics | URL and click details returned | Passed |

| Frontend Docker build | Successful build | Passed |

| URL API Docker build | Successful build | Passed |

| Redirect Docker build | Successful build | Passed |

| Analytics Docker build | Successful packaging | Passed; tests skipped |

| Cosmos DB recovery | Database and records restored | Passed |



\## 12. Tests Still Outstanding



The following tests were not established as completed during this deployment exercise:



\- Automated unit-test execution across all services.

\- Full browser-based end-to-end testing.

\- Concurrent URL creation and load testing.

\- High-volume redirect testing.

\- Failure injection and resilience testing.

\- Container restart and recovery testing.

\- Security vulnerability scanning.

\- Formal performance benchmarking.

\- Automated CI/CD pipeline validation.



These are recommended future improvements.



\## 13. Evidence Collection



Suggested screenshots for `docs/evidence/`:



```text

11-application-tests.png

12-frontend-http-200.png

13-url-api-health.png

14-url-creation.png

15-url-retrieval.png

16-redirect-http-302.png

17-analytics-health.png

18-analytics-results.png

```



Where possible, capture the actual PowerShell output rather than recreating test results manually.



Avoid exposing credentials, tokens, account keys, or other sensitive information in screenshots.



\## 14. Conclusion



The LinkForge Azure deployment passed the recorded Docker build, service availability, URL creation, URL retrieval, redirect, click-event, analytics, and database recovery checks.



The redirect workflow required troubleshooting before it returned the expected HTTP 302 response.



The project has verified operational functionality across its principal application services. Automated test coverage, load testing, and formal end-to-end validation remain future improvements.
