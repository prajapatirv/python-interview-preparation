# AI-assisted headless architecture

## Q1. What does headless architecture separate, and where do microservices fit?

**60-second answer**

The web storefront owns the page and Spring Boot owns the product and order contracts. A designer can change how a laptop comparison looks without teaching the mobile app new pricing rules. Headless describes that presentation boundary. Microservices answer a different question: which backend capabilities need their own deployments and data ownership? I would start with a modular Spring application and extract a service when independent scaling, releases or team ownership justify its operational cost.

**The concepts in practice**

Draw four boxes and assign a decision to each. The storefront decides which fields to display. The headless CMS owns editorial copy, such as a buying guide. Catalog and pricing own structured specifications, currency and the sellable offer. The assistant interprets a request and explains the records returned to it. Ask “who can change the amount the customer pays?” If the answer includes a React component, CMS paragraph or model response, the design has conflicting sources of truth.

**Worked example**

Marketing changes a campaign headline while an older Android app still uses the catalog API. Publish the new CMS revision and refresh the affected page. Android can continue requesting the same product representation. By contrast, replacing a numeric price in rupees with a numeric price in paise under the same field name silently multiplies the displayed price by 100 on old clients. Introduce explicit units and currency, release compatible readers and retire the legacy field after checking client usage. Separate deployment requires a compatibility policy.

**Interview follow-up**

*Does headless force client-side rendering or microservices?* No. A Next.js server can fetch the Spring API and send HTML for an indexable product page, then use client components for interactions such as changing quantity. Rendering location, public API design and the number of backend deployments are three independent choices. For a single-channel site with one team, compare the cost of another API and deployment against the actual need for channel reuse. [Next.js server and client components](https://nextjs.org/docs/app/getting-started/server-and-client-components)

## Q2. How does one product read reach web and mobile clients?

**60-second answer**

A web page or mobile screen sends a bounded search request to Spring Boot. Spring validates the filters, queries catalog and pricing, and returns a small DTO shared by both clients. The storefront may fetch published editorial copy separately. I design cache keys around the facts that change the response, and I explicitly separate a browse-time price from a checkout quote.

**The concepts in practice**

Trace a request for three INR laptops up to ₹80,000. For this example “up to” includes the boundary. The controller parses currency and amount in minor units, rejects a negative price and caps the page size. The service applies eligibility and price predicates *before* limiting results. It orders by the requested sort plus a stable product ID, projects just the fields needed for listing and returns a continuation cursor if there is another page. That ordering matters when many products share the same price.

```mermaid
flowchart TD
    W[React storefront or mobile app] -->|Browse or confirm checkout| API[Spring Boot APIs]
    W -->|Shopping question| A[Assistant orchestrator]
    A --> M[Language model]
    A -->|Scoped tool calls| API
    A -->|Published guides| R[Knowledge retrieval]
    API --> DB[(Catalog, stock and orders)]
    E[Editor] --> CMS[Headless CMS]
    CMS -->|Published revisions| R
```

**Example API contract**

```http
GET /api/products?currency=INR&maxPriceMinor=8000000&limit=3
```

```json
{
  "items": [{
    "sku": "DEV-16",
    "ramGiB": 16,
    "price": {"minor": 7499900, "currency": "INR"},
    "availability": "IN_STOCK"
  }],
  "nextCursor": null
}
```

Both clients can display ₹74,999 and an availability indicator. Neither needs the persistence schema. If the mobile app needs fewer fields, an overlapping REST projection may suffice. Consider GraphQL or a backend-for-frontend when channel-specific composition becomes expensive; measure payload size, server calls per page and query cost before adding another layer.

**Interview follow-up**

*Can a CDN cache this response?* A public catalog representation may be cacheable when its key includes the relevant filters, currency, market and locale. User-specific discounts change the representation. Keep them out of shared cached responses or apply an appropriate private caching policy. Use separate editorial and offer freshness budgets. An ETag can validate an unchanged representation; it cannot reserve stock. Recheck eligibility and price when issuing or confirming a quote. [HTTP caching semantics](https://www.rfc-editor.org/rfc/rfc9111.html)

## Worked system-design question

### Q3. How would you find three development laptops under ₹80,000 and help the customer buy one?

**60-second answer**

I use the model to interpret “development laptop” and explain trade-offs. The catalog enforces the budget, pricing issues the quote and the order service commits the purchase after explicit confirmation. I carry the same purchase identity through retries so a lost response can be reconciled. If only two laptops qualify, I show the two and explain why.

**The concepts in practice**

Separate hard constraints from preferences. For this question assume “under ₹80,000” means strictly less than 8,000,000 paise. If the user means a delivered total including tax or shipping, get the necessary location and perform that comparison on the applicable total. Treat RAM and CPU preferences as ranking signals unless the customer makes them mandatory. Retrieve exact prices and SKUs from structured services. A buying guide can explain why RAM matters; it cannot establish current sellable stock.

**Worked purchase**

1. Assume candidate A costs ₹74,999 with 16 GiB RAM, B costs ₹79,500 with 32 GiB and C costs exactly ₹80,000. Exclude C under the strict limit. Present A and B with their differing specs and IDs. Record the filters and source records behind the comparison.
2. The customer selects B. Issue a short-lived server quote bound to the authenticated customer, SKU, quantity and total. Display the amount and expiry. Bind confirmation to that quote; an old chat message saying “yes” is insufficient for a changed amount.
3. On confirm, validate ownership, expiry and available inventory. In a single-database design, create the pending order, reserve stock conditionally and record the intent to charge in one transaction. Enforce uniqueness for the purchase request. If inventory is a separate service, wait for a durable reservation result before starting payment and release the reservation on terminal failure.
4. Use a durable payment-attempt identity for the provider call. A successful provider response or verified provider event advances the order once. If the outcome is unknown, show pending and reconcile using the same attempt. Make reservation expiry and delayed payment success an explicit reconciliation case.

**Interview follow-up**

*The provider accepted the charge, but your worker crashed before saving the receipt. What does the customer see?* The order stays pending. A retry resumes the recorded attempt, obtains the provider outcome by its supported lookup, event or replay mechanism, and records the result with a conditional state transition. A second click returns the existing order. A fresh payment key would allow another charge. Check the provider’s retention and error semantics before choosing a replay policy. [Stripe idempotent requests](https://docs.stripe.com/api/idempotent_requests)

### Q4. Where does agent orchestration belong?

**60-second answer**

Keep ordinary browsing and checkout on deterministic APIs. Put orchestration behind the assistant endpoint where natural language, tool selection or paused workflows add value. A Java team can begin with Spring AI tools. I would introduce a separate persisted workflow service when approvals, retries or independent scaling warrant the extra deployment. The order service remains authoritative for the purchase.

**The concepts in practice**

A small assistant needs a model client, a fixed tool registry and a loop with deadlines. The application supplies schemas to the model, inspects a proposed tool invocation, executes the approved handler and gives the result back for explanation. Spring AI supports this pattern in the Java service. Design the deterministic search endpoint first; the UI and assistant then share its semantics. [Spring AI tool calling](https://docs.spring.io/spring-ai/reference/api/tools.html)

**Worked orchestration decision**

Suppose the customer compares products now and confirms ten minutes later on mobile. A graph can record `SEARCHED → QUOTED → AWAITING_CONFIRMATION → SUBMITTED`. Persist the workflow ID, authenticated owner, state version, quote reference, expiry and order reference. At resume, authenticate the new request and load the order or quote from its owner. Compare-and-set the workflow version so two devices cannot both advance the same approval. Keep secrets and unnecessary conversation history out of checkpoints.

A durable checkpointer can restore workflow progress after restart. It cannot make a remote side effect atomic with the checkpoint. If the order service committed and the graph crashed before saving `SUBMITTED`, retry with the stored purchase identity or look up its result. An in-memory checkpointer loses its state on process restart. [LangGraph persistence](https://docs.langchain.com/oss/python/langgraph/persistence)

**Interview follow-up**

*Why not start with product, comparison and checkout agents?* A separate model call for comparison can add latency and inconsistent interpretations where an ordinary comparator is testable. Split a step when it needs distinct permissions, evaluation or independent scaling. Give the assistant a maximum number of tool calls and an end-to-end deadline. On exhaustion, return known catalog matches or a resumable status instead of asking another agent to try indefinitely.

### Q5. How do tool calls work?

**60-second answer**

A tool call is a model proposal to run a named operation with structured arguments. The host chooses which tools to expose and executes allowed calls. The service still authenticates the caller and authorizes the operation on the specific resource. For an order lookup, the model supplies an order reference; the application supplies trusted identity. Only the verified service result can establish the order status.

**The concepts in practice**

A direct Spring AI callback is sufficient for one application. MCP is useful when multiple clients need a common discovery and invocation interface. A client can discover tool descriptions through `tools/list` and request execution via `tools/call`. The MCP adapter translates that request to a narrow service operation. Tool names and schemas describe capabilities; application policy determines whether this principal can exercise them. [MCP tools specification](https://modelcontextprotocol.io/specification/2025-11-25/server/tools)

**Worked order-status lookup**

1. The authenticated customer asks about order O-731. The model proposes `get_order_status({"orderId":"O-731"})`. The host validates the tool name and argument schema, then calls the order API with scoped credentials and trusted customer context.
2. The service scopes the lookup to the caller and tenant. For an authorized order it returns only the fields needed here, for example order reference, fulfillment state and last update. Payment details and unrelated profile fields have no role in the answer.
3. If the order is unavailable to this caller, give a consistent user-facing result and offer a route to the customer’s own order history. If the service times out, report that status could not be retrieved. An older chat message is insufficient evidence that the parcel shipped.
4. Record request correlation, operation, authorization outcome and duration. Limit retries for reads and keep raw credentials, full addresses and chat transcripts out of routine traces.

**Interview follow-up**

*Would the same contract work for a return or a purchase?* Mutations need additional evidence: authenticated ownership, current eligibility, a confirmed action and replay protection. Give a support assistant a narrowly scoped return-request tool if needed. Keep payment capture under the order workflow. Prove the boundary with two users who have valid sessions and distinct orders, then with a repeated authorized request.

## Q6. Which other workflows can use this architecture, and how would you evaluate them?

**60-second answer**

I choose a workflow by naming its authoritative data, the action an assistant may take, and the observable definition of success. Product advice, support, publishing and operations have different failure costs. I evaluate factual correctness and authorization alongside business outcomes; a smooth response or an increase in clicks alone tells me little about whether the workflow was safe or useful.

**The concepts in practice**

| Workflow | Source and permitted action | Evidence to inspect |
|---|---|---|
| Shopping | Apply constraints to current offers and explain returned SKUs | Eligible results, unsupported product claims, performance when no item qualifies |
| Support | Read the caller’s order and return policy, open a case when ambiguous | Correct order and eligibility, ownership checks, escalation completion |
| Editorial and translation | Draft localized descriptions against an approved revision | Factual fidelity, names and units, review and publication history |
| Campaigns | Rank approved, eligible offers using consented signals | Incremental conversion in a controlled experiment, opt-outs and returns |
| Operations | Summarize redacted telemetry for the on-call engineer | Traceable evidence for the diagnosis, false alarms and investigation time |

**Worked publishing pipeline**

An editor updates an English laptop guide. Save the source revision and locale with the generated Hindi draft. Validate that model numbers, units and quoted product attributes survive translation. Send the draft to preview and require an editor to publish. If the source revision changes while review is pending, flag the translation for re-review. The public storefront and customer retrieval index consume published revisions only. Track the active revision in each so an unpublish event also removes stale retrieval results. [Contentful preview API](https://www.contentful.com/developers/docs/references/content-preview-api/overview/)

**Interview follow-up**

*How would you score the shopping assistant before a release?* Freeze a catalog snapshot and create labeled cases for strict budgets, stale stock, missing attributes and empty results. Compute constraint compliance over returned products and separately measure how often the assistant finds an eligible product when one exists. A system returning no products could otherwise appear perfectly compliant. Review sampled claims against source fields, stratify by locale, then compare live cohorts on completed tasks, latency and cost. Treat an unauthorized result or unconfirmed purchase as a release blocker.

## Q7. How would you test the architecture under failure and roll it out?

**60-second answer**

I test the domain APIs and assistant separately, then inject failures where they interact. The release criteria include correct prices, a single order per confirmed intent and a usable browsing path when the model is down. I enable reads first, canary the assistant with limited traffic, and enable purchases only after replay and reconciliation work under failure.

**The concepts in practice**

Use contract tests for web and mobile response compatibility, deterministic fixtures for model tool proposals, and service integration tests with the real transactional storage. Separately evaluate the actual model on labeled requests. A deterministic stub can prove purchase invariants, while only a model evaluation can reveal whether a prompt change causes the assistant to misunderstand “under ₹80,000”.

**Failure drill**

| Injected fault | Expected customer behavior | Durable evidence |
|---|---|---|
| Stock sells out after recommendation | Selection reports unavailable and offers refresh | Reservation fails and no payment attempt starts |
| Quote expires or amount changes before confirmation | Display a new quote and request confirmation | Old confirmation cannot authorize the new amount |
| Drop the response immediately after order commit | Repeated click resolves to the same order | One order and one logical payment attempt for the purchase identity |
| Provider times out after accepting payment | Display pending until the outcome is known | Reconciliation reaches a terminal state; duplicates of the same provider event cannot advance it twice |
| Model times out or retrieved content gives conflicting directions | Browse still works; sensitive actions require normal controls | Server-validated prices, no unexpected writes, fallback telemetry |

**Rollout and rollback**

Begin with the ordinary catalog path and measure its baseline. Enable read-only assistance for a small cohort, then authenticated reads and finally confirmed writes under a separate flag. Monitor browse latency, assistant completion time, invalid recommendations and age of the oldest pending payment. Trace the request across gateway, orchestrator, tool and order service; link asynchronous processing through recorded context and keep customer identifiers out of metric labels. [OpenTelemetry traces](https://opentelemetry.io/docs/concepts/signals/traces/)

**Interview follow-up**

*What happens to in-flight orders if you disable the assistant?* Stop new assistant-initiated purchases, keep status accessible and let payment reconciliation and reservation cleanup continue. Compare outstanding orders with the provider ledger before declaring recovery. Rolling back a prompt or UI cannot reverse a purchase that already committed.

## Q8. How would you summarize the design in 60 seconds?

**60-second answer**

I’d start with the customer’s two requests: “help me choose” and “buy this one.” Web and mobile use the same Spring Boot catalog and order APIs. For choosing, the assistant extracts the budget, searches current offers and explains the trade-offs using product facts. For buying, the order service issues a quote, checks stock and requires the customer to confirm the actual total. If the payment response is lost, the order stays pending while we reconcile the original attempt. If the model is down, browsing and checkout still work. I’d demonstrate those two failures before proposing a second agent or a separate backend service.

**The concepts in practice**

Use the first fifteen seconds to draw web/mobile over the catalog and order APIs. Add the assistant beside the storefront as another API client. Spend the next fifteen seconds on one read: model proposes budget, catalog filters prices, UI shows matching SKUs. Use twenty seconds on the purchase: confirmed quote, stock reservation, durable order and replay-safe payment. Close with customer-visible behavior under failure. This sequence gives the interviewer four natural places to probe without requiring a list of technologies.

**Worked whiteboard follow-up**

*“Traffic grows tenfold on launch day. Which box scales first?”* Ask whether the surge is catalog reads, assistant sessions or purchases. If catalog requests dominate, measure cacheability, hit ratio and database query cost. If assistant concurrency dominates, measure model latency, bound tool fan-out and protect the ordinary storefront with separate concurrency limits. If checkouts are slow, inspect inventory contention and payment wait before adding application instances. The same traffic multiplier can require three different responses.

**Interview follow-up**

*“How do you know the architecture succeeded?”* Define one customer outcome and one correctness invariant per path. On discovery, evaluate whether eligible products are found within the latency budget and each factual claim has evidence. On purchase, prove a repeated confirmation cannot create a second order or payment effect. In a practice answer, identify which measurements you would collect. For a project you actually operated, replace those proposed measures with the real baseline, change and observed result.
