# Interview Labs learning roadmap

The product is a bank of explanations a learner can use offline. A developer should be able to trace a result, diagnose a failure and explain a design decision using the same card. AI can supply additional examples and feedback. Java, Python and GenAI share this learning model.

The Coach loads 3,905 cards across Java (2,901), Python (734) and AWS (270). The GenAI path links 146 of these cards across eight stages. All Python cards have offline foundations. All 240 imported AWS cards and 30 supplements have official service references. On 19 December 2026 the owner approved proceeding with the pending items and waived further owner review. Independent learner judgments and hosted test results are recorded only when observed. See the [current audit](CURRENT_STATE_AUDIT.md).

## Implementation tracker

On 14 December 2026, the project owner approved continuing the pending roadmap in this order: Java factual review, Interview Coach evaluation and release checks, Python deep-dive foundations, then AWS service reviews. Record evidence for each batch. Independent factual approval, learner assessments and candidate-specific leadership outcomes require their respective contributors.

| Order | Work and dependency | Acceptance evidence |
|---|---|---|
| 0. Establish the baseline | Count the loaded cards and public IDs before adding material. Inspect the parser, review ledger, provider and learner entry points. | Reproducible inventory, duplicate-title candidates, offline gaps and local test results in the [current state audit](CURRENT_STATE_AUDIT.md). |
| 1. Review Java | Start with changed review revisions and the 425 foundation drafts. Work in batches of 8–10. Check the runtime version, run the linked example where applicable, label illustrative measurements and verify one failure case. The owner accepted the current material on 19 December 2026 and waived a further review pass. | Each approved revision has an ID, digest, reviewer, date and evidence. Changed answers return to the review queue. Track unresolved claims and personalized leadership prompts separately. |
| 2. Extend Python foundations | All 734 Python cards have foundations, including the five Coach pipeline cards. Preserve source cards and examples in future edits. Reuse the topic skills and Markdown parser. | For each batch, compare original IDs and links, run examples, verify a plain-language explanation through the offline entry point and measure the decrease in uncovered cards. |
| 3. Establish a GenAI learning domain | Inventory the existing Java and Python RAG, evaluation, agent and MCP cards. Map shared concepts and language-specific examples before creating domain navigation. | One continuous fundamentals-to-architecture path covers retrieval, evaluation, data handling and cost. Existing bookmarks and source attribution resolve to the original cards. |
| 4. Expand question discovery | Reuse the local revision registry, exact-content matching, approval workflow and source permissions. Evaluate semantic matches against human-labeled pairs before proposing merges. Scheduling depends on approved sources and explicit quota, pause and retry behavior. | Replayed pages preserve membership. Revoked content can be withdrawn. A similar title alone cannot merge two cards or publish a draft. [Discovery design](interview-coach/docs/knowledge/architecture.md) |
| 5. Improve learner navigation | Extend topic, practice, progress and revision controls. Show curated content by level and test the missing-content path. Verify keyboard focus, narrow-screen navigation and persisted learner state. | A learner finds a concept, opens an example, studies a follow-up and resumes the same card from a stable ID on desktop and mobile. |
| 6. Verify release readiness | Exercise offline mode, live-provider failure, request budgets, backup restoration, source withdrawal and load. Hosted integration tests need a designated test environment. | Record scoped results and skips. Publish coverage, approval and validation counts independently. Resolve critical errors before release. |

## Content standard and technical review checklist

Use one canonical entry per learning objective. Begin with the prerequisite and a definition. Show the mechanism with an example, then give a production symptom, a diagnostic observation and a decision that changes the outcome. Use the existing section labels so the Coach can retrieve the material offline. Extend a card with alternative spoken lengths when they serve distinct levels. Keep hypothetical metrics visibly illustrative.

For each review, record the supported runtime or framework version, the exact claim and its primary reference. For executable material record the entry point, expected result and observed result, including an edge case. For design questions record the assumptions that would change the choice. For leadership material the candidate supplies the action and outcome. A passing parser test establishes structure; factual approval requires a review of the identified revision.

## Architecture decisions and maintained documents

- The [Java and Python answer-quality plan](PLAN_ANSWER_QUALITY.md) owns topic priorities, learner answer structure and review history. The [audit](CURRENT_STATE_AUDIT.md) owns current counts, quality measurements and the change record.
- The [knowledge architecture](interview-coach/docs/knowledge/architecture.md), [content model](interview-coach/docs/knowledge/content.md) and [delivery plan](interview-coach/docs/knowledge/delivery.md) own storage, provenance, permissions and rollout. Keep source-specific metadata and immutable revisions there.
- Extend the existing Coach provider entry point for AI integration. Keep card selection and curated retrieval independent of a provider. Before adding another live provider, test equivalent streaming, cancellation, output limits, usage reporting and credential failure. Add per-request accounting and enforce a budget before dispatch.
- Keep level navigation within a card. Retrieve the chosen card's own sections or its linked foundation. Show available material and identify a missing level explicitly. Reuse existing practice, revision and progress views and retain their question IDs.

## AWS knowledge-bank update

The native AWS bank, curated GenAI links, study plans and local mocks are implemented. The [AWS review and prioritized backlog](AWS/README.md) tracks factual approval, per-service coverage, legacy-bank enrichment and production checks.

The first service expansion adds ten original cards each for CloudFormation, CDK and SageMaker AI. The SQS, Lambda and SNS documentation reviews cover linked delivery and processing failures. The EventBridge and Step Functions review covers routing, replay, target delivery and workflow recovery. The EC2 and Auto Scaling review covers capacity, pricing, instance access, health checks and rolling replacement. The Elastic Load Balancing review covers routing, target health and connection handling. The VPC review covers private service access, subnet controls and hybrid connectivity. The 19 December pass completed S3, EBS and the remaining service topics through Bedrock. Record any future independent reviewer decisions separately.
