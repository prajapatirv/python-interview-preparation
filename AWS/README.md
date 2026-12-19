# AWS question bank and implementation review

## Study the bank

Select **AWS** in Interview Coach. Choose Cloud foundations, Architecture interviews or Serverless and GenAI to study a plan or start a focus-topic mock interview. **Find questions** accepts AWS as a scope. Try `duplicate records`, open the SQS card, compare **Quick answer** with **Learn**, and expand the PAL option after answering the scenario yourself. Quick revision reads the direct answer. Learn adds the definition, reasoning, implementation and source status. The ten Bedrock cards are also accessible through the cross-stack GenAI path.

## Original supplements and service review

The current bank has **270 AWS cards across 27 topics**. The document import accounts for the first 240. The following 30 cards are original learning exercises, separate from the supplied edition and its preview importer.

| Topic | Example decision |
|---|---|
| [AWS CloudFormation](topics/25.md) | Decide whether deleting a stack or replacing a resource requires a retention policy. |
| [AWS CDK](topics/26.md) | Predict how renaming a construct affects the logical ID and inspect the synthesized template. |
| [Amazon SageMaker AI](topics/27.md) | Choose batch, asynchronous, serverless or provisioned real-time inference for a workload. |

All 240 imported cards and 30 supplements have official service references. The 19 December 2026 pass checked the remaining 165 imported cards, added a practical exercise to each and retained the source-document IDs and PAL variants. The owner approved the bank and waived further review. The exercises are study scenarios. No AWS infrastructure was deployed.

## Imported edition

The supplied DOCX contains 255 numbered source questions. There are 240 topic questions and 15 PAL scenarios. Each of the 24 supplied topic sets has ten canonical cards. Each PAL scenario retains its question, original answer option and rationale on the topic card that teaches the same decision. Some topic sets combine services. Ten questions in the analytics set, for example, do not establish ten questions each on Athena, Glue and Redshift.

| PAL source | Topic source | Canonical question |
|---|---|---|
| Q01 | 01.05 | A worker commits an RDS transaction but crashes before deleting its message. How can duplicates be prevented? |
| Q02 | 01.02 | An order pipeline must preserve order per customer while processing customers in parallel. Which queue design? |
| Q03 | 13.05 | How should a cache survive primary node failure? |
| Q04 | 16.01 | An ALB web app needs protection from SQL injection and XSS. Which service? |
| Q05 | 14.02 | Developers may attach policies but must not escalate privileges. What guardrail? |
| Q06 | 11.01 | An existing unencrypted RDS database must be encrypted. What is the migration? |
| Q07 | 07.01 | A private EC2 instance needs outbound public IPv4 access. What architecture? |
| Q08 | 05.01 | A web application must increase capacity before an annual sale. Which scaling policy? |
| Q09 | 17.01 | A global website needs cached content close to viewers. Which service? |
| Q10 | 05.10 | A legacy DEV system runs only business hours. How can its compute bill be reduced today? |
| Q11 | 08.01 | How can a deleted object be recovered when versioning was enabled? |
| Q12 | 08.02 | How should seven-year compliance logs be stored cost-effectively? |
| Q13 | 17.04 | How can a content provider route users by country-specific licensing? |
| Q14 | 14.01 | An EC2 app needs S3 read access without keys. What should be used? |
| Q15 | 10.09 | Does EFS alone guarantee database-level ACID transactions? |

The curated cards in `topics/` are the runtime content. To compare another copy of this edition, run `python scripts/import_aws_bank.py AWS/AWS_Question_Bank_Expanded.docx NEW_PREVIEW_DIRECTORY` from the repository root. Use a new directory, inspect its diff against the curated cards, and retain the existing pinned IDs and revisions when applying edits. The preview intentionally reproduces the document before editorial changes. It rejects missing fields, unexpected or duplicate source IDs, and an existing destination. The importer reads Word paragraphs as data and does not execute examples. It does not require AWS credentials, an AI key, or a document-conversion service.

Source SHA-256: `28be3c63b84adcc5c4c19829e33518fd75b623006a21164b5bfd676b652d5092`. Roles, calibrated difficulty and independent factual approval were not supplied with the document. The published levels are editorial study levels. PAL option letters refer to the supplied edition; the imported text includes its explanations of alternatives.

## Technical and editorial findings

- The SQS/RDS card separates a visibility extension from protection against a repeated business effect. Its worked check commits order 42, interrupts the worker before deletion, and verifies that retrying leaves one durable result. The matching Python queue chapter now also distinguishes producer deduplication, consumer redelivery, SNS retries and replay. [SQS visibility](https://docs.aws.amazon.com/AWSSimpleQueueService/latest/SQSDeveloperGuide/sqs-visibility-timeout.html) and [FIFO deduplication](https://docs.aws.amazon.com/AWSSimpleQueueService/latest/SQSDeveloperGuide/FIFO-queues-exactly-once-processing.html)
- The legacy EC2 option remains available for exam context. The learner-facing answer explains scheduled start/stop and how to evaluate steady production commitments. [EC2 Scheduled Instances notice](https://docs.aws.amazon.com/AWSEC2/latest/APIReference/API_PurchaseScheduledInstances.html)
- The EFS card separates shared multi-AZ files from database transaction semantics. The tracing card recommends OpenTelemetry for new instrumentation and explains the X-Ray SDK maintenance transition. [EFS consistency](https://docs.aws.amazon.com/efs/latest/ug/features.html) and [AWS instrumentation migration](https://docs.aws.amazon.com/xray/latest/devguide/xray-sdk-migration.html)
- Every SQS, Lambda, SNS, EventBridge and Step Functions card now includes a service-specific documentation check. All 240 imported cards expose their original source IDs and dated service checks. The two DMS exercises distinguish migration setup from cutover validation. Two EC2 cost exercises distinguish a single instance schedule from a fleet rollout.

## Requirements, architecture and acceptance

| Prompt area | Existing capability and decision | Verification or remaining work |
|---|---|---|
| Assessment, taxonomy and metadata (4-6, 10-12) | FastAPI loads Markdown through stack and topic skill files. AWS joins the same library as Java and Python. Each card has a pinned ID, title, difficulty, topic, source section and searchable text. PAL is a variant of an existing record. | Inventory on 19 December 2026 is 2,901 Java, 729 Python and 270 AWS cards. Individual-service coverage and prerequisite/role metadata still need editorial review. |
| Answer structure and learning UI (7-9, 19-20) | Answer, What, Why and How share one Markdown record. Quick answer, Learn, practice/reveal, bookmarks and local mock comparison consume it. Plans reuse the existing track selector. | Check every imported record for four populated sections. Audit legacy cards for meaningful reasoning before assigning the same four-section label. Dedicated architect and hands-on views require suitable authored material. |
| Ingestion and duplicate handling (12-14) | Local, edition-specific DOCX preview groups by source ID, validates the four fields and retains source references. Explicit PAL mappings and the existing title search support editorial comparison. | New layouts require parser review. Keep edits in Git, inspect source diffs, and review close matches before extending the import to other documents. |
| Generation, evaluation and approval (13-16) | The shared provider layer already supports offline and optional Claude use. The knowledge registry records revisions and reviewer decisions. Use stored answers for reading and mock practice. | For a selected section, draft with: "Given this question, role, source passages and revision, write only the requested Answer, What, Why or How section; cite evidence, identify uncertainty, and supply a validation example." Review the diff and record evidence before promotion. Configurable weighted quality scoring, batch generation budgets and reviewer calibration remain backlog items. |
| Storage and API (17-18) | Git versions canonical Markdown. SQLite or hosted Supabase stores learner attempts; the knowledge registry uses revision, membership and review records. The import requires no schema migration. Existing stack, topic, question, round and plan APIs resolve AWS IDs. `GET /api/questions/search?q=...&scope=aws` uses paginated results. | Preserve bookmarks when editing. A reviewer can compare Git revisions and restore selected content in a new commit. End-user revision comparison and selective restore are future UI work. |
| Security, performance and cost (21-22) | The import runs locally and reads the document XML only. No upload route, cloud resources or AI generation jobs were added. Learner and reviewer auth boundaries remain in the existing app. Search indexes cards in process. | Inspect external links and imported prose before publication. Validate production quotas, hosted policies, cache size and cold-start/topic loads at larger scale. |
| Testing and release (23-27) | Real-bank tests check all AWS IDs, four sections, PAL mapping, three plans, AWS search isolation and cross-stack GenAI links. | Live Supabase tests require credentials. Independent factual sign-off and learner comprehension require separate evidence. |

## Prioritized backlog

1. Completed the initial service checks for all 240 imported cards. Refresh the dated references when AWS guidance or a card changes.
2. Measure coverage per individual service and learning objective. CloudFormation, CDK and SageMaker AI now each have a separate ten-card supplement. Split combined sets for coverage reporting and add genuinely distinct exercises where fewer than ten are available.
3. The SQS retry exercise now links to the Java Kafka replay case, which walks through a unique database key and a transaction. The Python worker retry and Java queue links remain available on the same SQS card.
4. Pilot section-level quality scoring with independent reviewers. Use the prompt's proposed dimensions as a starting rubric. A critical factual error blocks approval regardless of the aggregate score.
5. Evaluate learner feedback, accessibility and response time before expanding diagram rendering, hands-on labs or scheduled ingestion. Require explicit approval for paid infrastructure or destructive migrations.

## Validation evidence

The Coach suite passed 114 tests. Four live Supabase cases were skipped without credentials. Ruff, 297 index line links and 36 Java/Python content pairs passed. A clean preview extracted all 255 source IDs, and all 240 AWS cards produced points in the offline mock. Chrome verified AWS-scoped search, the original card URL, both answer modes, PAL reveal and return to results. Existing headings in the edited Python queue chapter matched the baseline.

Supplement validation: all 30 titles ranked first for an exact-title AWS search and matched their stored direct answer in offline practice. Chrome followed the CDK-to-CloudFormation replacement link and the AWS-to-Python retry link. The Coach suite passed 114 tests, with four live Supabase tests skipped without credentials.

## Lambda service review

All ten Lambda cards now include service guidance checked against official references and a practical check. Start with S3 invocation and execution-role permissions, then compare SQS partial responses for standard and FIFO queues. Rehearse the crash-after-commit case before changing concurrency or retry limits. The exercises are local study scenarios; live account behavior and independent sign-off remain unverified.

## SNS service review

All ten SNS cards include AWS references and a practical exercise. Start with fan-out, run the filter-scope thought experiment, then compare a denied queue delivery with a successful delivery followed by a failing Lambda worker. The failure-diagnosis card links to the SQS redrive and Lambda partial-batch cards. No live AWS resources were provisioned.

## EventBridge and Step Functions service review

For a mock interview, start with an invoice event. Explain which rule matches a paid invoice, then trace what happens if EventBridge cannot start the target workflow. Once the workflow starts, explain which task should retry and how many attempts it gets. Compare your answer with cards 04.01, 04.10 and 04.07 in the [EventBridge and Step Functions topic](topics/04.md).
