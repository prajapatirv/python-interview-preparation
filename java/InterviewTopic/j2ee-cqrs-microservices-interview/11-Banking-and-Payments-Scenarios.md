# Module 11 — Banking and payments domain scenarios

Illustrative interview practice. The source PDF frames a banking and payments context (the product name "GlobalPAYPlus" appears there as a case setting). Nothing here describes any real employer's architecture; every design is a hypothetical teaching case. Regulatory points are summaries for interview use, not legal advice: verify against the current standard before quoting a requirement.

### Q113 [senior] What does PCI DSS mean for a Java payment application?
qid: jcq-113
tags: j2ee-cqrs, payments, security, compliance
objective: concept

**Start here: the concepts**
PCI DSS is the security standard for organisations that store, process or transmit payment card data. The cheapest way to comply is to keep card data out of your systems as far as possible.

**What the interviewer is checking**
Practical engineering consequences rather than reciting the twelve requirements.

**How I answer it**
- Context: a service that accepts card payments through a gateway.
- Scope reduction: use hosted fields or a redirect from the payment provider so the card number (PAN) never reaches your servers; store a token instead. Tokenisation shrinks the audit scope dramatically.
- If you must handle PAN: do not store the card verification value after authorisation, encrypt stored PAN with strong keys held in an HSM or KMS, mask it when displayed (first six and last four at most), and keep it out of logs, traces, URLs and error messages.
- Network and access: segment the cardholder data environment, restrict access by role, use multi-factor authentication for administrative access and keep audit logs of access.
- Engineering: TLS for all transport, dependency patching and vulnerability scanning, secure development and code review, separate duties between developers and production access.
- Logging: structured logs with masking filters and tests that assert no PAN pattern appears in logs.
- Version: PCI DSS 4.0.1 is the current version at the time of writing; verify requirements and deadlines with the official documents or your assessor.

**Trade-offs and what can go wrong**
A debug log line that prints a request body can put card data in your log system and bring it into scope. Assuming the gateway makes you fully out of scope without checking is a common mistake.

**Practical check**
Search your logging configuration for a masking rule and write a test that logs a sample PAN and asserts it is masked.

**Follow-ups to expect**
- *Tokenisation versus encryption?* A token has no mathematical relation to the PAN and is useless outside the vault; encrypted data can be decrypted with the key.
- *Who validates compliance?* A qualified assessor or a self-assessment depending on volume.

**60-second answer**
I minimise scope by never touching card numbers: hosted fields, tokens, masked logs. Where data must be stored it is encrypted with managed keys, access is segmented and audited, and the pipeline scans for vulnerabilities and secrets.

**Further reading**
- [PCI Security Standards Council](https://www.pcisecuritystandards.org/)

### Q114 [senior] What are ISO 20022 and SEPA, and how do they affect system design?
qid: jcq-114
tags: j2ee-cqrs, payments, iso-20022
objective: concept

**Start here: the concepts**
ISO 20022 is a global standard for rich, structured financial messages in XML. SEPA (Single Euro Payments Area) harmonises euro credit transfers and direct debits across participating European countries, and its schemes use ISO 20022 messages.

**What the interviewer is checking**
Awareness of message families and the consequences for models, validation and migration.

**How I answer it**
- Context: a bank modernising from legacy formats such as SWIFT MT messages to ISO 20022 (MX) messages.
- Message families: `pain` (customer initiation, for example `pain.001` credit transfer initiation), `pacs` (interbank clearing and settlement, for example `pacs.008` and status `pacs.002`), `camt` (cash management and statements, for example `camt.053`).
- Impact on design: richer, structured data (full party names and addresses, purpose codes, remittance information) than older formats, so the internal model must carry it without losing fields; truncation causes compliance and straight-through-processing problems.
- Implementation: schema-validated XML with XSD, JAXB-generated types or a dedicated library, an anti-corruption layer mapping to the domain (Module 05, Q48), and test fixtures from published examples.
- SEPA specifics: IBAN and BIC validation, euro currency, a defined execution time per scheme, and SEPA Instant Credit Transfer which settles within seconds around the clock, requiring always-on availability and tight timeouts; the EU Instant Payments regulation widens its reach (verify current dates).
- Cross-border: SWIFT's move from MT to ISO 20022 for cross-border payments had a coexistence period that has ended; verify the current status.
- Translation between MT and MX can lose data; design for the richer format internally and downgrade only at the edge.

**Trade-offs and what can go wrong**
Mapping rich fields into a narrow internal model loses information. Schema versions differ between schemes and networks; pin and test them.

**Practical check**
Map one `pain.001` to a domain `PaymentOrder` and list any field you would lose.

**Follow-ups to expect**
- *Why XML and not JSON?* The standard defines XML schemas; JSON representations exist for some APIs but the network formats are XML.
- *How do you validate?* XSD plus business rules (IBAN checksum, currency, limits).

**60-second answer**
ISO 20022 gives rich, structured messages (`pain`, `pacs`, `camt`) and SEPA uses them for euro payments. I keep a rich internal model, validate against schemas, translate at the edge through an anti-corruption layer and design for always-on instant payment timeouts.

**Further reading**
- [ISO 20022 overview](https://www.iso20022.org/)

### Q115 [senior] How do you implement maker-checker (four-eyes) approval in a Spring Boot service?
qid: jcq-115
tags: j2ee-cqrs, payments, security, workflow
objective: design

**Start here: the concepts**
Maker-checker requires that one person creates or changes something (the maker) and a different person approves it (the checker) before it takes effect.

**What the interviewer is checking**
Server-side enforcement, state modelling and auditability.

**How I answer it**
- Context: high-value payments or changes to beneficiary details need approval by a second authorised person.
- Model the request as a state machine: `DRAFT`, `PENDING_APPROVAL`, `APPROVED`, `REJECTED`, `EXECUTED`, with an explicit transition table and a version for optimistic locking.
- Rules enforced in the service and aggregate, not in the UI: the approver must differ from the maker, must hold the checker role, may need a higher authority for larger amounts (tiered limits) and cannot approve an expired request.
- Spring Security: roles or permissions from the token and method-level checks (`@PreAuthorize`) for coarse access, plus a domain check that compares the approver with the creator.
- Execution only after approval, with the amount and beneficiary bound to the approval (a hash of the approved details), so the maker cannot change them after approval.
- Audit: immutable records of who did what and when, with the reason for rejection; events for notifications.
- Idempotency and concurrency: two checkers approving at once must result in one execution (Module 03, Q29).
- Expiry and escalation: pending items time out or escalate.

**Trade-offs and what can go wrong**
Approval of a mutable request lets the maker alter it afterwards. Role checks done only in the front end can be bypassed.

**Practical check**
Try to approve your own request and expect a `403` or a domain error, then approve as another user and verify the audit trail.

**Follow-ups to expect**
- *Event sourcing fit?* Natural: each transition is an event with its actor.
- *Delegation?* Time-boxed delegation records with their own audit.

**60-second answer**
I model approvals as a state machine enforced server-side: the approver must differ from the maker and hold the right role and limit, the approval is bound to a hash of the approved details, execution happens once after approval and every transition is audited.

**Further reading**
- [Spring Security method security](https://docs.spring.io/spring-security/reference/servlet/authorization/method-security.html)

### Q116 [architect] How do you design a payment ledger with double-entry bookkeeping?
qid: jcq-116
tags: j2ee-cqrs, payments, ledger
objective: design

**Start here: the concepts**
In double-entry bookkeeping every transaction records equal debits and credits across accounts, so the books always balance and every movement of value can be traced.

**What the interviewer is checking**
Immutability, atomicity and how balances are derived and protected.

**How I answer it**
- Context: a transfer of 100 from account A to account B, plus a fee.
- Model: a `ledger_entry` table with `entry_id`, `transaction_id`, `account_id`, `direction` (debit or credit), `amount` (decimal or minor units), `currency`, `posted_at`, and a reference to the business event. A transaction is a set of entries that sum to zero per currency (A debit 101, B credit 100, fee revenue credit 1).
- Immutability: entries are append-only; mistakes are corrected by reversing entries, never by update or delete.
- Atomicity: all entries of a transaction are written in one database transaction, and a database or application check enforces that debits equal credits.
- Balances: derive from entries (sum) and keep a running balance or snapshot per account for speed, protected by an optimistic version or a row lock when a balance check precedes a debit.
- Idempotency: a unique constraint on the transaction's business key prevents double posting.
- Operations: end-of-day trial balance (total debits equal total credits), reconciliation with external statements (Q117), and archive policies.
- Money handling: `BigDecimal` or minor units with explicit currency, no floating point (Module 01, Q8).
- It fits event sourcing and CQRS: entries are the events, balances are projections (Module 06, Q58).

**Trade-offs and what can go wrong**
A mutable balance column without entries loses the audit trail. Posting in several transactions without a saga leaves unbalanced books after a failure.

**Practical check**
Post a transfer, assert the entries sum to zero, then attempt an unbalanced post and confirm it is rejected.

**Follow-ups to expect**
- *Pending versus posted balances?* Holds are separate entries or a separate table so available balance accounts for pending items.
- *Multi-currency?* Entries per currency and FX gain or loss accounts (Q118).

**60-second answer**
An append-only ledger of balanced debit and credit entries written atomically per transaction, corrected only by reversals, with idempotent posting keys, derived and snapshotted balances, and a daily trial balance and reconciliation.

**Further reading**
- [Double-entry bookkeeping](https://en.wikipedia.org/wiki/Double-entry_bookkeeping)

### Q117 [architect] Design a payment reconciliation system.
qid: jcq-117
tags: j2ee-cqrs, payments, reconciliation
objective: design

**Start here: the concepts**
Reconciliation compares your internal records with external records (bank statements, scheme files, processor reports) to find missing, duplicated or different transactions.

**What the interviewer is checking**
Pipeline thinking, matching rules, exception handling and auditability.

**How I answer it**
- Context (hypothetical): nightly and intraday reconciliation between the internal ledger and bank statements.
- Ingestion: receive statements over SFTP or API (for example `camt.053`), store the raw file unchanged with a checksum, parse and normalise into a common transaction format; ingestion is idempotent by file id and statement sequence.
- Matching: exact match on a stable reference and amount first; then tolerance rules (amount equal, date within a window, fuzzy reference); one-to-many and many-to-one matches for batched settlements; each match records the rule used.
- Outcomes: `MATCHED`, `UNMATCHED_INTERNAL`, `UNMATCHED_EXTERNAL`, `AMOUNT_MISMATCH`, `DUPLICATE`; exceptions go to a work queue with ageing, ownership and resolution notes.
- Scale: partition by date and account, process with Spring Batch or Kafka Streams, keep state per run, make runs restartable (Module 02, Q21).
- Controls: totals by day must equal the sum of matched and unmatched items; sign-off by a second person for adjustments (maker-checker, Q115); adjustments become new ledger entries (Q116).
- Reporting and audit: reconciliation status per day, unreconciled value, ageing buckets and a complete trail from each decision back to source records.
- Operability: alerts when a statement is late or counts differ.

**Trade-offs and what can go wrong**
Loose fuzzy matching creates false matches that hide real breaks. Missing statements can look like a mass of unmatched internal items.

**Practical check**
Run a day with a duplicated bank line and a missing internal payment and check both are reported.

**Follow-ups to expect**
- *Real time or batch?* Both exist; real time catches issues sooner but needs streaming and complete data.
- *Where does event sourcing help?* Decisions as events give a full audit.

**60-second answer**
Ingest and store raw statements idempotently, normalise, match by exact then tolerance rules, classify outcomes into an exception workflow with ageing and approvals, post adjustments through the ledger, and make everything restartable and auditable.

**Further reading**
- [Spring Batch](https://docs.spring.io/spring-batch/reference/)

### Q118 [senior] How do you handle foreign exchange in a multi-currency payment system?
qid: jcq-118
tags: j2ee-cqrs, payments, fx
objective: design

**Start here: the concepts**
FX conversion needs an exchange rate, a rounding rule, a validity window and an accounting treatment of any difference.

**What the interviewer is checking**
Quote handling, precision and the effect on the ledger.

**How I answer it**
- Context: a customer sends 1,000 USD and the beneficiary receives EUR.
- Rates: obtain from a rate provider through a service with caching, a source and timestamp stored with every quote; separate mid-market rate from the customer rate that includes a margin.
- Quote and lock: show the customer a quote valid for a short time (for example 30 seconds), store it with an expiry and the rate id, and use exactly that rate on execution; if it expired, requote and ask again.
- Precision: use `BigDecimal` with a defined scale per currency (minor units differ: JPY 0, USD and EUR 2, KWD 3) and a stated rounding mode; round at defined points to avoid cent drift.
- Ledger: record both legs in their currencies with FX position or gain and loss accounts so each currency's entries balance (Q116).
- Resilience: the rate provider is a dependency; if it is down, use the last valid rate only within a stated tolerance and age, otherwise refuse new quotes (Module 08, Q92 for the fallback principle).
- Audit: keep the rate, margin, fee and rounding steps so any amount can be recomputed.
- Conflicts: negative or stale rates are rejected by validation.

**Trade-offs and what can go wrong**
Using a stale rate loses money or breaches rules. Converting twice through an intermediate currency compounds rounding.

**Practical check**
Convert a set of amounts with different currencies and verify results against a reference calculation.

**Follow-ups to expect**
- *Where is the margin stored?* As a separate component so reporting can show revenue.
- *Hedging?* A treasury concern; the system exposes net positions per currency.

**60-second answer**
Quotes carry source, timestamp, expiry and margin and are locked for a short window, amounts use `BigDecimal` with per-currency scale and explicit rounding, both currency legs balance in the ledger, and an unavailable rate provider leads to bounded stale use or refusal.

**Further reading**
- [ISO 4217 currency codes](https://www.iso.org/iso-4217-currency-codes.html)

### Q119 [architect] Design fraud detection and AML screening around a payment flow.
qid: jcq-119
tags: j2ee-cqrs, payments, fraud, kafka
objective: design

**Start here: the concepts**
Fraud detection asks "is this payment likely to be fraudulent?" in near real time. Anti-money-laundering (AML) screening asks "does this payment or party match sanctions lists or suspicious patterns?" and has regulatory reporting duties.

**What the interviewer is checking**
Latency-aware design, decision outcomes and human review.

**How I answer it**
- Context (hypothetical): payments must be scored within a few hundred milliseconds before authorisation.
- Inputs: the `payment.initiated` event with card or account, device, location, amount and history.
- Real-time checks: velocity (payments per card in the last hour, kept in Redis counters or Kafka Streams windows), amount anomaly against the customer's baseline, new country or device, blocklists; a rules engine for explicit policies and an ML model service for scoring, called with a timeout and a safe default.
- Decisions: `APPROVE`, `REVIEW`, `BLOCK`, published as events (`payment.fraud.approved` and so on); the payment service proceeds only on approval.
- Sanctions and AML: synchronous screening against sanctions lists before acceptance for the parties involved; transaction monitoring for patterns (structuring, rapid movement) runs asynchronously on the event stream, raising cases for investigators and regulatory reports.
- Review workflow: a case-management view built from events, with maker-checker for decisions and a full audit.
- Failure policy: if the fraud service is down, define a documented fallback (hold for review or apply a conservative limit) rather than approving blindly (Module 08, Q92); avoid unbounded latency with timeouts and bulkheads.
- Feedback loop: confirmed outcomes feed model retraining and rule tuning; track false-positive and false-negative rates.
- Privacy and governance: minimise personal data in events, control access and keep decision explanations for customers and regulators.

**Trade-offs and what can go wrong**
Too strict rules block legitimate customers; too loose lose money. Model decisions need explainability where regulation requires it.

**Practical check**
Define the decision latency budget and what happens at each step when the model service takes longer than that budget.

**Follow-ups to expect**
- *Streaming or request-response?* Request-response for the authorisation gate, streaming for monitoring and enrichment.
- *Where does Kafka Streams fit?* Windowed velocity features (Module 07, Q84).

**60-second answer**
A scoring step with rules, velocity counters and a model service under a strict timeout produces approve, review or block events; sanctions screening is synchronous, AML monitoring is asynchronous with case management and audit, and a documented fail-safe applies when the service is down.

**Further reading**
- [FATF recommendations](https://www.fatf-gafi.org/en/topics/fatf-recommendations.html)

### Q120 [senior] Tell me about a project where you used these patterns. How do you answer without inventing experience?
qid: jcq-120
tags: j2ee-cqrs, behavioral, resume
objective: behavioral

**Start here: the concepts**
Interviewers for a senior role ask about your own work to see judgement, ownership and honesty. This card is a scaffold: fill every blank from your own tickets, commits and design documents. Nothing in it is a statement about your career.

**What the interviewer is checking**
That your story is specific, that you separate what you did from what the team did and that you can describe trade-offs, failures and measurable results.

**How I answer it**
- Context (CONFIRM from your own history): the system, the business problem, scale (requests, data volume, number of services) and your role.
- Problem: the pain that triggered the design (for example duplicate payments on retries, slow reads, a monolith that blocked releases).
- Options considered: two or three alternatives and why you rejected them (for example dual writes versus outbox, 2PC versus saga).
- What you built: the specific pattern, the technology and your contribution in the first person; say clearly what a colleague or architect owned.
- Result (CONFIRM numbers): latency, error rate, deployment frequency, incidents avoided; if you do not have measurements, say what you observed and how you would measure.
- A failure or surprise: something that went wrong and what you changed (a rebalance storm, an outbox table that grew, a projection bug).
- Lessons and what you would do differently now.
- Prepare six stories: a production incident, a migration, a performance fix, a design disagreement, mentoring or leading, and a quality or security improvement. Map each to this stack: Strangler migration, CQRS or outbox, Kafka consumer, resilience, CI/CD, Angular integration.
- If you have not used a pattern in production, say so, then explain what you have studied, built in a lab and how you would approach it. That is more credible than an invented story.

**Trade-offs and what can go wrong**
Vague team-level claims ("we used Kafka") do not show your depth. Invented details collapse under one follow-up question.

**Practical check**
Write each story in six lines (context, problem, options, action, result, lesson) and rehearse it aloud in two minutes.

**Follow-ups to expect**
- *What would you do differently?* A concrete change with a reason.
- *How did you measure success?* A metric with a before and after.

**60-second answer**
I give the context and my role, the problem, the options I rejected and why, what I built personally, the measured result, one thing that went wrong and what I learned. Where I lack production experience I say so and describe how I would approach it.

**Further reading**
- [STAR method for behavioural answers](https://en.wikipedia.org/wiki/Situation,_task,_action,_result)
