# Module 09 — Angular 20 for the Java full-stack interview

Illustrative interview practice. The role lists Angular 20.3; the answers below rely on features stable in Angular 20 and name the version where a feature moved. Verify details in the [Angular documentation](https://angular.dev) and the release notes for the exact 20.x you use. Code is shown in short fragments only.

### Q97 [mid] What are Angular signals and how do they change dashboard reactivity?
qid: jcq-097
tags: j2ee-cqrs, angular
objective: concept

**Start here: the concepts**
A signal is a value container that notifies readers when it changes. `computed` derives a value from other signals and `effect` runs a side effect when signals change.

**What the interviewer is checking**
That you know the core API and can contrast signals with RxJS and Zone.js-based change detection.

**How I answer it**
- Context: a payments dashboard showing balance, available credit and recent transactions that update as events arrive.
- API: `balance = signal(0)`; read with `balance()`; write with `set` or `update`; `available = computed(() => limit() - balance())` recalculates only when its inputs change; `effect` for side effects such as logging or syncing to storage; `linkedSignal` for state that resets when a source changes.
- Component inputs and outputs: signal-based `input()`, `model()` and `output()` functions replace the decorators in new code.
- Interop: `toSignal(observable$)` converts a stream into a signal and `toObservable(signal)` goes back; use RxJS for events over time (HTTP, WebSocket, debounce) and signals for current state.
- Status: `signal`, `computed`, `effect`, `linkedSignal` and the signal-based component APIs are stable in Angular 20; resource-style APIs (`resource`, `httpResource`) are still evolving and need a check before use in production.
- Why it helps: Angular knows exactly which views depend on which signals, so updates are fine-grained and it enables zoneless change detection.

**Trade-offs and what can go wrong**
Setting signals inside `computed` or loops of `effect` writing to the signals they read cause errors or cycles. Mutating objects held in a signal without replacing them does not notify readers; use immutable updates.

**Practical check**
Build a small component with a balance signal, a computed available credit and an effect that logs changes; then update the signal and watch the template re-render.

**Follow-ups to expect**
- *Signals or RxJS?* Signals for state, RxJS for asynchronous event streams; use both with `toSignal`.
- *Is Zone.js required?* Not with zoneless mode (Q98).

**60-second answer**
Signals hold reactive state; `computed` derives values and `effect` runs side effects. Angular re-renders only the views that read a changed signal, so dashboards update precisely. I use RxJS for streams and convert with `toSignal` where a template needs the current value.

**Further reading**
- [Angular signals](https://angular.dev/guide/signals)

### Q98 [mid] What are standalone components, the new control flow and zoneless change detection?
qid: jcq-098
tags: j2ee-cqrs, angular
objective: concept

**Start here: the concepts**
Standalone components declare their own imports and need no `NgModule`. Built-in control flow (`@if`, `@for`, `@switch`) replaces structural directives. Zoneless change detection removes Zone.js and relies on signals and explicit notifications.

**What the interviewer is checking**
Which features are the default and which are optional in Angular 20.

**How I answer it**
- Context: modernising an `NgModule`-based banking front end.
- Standalone: introduced in Angular 14 as a developer preview, stable in 15; from Angular 19 components, directives and pipes are standalone by default, so `standalone: true` is no longer written. Bootstrap with `bootstrapApplication` and `provideRouter`, `provideHttpClient` in `ApplicationConfig`.
- Control flow: `@if (account(); as a) { ... } @else { ... }`, `@for (t of transactions(); track t.id)` where `track` is required and improves DOM reuse. Stable since Angular 18.
- Dependency injection with `inject()` in functions and classes simplifies guards and interceptors.
- Zoneless: `provideZonelessChangeDetection()`; introduced as experimental in 18, developer preview in 20 and stable from 20.2. It needs components that use signals, `markForCheck` or `async` pipe correctly; libraries that depend on Zone.js patches need checking.
- Migration: schematics convert to standalone and to the new control flow; migrate gradually, feature by feature.
- Benefits: smaller bundles through tree-shaking, simpler mental model, fewer modules and faster rendering.

**Trade-offs and what can go wrong**
Mixing zone-based third-party widgets into a zoneless app can leave views stale. Omitting `track` or using an unstable key in `@for` causes re-rendering of all items.

**Practical check**
Run the standalone migration schematic on one feature and confirm the app builds and tests pass.

**Follow-ups to expect**
- *Are NgModules gone?* They still work; new code does not need them.
- *Is Zone.js removed by default?* No; zoneless is opt-in.

**60-second answer**
Standalone components are the default and need no module, `@if` and `@for` give built-in control flow with a required `track`, and zoneless change detection is an opt-in mode built on signals. I migrate feature by feature with the provided schematics.

**Further reading**
- [Angular standalone components](https://angular.dev/guide/components)

### Q99 [senior] How do you implement HTTP interceptors for JWT attachment, token refresh and error mapping?
qid: jcq-099
tags: j2ee-cqrs, angular, security
objective: design

**Start here: the concepts**
Interceptors sit between the app and the network, so they can add headers, handle failures and show consistent errors in one place. Current Angular uses functional interceptors registered with `provideHttpClient(withInterceptors([...]))`.

**What the interviewer is checking**
Correct refresh handling (concurrent requests, no loops) and an honest view of where tokens live.

**How I answer it**
- Context: a banking app calling several APIs behind a gateway, with short-lived access tokens.
- Auth interceptor: attach `Authorization: Bearer <token>` only to requests for your own API origins, never to third-party URLs.
- Refresh: on `401`, call the refresh endpoint once; queue other failing requests behind that single refresh (for example with a shared observable and `switchMap`), then retry them with the new token; if refresh fails, log out and redirect to sign-in while keeping the intended route.
- Avoid loops: do not intercept the refresh call itself, and retry each request at most once.
- Error interceptor: map the API's problem-details bodies (Module 03, Q30) to user-friendly messages, show a toast for `503` with `Retry-After`, route `403` to a forbidden page and attach the correlation id for support.
- Token storage: the safest pattern is a backend-for-frontend that keeps tokens server-side and issues an `HttpOnly`, `Secure`, `SameSite` cookie; if the SPA holds tokens, keep them in memory and avoid `localStorage` because injected script can read it.
- Pair with a Content Security Policy and Angular's built-in output escaping to reduce cross-site scripting risk.

**Trade-offs and what can go wrong**
Several parallel refresh calls invalidate each other when refresh tokens rotate. Cookie-based sessions need CSRF protection.

**Practical check**
Fire five parallel requests with an expired token and confirm only one refresh call is made.

**Follow-ups to expect**
- *Class-based interceptors?* Still supported with `withInterceptorsFromDi()`; functional ones are preferred.
- *Where do you handle retries?* Selectively with `retry` and backoff, for idempotent `GET` requests only.

**60-second answer**
A functional auth interceptor attaches the token to my API origins and, on `401`, refreshes once while other requests wait and then replay. An error interceptor maps problem-details to messages. I prefer a BFF with `HttpOnly` cookies over storing tokens in `localStorage`.

**Further reading**
- [Angular HttpClient interceptors](https://angular.dev/guide/http/interceptors)

### Q100 [mid] Why does OnPush matter for large banking screens, and how do you keep rendering fast?
qid: jcq-100
tags: j2ee-cqrs, angular, performance
objective: concept

**Start here: the concepts**
With default change detection Angular checks every component after each event. `OnPush` checks a component only when its inputs change by reference, an event fires in it, an `async` pipe emits or a signal it reads changes.

**What the interviewer is checking**
Concrete tuning habits beyond naming OnPush.

**How I answer it**
- Context: a transaction table with thousands of rows and a live feed.
- Use `ChangeDetectionStrategy.OnPush` on presentational components, pass immutable data and prefer signals or the `async` pipe.
- `@for` with a stable `track` expression so unchanged rows are not recreated.
- Virtual scrolling (`@angular/cdk` scrolling) and pagination so only visible rows exist in the DOM.
- Avoid heavy work in templates: no method calls that compute lists on each check; use `computed` signals or pure pipes.
- Lazy load features and defer heavy components with `@defer (on viewport)`.
- Throttle real-time updates (batch updates every 250 to 500 ms) so the screen does not redraw hundreds of times per second.
- Measure first with Angular DevTools profiler and Lighthouse; look at bundle size (`ng build --stats-json`) and set performance budgets in the build.

**Trade-offs and what can go wrong**
Mutating an input object in an OnPush component does not update the view; replace the object. Over-tuning without measurements wastes time.

**Practical check**
Profile a 5,000-row table with default detection and with OnPush plus virtual scrolling.

**Follow-ups to expect**
- *Does signal usage replace OnPush?* Signals make updates precise; OnPush is still the recommended default for components.
- *Server-side rendering?* Improves first paint and SEO; consider it for public pages, rarely for logged-in banking screens.

**60-second answer**
OnPush limits checks to changed inputs, events, `async` pipes and signals. I combine it with immutable data, stable `track` keys, virtual scrolling, `@defer`, throttled live updates and measure with the profiler before and after.

**Further reading**
- [Angular performance guide](https://angular.dev/best-practices/runtime-performance)

### Q101 [mid] How do lazy loading and code splitting work in Angular, and what is preloading?
qid: jcq-101
tags: j2ee-cqrs, angular, performance
objective: concept

**Start here: the concepts**
Lazy loading downloads a feature's code only when the user navigates to it, which shrinks the initial bundle.

**What the interviewer is checking**
Router configuration and the balance between initial speed and navigation delay.

**How I answer it**
- Context: a mobile web banking app where the first screen must load quickly on a slow network.
- Routes: `loadComponent: () => import('./payments/payment.component').then(m => m.PaymentComponent)` for a single standalone component, or `loadChildren: () => import('./payments/payments.routes')` for a feature route set.
- The build tool (esbuild with the application builder) splits each dynamic import into its own chunk.
- Preloading: `withPreloading(PreloadAllModules)` loads lazy chunks in the background after startup; a custom strategy can preload only likely routes (for example payments after login).
- `@defer` blocks lazy load parts of a page: charts below the fold, loaded on viewport or idle.
- Budgets in `angular.json` fail the build when initial bundles exceed a limit.
- Guards should be light and not fetch large data; use resolvers or load data in the component with loading states.

**Trade-offs and what can go wrong**
Too many tiny chunks add request overhead. A preloading strategy that downloads everything wastes mobile data.

**Practical check**
Compare the initial bundle size before and after moving two features to lazy routes.

**Follow-ups to expect**
- *How do you analyse bundles?* `ng build --stats-json` with a bundle analyser.
- *What about shared code?* Shared chunks are created automatically; avoid importing a heavy library eagerly in a shared file.

**60-second answer**
I lazy load feature routes with `loadComponent` or `loadChildren`, defer heavy components with `@defer`, preload only likely next routes and enforce bundle budgets in CI.

**Further reading**
- [Angular lazy loading](https://angular.dev/guide/routing/define-routes#lazily-loaded-components)

### Q102 [mid] How do you build a safe payment-transfer form with reactive forms?
qid: jcq-102
tags: j2ee-cqrs, angular, forms
objective: coding

**Start here: the concepts**
Reactive forms model the form as typed objects in code. Validation, state and submission are explicit, testable and independent of the template.

**What the interviewer is checking**
Validation design, double-submit protection and alignment with the backend contract.

**How I answer it**
- Context: a transfer form with source account, beneficiary, amount, currency and reference.
- Typed forms: `FormBuilder` with `nonNullable` controls so values are not `null` by accident.
- Validators: built-in (`required`, `min`) and custom (IBAN format check, amount not above the available balance, cross-field validators for same-account transfers); async validators for beneficiary lookup with debounce.
- UX: show errors after the field is touched, keep error messages in one place, use accessible labels and `aria-describedby`.
- Submission: disable the button while the request is in flight, generate an idempotency key once per form instance and send it with the request (Module 03, Q29), and handle `409` and `422` responses by showing the server's messages.
- Never trust client validation: the backend validates everything again. Align both through the OpenAPI schema (generated types) so rules do not drift.
- Money: handle amounts as decimal strings or minor units; do not use floating-point arithmetic in the UI for balances.

**Trade-offs and what can go wrong**
A new idempotency key on every click defeats its purpose. Client-side limits that differ from the server's confuse users and create false rejections.

**Practical check**
Click submit twice quickly and confirm one request with one idempotency key reaches the server.

**Follow-ups to expect**
- *Template-driven versus reactive?* Reactive for complex validation and testing.
- *Signal forms?* A newer signal-based form API is emerging in later Angular releases; check its status before adopting.

**60-second answer**
I use typed reactive forms with built-in, custom and debounced async validators, disable submit while pending, send one idempotency key per attempt and map server problem-details to field errors, with the backend as the final authority.

**Further reading**
- [Angular reactive forms](https://angular.dev/guide/forms/reactive-forms)

### Q103 [senior] How do you deliver real-time updates to an Angular dashboard: SSE, WebSocket or polling?
qid: jcq-103
tags: j2ee-cqrs, angular, real-time
objective: comparison

**Start here: the concepts**
Polling asks repeatedly, Server-Sent Events (SSE) is a one-way server push over HTTP, and WebSocket is a two-way persistent connection.

**What the interviewer is checking**
Choice by need and the handling of reconnection and load.

**How I answer it**
- Context: payment status and balance updates should appear without a page refresh.
- SSE: one-way server to client, built into browsers (`EventSource`), automatic reconnection and `Last-Event-ID` for resuming, works through most proxies. Good for status and notification feeds. Spring MVC supports `SseEmitter`, WebFlux supports `Flux<ServerSentEvent>`.
- WebSocket (or STOMP over it): two-way, low latency, suited to chat-like or trading feeds; needs sticky routing or a broker relay and its own authentication handling.
- Polling or long polling: simple and firewall-friendly; acceptable for low-frequency updates; wasteful at scale.
- Front end: wrap the source in an RxJS observable with reconnection (`retry` with backoff), convert to a signal with `toSignal`, and apply updates to a store; throttle rendering.
- Backend design: publish from the read model or a Kafka topic to connected users; authenticate the stream (short-lived ticket, because `EventSource` cannot set headers); limit connections per user.
- Missed events: on reconnect, fetch the current state first, then resume the stream.

**Trade-offs and what can go wrong**
Long-lived connections need load balancer idle timeouts to be raised and heartbeat events to keep them open. Fan-out from one instance to many users does not scale without a shared broker between instances.

**Practical check**
Disconnect the network for 30 seconds and confirm the UI recovers and shows the correct state.

**Follow-ups to expect**
- *Which for one-way payment status?* SSE.
- *How do you scale WebSocket servers?* A message broker (Redis, RabbitMQ or Kafka) distributing to instances.

**60-second answer**
I use SSE for one-way status and notification feeds, WebSocket for two-way low-latency traffic and polling only for infrequent updates. The client reconnects with backoff, resyncs state on reconnect and throttles rendering; the server authenticates the stream and fans out through a shared broker.

**Further reading**
- [Server-sent events in Spring MVC](https://docs.spring.io/spring-framework/reference/web/webmvc/mvc-ann-async.html#mvc-ann-async-sse)

### Q104 [senior] How do you implement role-based access control in Angular without pretending it is security?
qid: jcq-104
tags: j2ee-cqrs, angular, security
objective: design

**Start here: the concepts**
Front-end role checks only shape the user interface. Real authorisation happens on the server for every request, because anything in the browser can be altered.

**What the interviewer is checking**
Correct layering and awareness of common front-end security issues.

**How I answer it**
- Context: maker and checker roles in a banking application: makers create payments, checkers approve them.
- Authentication: OpenID Connect authorization code flow with PKCE against the identity provider; read roles and permissions from the validated token or a `/me` endpoint.
- Route protection: functional guards (`CanActivateFn`) check permissions and redirect to sign-in or a forbidden page; apply `canMatch` so unauthorised lazy chunks are not even loaded.
- UI: an `authz` service exposing signals (`canApprove()`), a structural check in templates (`@if (authz.canApprove())`) to hide buttons, and disabled states with explanations where it helps.
- Server: the API enforces roles and ownership on each call (Module 02, Q15), and the maker-checker rule (a user cannot approve their own payment) lives in the backend (Module 11, Q115).
- Security hygiene: strict Content Security Policy, avoid `bypassSecurityTrust*` unless reviewed, sanitise any HTML, keep dependencies updated (`npm audit`), subresource integrity for external scripts, and no secrets in the bundle.
- Session: idle timeout with a warning, logout across tabs, and clear sensitive state on sign-out.

**Trade-offs and what can go wrong**
Hiding a button is not authorisation. Putting permissions in local storage lets a user edit them and see hidden screens, which must still be blocked by the API.

**Practical check**
Edit the role claim in the browser and confirm the API still returns `403` for an approve call.

**Follow-ups to expect**
- *Where does the token live?* In memory or an `HttpOnly` cookie via a BFF (Q99).
- *`canActivate` or `canMatch`?* `canMatch` prevents loading the route's code for unauthorised users.

**60-second answer**
Guards and hidden buttons improve the experience; the API enforces authorisation on every call. I use OIDC with PKCE, functional guards with `canMatch`, signal-based permission checks in templates, a strict CSP and server-side maker-checker rules.

**Further reading**
- [Angular route guards](https://angular.dev/guide/routing/route-guards)
