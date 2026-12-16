# Module 10 — CI/CD pipelines and deployment

Illustrative interview practice. Tool names (Jenkins, GitHub Actions, Argo CD, Helm) are examples of common choices; answer with the tools you have actually used and say which parts are your own experience. Version details should be checked against each tool's documentation.

### Q105 [senior] Describe a complete CI/CD pipeline for a Spring Boot microservice.
qid: jcq-105
tags: j2ee-cqrs, ci-cd
objective: design

**Start here: the concepts**
Continuous integration builds and tests every change quickly. Continuous delivery keeps every passing build releasable and continuous deployment releases it automatically. A good pipeline gives fast feedback and an auditable path to production.

**What the interviewer is checking**
Stage order, quality gates and the link to deployment safety, not a tool list.

**How I answer it**
- Context: a payments service with a pull-request flow and several environments.
- Pull request stage (minutes): compile, unit tests, static analysis (SonarQube quality gate), dependency and licence scan, secret scan, formatting and architecture rules.
- Build stage: build the artefact once, tag the container image with the commit hash, generate an SBOM, scan the image for vulnerabilities and sign it; later stages promote the same image, never rebuild.
- Test stages: integration tests with Testcontainers, contract tests against provider stubs, then deploy to a test environment for smoke and a small set of end-to-end tests, and performance checks on a schedule or for critical services.
- Deploy: promote through environments by configuration; production uses a progressive strategy (Q108) with automatic rollback on failed health or error-rate checks.
- Approvals where policy requires them (change records for regulated environments), recorded in the pipeline.
- After release: verify with dashboards and synthetic checks, watch the error budget and keep the previous version ready for rollback.
- Keep the pipeline as code in the repository, with caching and parallel jobs so the pull-request path stays under about ten minutes.

**Trade-offs and what can go wrong**
Flaky tests teach people to ignore failures. Rebuilding per environment makes what was tested differ from what is deployed.

**Practical check**
Draw your pipeline and mark which stage would catch a failing unit test, a vulnerable library and a bad database migration.

**Follow-ups to expect**
- *Trunk-based or feature branches?* Short-lived branches with frequent merges and feature flags.
- *How do you measure delivery?* Deployment frequency, lead time, change failure rate and recovery time.

**60-second answer**
Pull-request checks (tests, Sonar gate, scans), one immutable image build with SBOM and signature, integration and contract tests, promotion of the same artefact through environments, progressive production rollout with automatic rollback and post-deploy verification, all defined as code.

**Further reading**
- [Continuous delivery (Fowler)](https://martinfowler.com/bliki/ContinuousDelivery.html)

### Q106 [senior] How do you build an efficient and safe Docker image for a Java service, and how does the JVM behave in containers?
qid: jcq-106
tags: j2ee-cqrs, ci-cd, docker
objective: design

**Start here: the concepts**
A multi-stage build compiles in a build image and copies only the runtime pieces into a small final image. The JVM must also be told how to use the memory and CPU the container actually has.

**What the interviewer is checking**
Image hygiene and container-aware JVM settings.

**How I answer it**
- Context: an 800 MB image that takes minutes to pull and runs as root.
- Multi-stage: stage one uses a JDK and Maven or Gradle to build; stage two starts from a minimal JRE image (a distroless or slim JRE) and copies the layered JAR.
- Layers: use Spring Boot's layered JARs (`java -Djarmode=tools extract --layers` in Boot 3.3+, `layertools` earlier) so dependencies sit in a cached layer and only application code changes between builds. Buildpacks (`spring-boot:build-image`) are an alternative.
- Security: run as a non-root user, read-only root filesystem where possible, no secrets in layers, pin base image digests, scan images and rebuild on base-image updates.
- JVM in containers: modern JVMs respect cgroup limits. Set `-XX:MaxRAMPercentage` (for example 70 to 75) rather than a fixed `-Xmx`, remember metaspace, thread stacks and direct buffers sit outside the heap, and leave headroom to avoid OOM kills. Set CPU requests and limits knowingly because the JVM sizes thread pools from visible CPUs.
- Startup: class data sharing, AOT, or native images where fast scale-out matters (Module 02, Q23).
- `HEALTHCHECK` is usually replaced by Kubernetes probes.

**Trade-offs and what can go wrong**
A heap equal to the container limit gets the process OOM-killed. CPU limits that are too low throttle garbage collection and add latency.

**Practical check**
Build the image both ways and compare size and pull time; run with a 512 MB limit and watch RSS under load.

**Follow-ups to expect**
- *Alpine or Debian slim?* Alpine uses musl, which occasionally surprises native libraries; test.
- *Why not `latest`?* Tags must be immutable and traceable to a commit.

**60-second answer**
Multi-stage build, layered JAR on a minimal JRE image, non-root user, scanned and pinned base images, and `MaxRAMPercentage` with headroom for non-heap memory so the container is not OOM-killed.

**Further reading**
- [Spring Boot container images](https://docs.spring.io/spring-boot/reference/packaging/container-images/index.html)

### Q107 [senior] How do you deploy a microservice on Kubernetes: Deployment, probes, resources, autoscaling and Helm?
qid: jcq-107
tags: j2ee-cqrs, ci-cd, kubernetes
objective: design

**Start here: the concepts**
A Deployment manages replicas and rolling updates. Probes tell Kubernetes when a pod is alive and ready. Resource requests and limits drive scheduling and autoscaling. Helm packages manifests as a parameterised chart.

**What the interviewer is checking**
Production-minded settings, not a minimal YAML.

**How I answer it**
- Context: a payment service that must deploy with no failed requests.
- Deployment: at least three replicas across zones (topology spread constraints), `RollingUpdate` with `maxUnavailable: 0` and `maxSurge: 1`, a `PodDisruptionBudget` so maintenance does not remove too many pods.
- Probes: startup, readiness and liveness from the Actuator groups (Module 02, Q16); graceful shutdown with `preStop` and grace period (Module 02, Q23).
- Resources: set CPU and memory requests from measurements and a memory limit; be careful with CPU limits for latency-sensitive services.
- Scaling: Horizontal Pod Autoscaler on CPU and custom metrics (request rate, Kafka lag through KEDA); Vertical Pod Autoscaler recommendations for sizing.
- Configuration: ConfigMaps and Secrets or an external secrets operator; environment-specific `values-<env>.yaml` in Helm.
- Security: network policies, non-root security context, service accounts with least privilege, image pull policies with signed images.
- Helm: one chart per service or a shared library chart, values per environment, `helm template` and linting in CI, rollbacks with `helm rollback` or by reverting the Git change in a GitOps flow.

**Trade-offs and what can go wrong**
Without a PodDisruptionBudget a node drain can remove all replicas at once. Too-aggressive liveness probes restart pods that are merely slow.

**Practical check**
Run a rolling update under steady traffic and count failed requests; the target is zero.

**Follow-ups to expect**
- *Helm or Kustomize?* Helm for packaging and templating; Kustomize for overlays on plain YAML; both are common.
- *StatefulSet?* For stateful workloads that need stable identity, rarely for stateless Spring services.

**60-second answer**
A multi-replica Deployment spread across zones, zero-unavailable rolling updates, startup, readiness and liveness probes, measured requests and limits, an autoscaler on meaningful metrics, a PodDisruptionBudget and Helm values per environment.

**Further reading**
- [Kubernetes Deployments](https://kubernetes.io/docs/concepts/workloads/controllers/deployment/)

### Q108 [senior] Blue-green, rolling and canary deployments: when do you use each?
qid: jcq-108
tags: j2ee-cqrs, ci-cd, deployment-strategies
objective: comparison

**Start here: the concepts**
Rolling replaces instances gradually. Blue-green runs two full environments and switches traffic at once. Canary sends a small share of traffic to the new version and increases it as health checks pass.

**What the interviewer is checking**
Trade-offs, rollback speed and the hidden dependency on database compatibility.

**How I answer it**
- Context: releasing a change to a payment service that cannot afford a bad deployment.
- Rolling: default in Kubernetes, cheap, no extra capacity, but old and new versions run together and rollback means another rollout.
- Blue-green: the new version (green) is deployed and tested beside the live one (blue); switching the router or service selector moves all traffic, and rollback is switching back. Costs double capacity during the release and needs a plan for in-flight requests and sessions.
- Canary: route 1%, 5%, 25% to the new version using a mesh or ingress weights (Argo Rollouts, Flagger, Istio `VirtualService`); automated analysis on error rate and latency promotes or aborts. Best for high-risk changes and large user bases.
- Feature flags separate deployment from release: ship dark, enable for a cohort, disable instantly.
- Database changes must be compatible with both versions (Q109), otherwise rollback is impossible.
- Define the abort criteria before the release, for example an error rate above the baseline for five minutes, and automate the rollback.

**Trade-offs and what can go wrong**
Canary needs good metrics and enough traffic to be statistically meaningful. Blue-green fails when the green stack depends on a schema the blue stack cannot read.

**Practical check**
Write the promotion and abort rules for a 5% canary of a payment-creation change.

**Follow-ups to expect**
- *Recreate strategy?* Stops old pods first; acceptable for non-critical or stateful singletons.
- *Shadow traffic?* Copy live requests to the new version without returning its responses, to compare behaviour.

**60-second answer**
Rolling is the default, blue-green gives instant switch and rollback at double capacity and canary gradually exposes the change with automated analysis. I add feature flags and keep database changes backward compatible so rollback always works.

**Further reading**
- [Argo Rollouts](https://argo-rollouts.readthedocs.io/en/stable/)

### Q109 [architect] How do you run database migrations in CI/CD without breaking running versions?
qid: jcq-109
tags: j2ee-cqrs, ci-cd, database
objective: design

**Start here: the concepts**
Schema changes must work with both the old and the new application version, because during a rolling or canary release both run against the same database. The technique is expand and contract.

**What the interviewer is checking**
Compatibility discipline and the choice and use of a migration tool.

**How I answer it**
- Context: renaming a column or splitting a table in a live payments database.
- Tools: Flyway (versioned SQL files, simple) or Liquibase (changelogs in XML, YAML or SQL, rollback support, conditionals); both record applied changes in a history table and checksum them so edits to applied migrations are detected.
- Expand: add the new column or table, nullable or with a default; deploy code that writes to both and reads the new one with fallback.
- Migrate: backfill existing data in small batches, outside peak hours, throttled.
- Contract: after all instances run the new code and the data is verified, remove the old column in a later release.
- Practices: migrations are immutable once applied; test them in CI against a database container with production-like data volume; avoid long locks (create indexes concurrently on PostgreSQL, online DDL in MySQL); run migrations as a separate job before the rollout or as a controlled init step, not by every replica racing.
- Rollback: prefer forward fixes; keep destructive steps last and reversible by backups and point-in-time recovery.

**Trade-offs and what can go wrong**
A migration that locks a large table can cause an outage. Running Flyway in every pod at startup without locks can collide; the tools use locks, but long migrations still block the rollout.

**Practical check**
Plan the three releases needed to rename one column with zero downtime.

**Follow-ups to expect**
- *Flyway or Liquibase?* Flyway for SQL-first simplicity, Liquibase for richer change types and rollbacks.
- *Large backfills?* Batch jobs with checkpoints and verification queries.

**60-second answer**
I use Flyway or Liquibase with immutable migrations, tested in CI on a real engine, and apply expand and contract: add, dual-write, backfill and verify, then remove later. Migrations avoid long locks and run as one controlled step, so old and new versions work during rollout.

**Further reading**
- [Flyway documentation](https://documentation.red-gate.com/flyway)

### Q110 [senior] What is GitOps, and how would you set it up with Argo CD?
qid: jcq-110
tags: j2ee-cqrs, ci-cd, gitops
objective: design

**Start here: the concepts**
GitOps keeps the desired state of the environment in Git. A controller in the cluster continuously compares the cluster with Git and reconciles differences.

**What the interviewer is checking**
Separation of build and deploy, drift handling and how secrets and approvals fit.

**How I answer it**
- Context: a bank wants every production change reviewed, auditable and reversible.
- Repositories: application source (built by CI) and a deployment repository holding Helm values or Kustomize overlays per environment.
- Flow: CI builds and pushes the image, then opens a pull request (or commits) to the deployment repository updating the image tag; reviewers approve; Argo CD detects the change and syncs the cluster; the Git history is the audit log and `git revert` is the rollback.
- Argo CD concepts: `Application` and `ApplicationSet` resources, automated sync with `selfHeal` to undo manual drift and `prune` to remove deleted resources, sync waves and hooks for ordering, health checks, and RBAC with SSO.
- Secrets: never plain in Git; use Sealed Secrets, SOPS or the External Secrets Operator pulling from a vault.
- Environments: separate clusters or namespaces, promotion by pull request from staging to production.
- Progressive delivery integrates through Argo Rollouts (Q108).

**Trade-offs and what can go wrong**
Two repositories add process; automate the image-tag update. Self-heal can fight emergency manual fixes, so define a break-glass procedure that ends with the change recorded in Git.

**Practical check**
Change a replica count by hand with `kubectl` and watch Argo CD revert it, then change it in Git and watch it apply.

**Follow-ups to expect**
- *Push-based versus pull-based deployment?* Pull-based keeps cluster credentials inside the cluster.
- *Argo CD or Flux?* Both implement GitOps; the model is the same.

**60-second answer**
Git holds the desired state; CI builds the image and proposes a tag change; Argo CD syncs and self-heals the cluster. Reviews give approval and audit, `git revert` gives rollback, and secrets come from a vault through an operator.

**Further reading**
- [Argo CD](https://argo-cd.readthedocs.io/en/stable/)

### Q111 [senior] How do you manage secrets and certificates across the pipeline and runtime?
qid: jcq-111
tags: j2ee-cqrs, ci-cd, security
objective: design

**Start here: the concepts**
Secrets are credentials, keys and certificates. They must be stored encrypted, delivered only to who needs them, rotated and never committed or logged.

**What the interviewer is checking**
A lifecycle view: creation, distribution, use, rotation and detection of leaks.

**How I answer it**
- Context: database passwords, API keys, signing keys and partner certificates for a payments platform.
- Storage: a secret manager or vault (HashiCorp Vault, AWS Secrets Manager, Azure Key Vault) as the source of truth with access policies and audit logs.
- Delivery to pods: External Secrets Operator or the CSI Secrets Store driver mounting secrets as files or environment variables; Kubernetes Secrets are base64 encoded, so enable encryption at rest and tight RBAC.
- In the pipeline: short-lived credentials through OIDC federation (the CI job gets a temporary cloud role) instead of long-lived keys stored as CI variables; mask values in logs.
- Dynamic secrets: Vault database engine issues short-lived database credentials per instance, which limits damage from a leak.
- Rotation: automate it, with applications reloading credentials (connection pool refresh) without restarts where possible.
- Detection: secret scanning in pull requests and on the repository history, and a response plan: revoke, rotate, investigate.
- Certificates: automated issuance and renewal (cert-manager) and monitoring of expiry dates; mTLS identities for services.

**Trade-offs and what can go wrong**
A vault outage becomes a startup dependency; cache with care and design fail-safe behaviour. Over-broad access defeats the purpose.

**Practical check**
Search your repository history with a secret scanner and list what a leaked database password could reach.

**Follow-ups to expect**
- *Environment variables or files?* Files avoid leaking through process listings and crash dumps; both are common.
- *Where do Spring Cloud Config secrets belong?* Not in the Git-backed config; resolve from the vault.

**60-second answer**
Secrets live in a vault with audited access, are delivered to pods through an operator or CSI driver, the pipeline uses short-lived federated credentials, dynamic or rotated credentials limit exposure, and scanning plus a revoke-and-rotate runbook handles leaks.

**Further reading**
- [External Secrets Operator](https://external-secrets.io/latest/)

### Q112 [mid] Jenkins or GitHub Actions: how do you choose, and what makes a pipeline maintainable?
qid: jcq-112
tags: j2ee-cqrs, ci-cd, jenkins
objective: comparison

**Start here: the concepts**
Jenkins is a self-hosted automation server with a large plugin ecosystem. GitHub Actions is hosted by the code platform, with workflows defined in YAML and a marketplace of reusable actions.

**What the interviewer is checking**
Decision criteria and practices that apply to either.

**How I answer it**
- Context: a bank with existing Jenkins pipelines evaluating GitHub Actions for new services.
- Jenkins: full control over agents and network placement (useful for regulated or air-gapped environments), shared libraries for reuse, declarative or scripted `Jenkinsfile`, but you operate and patch the controller and plugins.
- GitHub Actions: close to the repository and pull requests, easy to start, reusable workflows and composite actions, OIDC federation to clouds, hosted or self-hosted runners; pricing and data-residency rules may constrain it.
- Choose by: where the code lives, compliance and network needs, existing skills and the cost of operating the controller.
- Maintainability, whichever tool: pipeline as code reviewed like application code, shared templates instead of copy-paste, pinned versions of actions and plugins, caches for dependencies, parallel stages, clear failure messages, and small reusable steps.
- Security: least-privilege tokens, protected branches and environments with required reviewers, no untrusted pull-request code with access to secrets, pinned third-party actions by commit SHA.
- Observability: pipeline duration, failure rates and flaky tests tracked and improved.

**Trade-offs and what can go wrong**
Unpinned third-party actions and plugins are a supply-chain risk. A single giant pipeline for everything becomes slow and fragile.

**Practical check**
Convert one repeated build step into a shared library or reusable workflow and use it from two services.

**Follow-ups to expect**
- *GitLab CI or Azure DevOps?* Similar concepts; mention the ones you have used.
- *Self-hosted runners?* For private networks and special hardware; keep them ephemeral and patched.

**60-second answer**
Jenkins suits self-hosted, highly controlled environments with existing investment; GitHub Actions suits teams that want it close to the repository with less to operate. In either I keep pipelines as code, share templates, pin dependencies, protect secrets and measure pipeline health.

**Further reading**
- [GitHub Actions documentation](https://docs.github.com/en/actions)
