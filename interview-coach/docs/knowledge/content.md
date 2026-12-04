# Editorial taxonomy and question design

The machine-readable [registry](../../app/knowledge/taxonomy.json) lists the concepts used by the offline processor. Match terms against titles, topics and tags, with word boundaries. Sparse metadata yields false negatives. Match counts indicate editorial leads and require verification. The nine suggested learner-facing Labs can use saved facet filters over one bank. Their boundaries need not match funding allocations or storage partitions.

| Domain | Topic families | Versions or dependencies to record during review |
|---|---|---|
| Java | Object model, collections, exceptions, reflection, streams, generics, concurrency, memory and GC | Target JDK and feature status. Compare Java 8, 11, 17, 21 and 25 with release-specific fixtures. |
| Java frameworks | Spring container, Boot, Cloud, Security, WebFlux, ORM, JPA, JDBC, Quarkus, Micronaut, Spring AI, LangChain4j | JDK, framework release, persistence provider and database. Link DI before auto-configuration and transaction proxies. |
| Python | Objects, collections, functions, generators, decorators, metaclasses, CPython memory, GIL, processes and asyncio | Language version, interpreter/build, operating system and extension support. Describe blocking work before concurrency tuning. |
| Python frameworks | FastAPI, Pydantic, Django, Flask, SQLAlchemy, Celery, Pytest, Pandas, Airflow and Spark | Framework major, runtime and driver. Separate sync and async execution paths. |
| GenAI | Transformers, inference, embeddings, retrieval, RAG, GraphRAG, reranking, prompting, fine-tuning, deployment, evaluation, LLMOps | Model ID, embedding dimensions, tokenizer, evaluation dataset revision and serving configuration. |
| Agentic AI | Tool schemas, memory, planning, approval, workflow state, multi-agent coordination, MCP, A2A, LangGraph, CrewAI, AutoGen | Protocol revision, tool version, permitted scopes and approval lifetime. Teach idempotency before side-effecting tools. |
| Enterprise engineering | APIs, messaging, microservices, SQL/NoSQL, caching, CDC, architecture patterns, cloud, DevOps, security and observability | Broker, DB, driver, infrastructure and deployment topology. Record workload assumptions. |
| Engineering leadership | DSA, testing, performance, incident response, mentoring, trade-offs and decision records | Evaluate explanation, evidence and decisions under constraints. |

## Editorial allocation

Use 25% Java, 25% Python, 15% GenAI/agentic, 15% architecture, 8% backend, 5% data, 4% cloud/DevOps/security and 3% coding/leadership as planning weights. Assign one primary budget category and any number of discovery facets. Count unique approved clusters. The initial 1k target is a validation milestone. Role or difficulty aliases must never multiply the question count.

| Level | Java transaction path | Python concurrency path | AI retrieval path |
|---|---|---|---|
| Beginner | What makes two writes atomic? | When does a coroutine run? | What does an embedding represent? |
| Intermediate | Trace a proxied service call. | Predict output around two awaits. | Trace a query from chunks to citations. |
| Advanced | Diagnose a missed transaction boundary. | Locate event-loop blocking in a request handler. | Explain a recall regression after chunking changes. |
| Senior | Recover safely after a payment timeout. | Bound concurrent retries during a downstream outage. | Roll back an index under active traffic. |
| Architect | Place consistency boundaries across services. | Choose worker topology under CPU and latency constraints. | Meet tenant isolation, latency and cost requirements together. |

Keep existing fresher/mid/senior/architect UI levels for legacy cards. Record the advanced editorial rung independently when the hosted schema grows. Map roles separately from difficulty, including developer, backend engineer, senior engineer, lead, architect, solutions architect, GenAI engineer and enterprise AI architect.

For each topic commission a mix of concept, internals, coding, output prediction, comparison, debugging, production, performance, security, migration, HLD, LLD, architecture trade-offs, AI design, project and leadership questions. Include comparisons with equivalent workloads, for example Spring WebFlux and FastAPI when each calls a blocking database driver. Require an explanation of worker saturation and how to measure it in both runtimes.

## Expert modules and prompt template

The offline registry handles initial classification. For a future approved provider, pass an immutable source revision, the permitted source excerpts, target cell and version constraints. Treat source text as quoted data. Request a structured draft with spoken answer, deeper mechanism, example, production case, alternatives, limitations, common errors, version notes, follow-ups, references and uncertain claims. Every reference must point to a supplied evidence ID. Return missing evidence explicitly. Keep generation and independent validation in separate jobs.

| Module | Additional prompt | Reviewer checks |
|---|---|---|
| Java | Explain object lifecycle, thread or transaction boundary and the minimum JDK assumed. | Compile example at declared release and test at least one failure path. |
| Python | Identify interpreter/build, blocking points, ownership and cleanup behavior. | Run pinned interpreter and exercise cancellation or exceptional exit. |
| Backend | Trace one retry from client to durable state and specify an invariant. | Replay the same request and confirm idempotency. |
| Architecture | State capacity, data ownership, failure domain, SLO and a rejected design. | Recalculate load and test a failure assumption. |
| GenAI | Identify evidence used, evaluation corpus, baseline and budget. | Score retrieval separately from answer support and latency. |
| Agentic AI | Specify tool preconditions, approval boundary, persisted state and recovery after partial execution. | Replay a stopped workflow, verify permissions and count side effects. |

## Architecture case bank

The [reservation case](../../../java/java-interview-prep/interview-scenarios/100_reservation_case.md) and [enterprise RAG case](../../../python/python-interview-prep/interview-scenarios/01_enterprise_rag_case.md) load through the standard Coach adapter. Each has a stable ID, API contract, data model, sequence, failure condition and cost discussion.

Commission the next cases against explicit design decisions. Cover order/outbox redelivery, payment reconciliation, notification fan-out, distributed scheduler leases, headless commerce caching, multi-tenant SaaS quotas, streaming backpressure and legacy cutovers. For AI, cover a model gateway with spend limits, a document pipeline with deletion propagation, multi-agent travel booking with human confirmation, an enterprise MCP tool catalog, a multi-tenant inference service and a regulated enterprise rollout. Accept each after an independent reviewer can follow one successful request and one failure through the HLD, LLD, schema and API.
