\# LinkForge — Backup and Disaster Recovery



\## 1. Overview



This document describes the backup configuration and recovery validation performed for the LinkForge Azure deployment.



The production database uses Azure Cosmos DB for NoSQL.



The project initially used Periodic Backup and was subsequently migrated to Continuous Backup with the Continuous7Days tier.



A separate Cosmos DB account was restored to validate the recovery process.



The exercise demonstrates:



\- Cosmos DB backup configuration.

\- Migration to Continuous Backup.

\- Point-in-time restore.

\- Recovery into a separate database account.

\- Verification of recovered databases and containers.

\- Inspection of recovered application records.



\## 2. Production Database Configuration



Production Cosmos DB account:



| Property | Value |

|---|---|

| Account | `linkforge-cosmos` |

| Resource group | `rg-linkforge-azure` |

| Database | `linkforge` |

| Region | East US 2 |

| API | Azure Cosmos DB for NoSQL |

| Capacity mode | Serverless |



The database contains two application containers:



| Container | Partition key | Purpose |

|---|---|---|

| `url` | `/shortCode` | Shortened URL records |

| `clicks` | `/shortCode` | Click-event records |



\## 3. Initial Backup Configuration



The original backup policy was Periodic.



Recorded configuration:



```json

{

&#x20; "type": "Periodic",

&#x20; "backupIntervalInMinutes": 240,

&#x20; "backupRetentionIntervalInHours": 8,

&#x20; "backupStorageRedundancy": "Geo"

}

```



The policy specified periodic backups with a four-hour interval and eight-hour retention.



\## 4. Migration to Continuous Backup



The production account was migrated from Periodic Backup to Continuous Backup.



The selected tier was:



```text

Continuous7Days

```



Before migration, the project checked whether Synapse Link had been enabled. The user confirmed it had not been enabled and accepted the one-way migration.



The Azure CLI command used was:



```powershell

az cosmosdb update `

&#x20; --name linkforge-cosmos `

&#x20; --resource-group rg-linkforge-azure `

&#x20; --backup-policy-type Continuous `

&#x20; --continuous-tier Continuous7Days

```



\### 4.1 Verify the Backup Policy



```powershell

az cosmosdb show `

&#x20; --name linkforge-cosmos `

&#x20; --resource-group rg-linkforge-azure `

&#x20; --query backupPolicy `

&#x20; --output json

```



The verified configuration was:



```json

{

&#x20; "continuousModeProperties": {

&#x20;   "tier": "Continuous7Days"

&#x20; },

&#x20; "migrationState": null,

&#x20; "type": "Continuous"

}

```



The migration state was null, indicating that the migration was no longer reported as in progress.



\## 5. Recovery Test Objective



The purpose of the recovery exercise was to restore the production database into a separate Cosmos DB account without replacing or interrupting the production account.



The recovery target was:



```text

linkforge-restore-test

```



The production application remained connected to:



```text

linkforge-cosmos

```



This separation allowed recovery validation without changing the live application's database endpoint.



\## 6. Restore Timestamp



The restore operation requires a timestamp within the supported backup recovery window.



An initial attempt used a timestamp that Azure considered to be in the future.



The restore operation returned an error indicating that a future timestamp could not be used.



The timestamp was corrected using Azure's UTC time reference.



The timestamp used for the successful restore request was:



```text

2026-12-27T12:47:08Z

```



This troubleshooting step demonstrated the importance of using UTC timestamps and accounting for clock differences between the local machine and Azure.



\## 7. Restore Operation



The following command was used:



```powershell

az cosmosdb restore `

&#x20; --account-name linkforge-cosmos `

&#x20; --resource-group rg-linkforge-azure `

&#x20; --target-database-account-name linkforge-restore-test `

&#x20; --location eastus2 `

&#x20; --restore-timestamp "2026-12-27T12:47:08Z" `

&#x20; --databases-to-restore name=linkforge collections=url clicks

```



The command requested restoration of:



\- Database: `linkforge`

\- Container: `url`

\- Container: `clicks`



The first retry encountered a message indicating that the target account was already being created.



The target account was inspected instead of repeatedly submitting restore requests.



\## 8. Monitor Restore Provisioning



The target account initially reported:



```text

Creating

```



The account was checked using:



```powershell

az cosmosdb show `

&#x20; --name linkforge-restore-test `

&#x20; --resource-group rg-linkforge-azure `

&#x20; --query provisioningState `

&#x20; --output tsv

```



The provisioning state later returned:



```text

Succeeded

```



This confirmed that the restored account had completed provisioning.



\## 9. Verify the Restored Database



List databases on the restored account:



```powershell

az cosmosdb sql database list `

&#x20; --account-name linkforge-restore-test `

&#x20; --resource-group rg-linkforge-azure `

&#x20; --output table

```



The restored database was:



```text

linkforge

```



List the restored containers:



```powershell

az cosmosdb sql container list `

&#x20; --account-name linkforge-restore-test `

&#x20; --resource-group rg-linkforge-azure `

&#x20; --database-name linkforge `

&#x20; --output table

```



The recovered containers were:



```text

url

clicks

```



The restored account endpoint was:



```text

https://linkforge-restore-test.documents.azure.com:443/

```



\## 10. Grant Read Access for Verification



The user needed data-plane read access to inspect the restored records.



The Cosmos DB Built-in Data Reader role was assigned to the user's Entra identity.



Role definition ID:



```text

00000000-0000-0000-0000-000000000001

```



The principal ID was:



```text

5ccdb88d-ea43-4ed9-bf23-d4c9e6c84a58

```



The command used was:



```powershell

az cosmosdb sql role assignment create `

&#x20; --account-name linkforge-restore-test `

&#x20; --resource-group rg-linkforge-azure `

&#x20; --role-definition-id "00000000-0000-0000-0000-000000000001" `

&#x20; --principal-id "5ccdb88d-ea43-4ed9-bf23-d4c9e6c84a58" `

&#x20; --scope "/"

```



The role assignment succeeded.



Role assignment ID:



```text

fbaf29e7-a856-4789-9feb-ceffd335473f

```



This was a read-only data-plane role assignment for recovery inspection.



\## 11. Verify Recovered Records



The restored database was inspected using Azure Cosmos DB Data Explorer.



The inspection confirmed that records were present in both containers.



Observed record counts at the time of inspection:



| Container | Observed records |

|---|---:|

| `url` | 5 |

| `clicks` | 10 |



The production API had previously reported five URL records and nine click events at a different observation time.



The counts were not treated as an exact point-in-time parity comparison because the observations were made at different times.



The important recovery result was that both containers and their application records were present in the restored account.



\## 12. Recovery Results



<escape>\*\*Recovery test outcome: Successful.\*\*</escape>



The exercise verified the following:



| Validation | Result |

|---|---|

| Continuous Backup policy configured | Successful |

| Continuous7Days tier verified | Successful |

| Separate restore account created | Successful |

| Restore account provisioning completed | Successful |

| Database recovered | Successful |

| URL container recovered | Successful |

| Clicks container recovered | Successful |

| Read access configured for inspection | Successful |

| Recovered records inspected | Successful |



The live application remained connected to the original production account throughout the exercise.



The restored account was used only as a recovery test environment.



\## 13. Recovery Limitations



This exercise validates restoration and data inspection. It does not establish a complete production disaster-recovery cutover.



The following were not performed:



\- Switching the production application to the restored account.

\- Validating application writes against the restored account.

\- Measuring a formal Recovery Time Objective (RTO).

\- Measuring a formal Recovery Point Objective (RPO).

\- Testing automated failover.

\- Testing recovery into a different Azure region.



These should be treated as future disaster-recovery improvements.



\## 14. Cost and Cleanup Considerations



The restored Cosmos DB account is a separate Azure resource and may incur charges while it remains provisioned.



Do not delete it until recovery evidence has been captured and the test is no longer needed.



Before cleanup, verify the target account and confirm that no application depends on it.



The production account `linkforge-cosmos` must not be deleted as part of test cleanup.



\## 15. Evidence to Capture



The following screenshots should be stored in `docs/evidence/`:



1\. Production Cosmos DB account and database.

2\. Continuous Backup policy showing `Continuous7Days`.

3\. Restore account showing provisioning state `Succeeded`.

4\. Restored `linkforge` database.

5\. Restored `url` and `clicks` containers.

6\. Data Explorer showing recovered URL records.

7\. Data Explorer showing recovered click-event records.



Suggested filenames:



```text

07-backup-policy.png

08-restore-account.png

09-restored-containers.png

10-restored-data.png

```



Ensure screenshots do not expose account keys, access tokens, or other sensitive values.



\## 16. Conclusion



The LinkForge recovery exercise demonstrates the configuration of Cosmos DB Continuous Backup and the restoration of a database into a separate Azure Cosmos DB account.



The successful recovery of the database, both containers, and their records provides practical evidence of backup and recovery capability.



The exercise also documents real troubleshooting involving timestamp validation and asynchronous Azure resource provisioning.
