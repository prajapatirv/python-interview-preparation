# Module 17 — AWS, Docker and CI/CD (P1)

Hypothetical interview exercises. No resources are provisioned by this module. State only the AWS, Docker and CI/CD work you have actually done; the candidate reports 8+ years collectively with a self-rating of 6/10, so be ready to be specific about what you used hands-on. Documentation: [Docker docs](https://docs.docker.com/) · [AWS documentation](https://docs.aws.amazon.com/) · [Jenkins](https://www.jenkins.io/doc/) · [GitHub Actions](https://docs.github.com/actions).

### Q231 [senior] Docker for a Java service: write a production-minded multi-stage Dockerfile and explain each choice.
qid: vector-java-231
tags: vector, docker
objective: coding

**Start here: the concepts**
An image is a layered, immutable filesystem. A multi-stage build compiles in one stage and copies only the runtime artefact into a small final image.

**What the interviewer is checking**
Understanding of layers, caching, security and JVM behaviour in containers.

**How I answer it**
- Stage 1 (`eclipse-temurin:21-jdk` or the project's JDK): copy build files first (`gradlew`, `build.gradle`, `settings.gradle`), resolve dependencies, then copy sources and build, so dependency layers are cached until build files change.
- Stage 2 (`eclipse-temurin:21-jre` or a distroless Java image): create a non-root user, copy the layered JAR contents (Boot `layertools` or `-Djarmode=tools extract`), set `ENTRYPOINT ["java","-jar","app.jar"]` in exec form so signals reach the JVM.
- `.dockerignore` excludes `.git`, build output and secrets.
- No secrets in image layers or build args; inject at runtime through environment or mounted secrets.
- `HEALTHCHECK` (or the orchestrator's probe) against `/actuator/health/readiness`.
- Pin base image versions (and digests for reproducibility); rebuild regularly for patches; scan the image (Trivy, ECR scanning).
- JVM options through `JAVA_TOOL_OPTIONS` or `JAVA_OPTS`: `-XX:MaxRAMPercentage`, `-XX:+ExitOnOutOfMemoryError` (Q122).
- Expose only needed ports; read-only root filesystem where possible, with a writable tmp volume.

**Trade-offs and what can go wrong**
Slim images lack debugging tools; use ephemeral debug containers. `latest` tags make builds irreproducible. Running as root widens the blast radius.

**Practical check**
Build the image twice after changing only source code and confirm that the dependency layer is cached; run `docker history` to see layer sizes.

**Follow-ups to expect**
- *Container versus VM?* Containers share the host kernel and start fast; VMs include a full OS and give stronger isolation.
- *`CMD` versus `ENTRYPOINT`?* ENTRYPOINT is the fixed executable, CMD provides default arguments.

**60-second answer**
Multi-stage build with cached dependency layers, a small JRE runtime image, non-root user, exec-form entrypoint, no secrets in layers, pinned and scanned base images, health checks and container-aware JVM flags.

**Further reading**
- [Dockerfile best practices](https://docs.docker.com/build/building/best-practices/)

### Q232 [senior] Docker networking, volumes, Compose and resource limits: set up the app with MySQL for local development.
qid: vector-java-232
tags: vector, docker
objective: design

**Start here: the concepts**
Compose defines multi-container applications in one file, with a default network where services reach each other by service name.

**What the interviewer is checking**
Practical local-environment skills and awareness of persistence and limits.

**How I answer it**
- `docker-compose.yml`: services `app` and `mysql`, with the app's datasource URL `jdbc:mysql://mysql:3306/learning` (service name as host, not `localhost`).
- Volumes: named volume for `/var/lib/mysql` so data survives container removal; bind mounts for development configuration.
- Environment: use an `.env` file excluded from Git, or Docker secrets; do not commit passwords.
- `depends_on` with `condition: service_healthy` and a MySQL healthcheck so the app waits for readiness; the app should also retry connections.
- Resource limits: `mem_limit`/`deploy.resources.limits` and CPU limits; align the JVM's `MaxRAMPercentage` with them.
- Networks: custom bridge networks isolate groups; publish ports only for what the host needs.
- Flyway runs on application startup against the containerised database.
- Troubleshooting: `docker compose logs -f app`, `docker exec -it`, `docker inspect` for health, `docker stats` for resource use.

**Trade-offs and what can go wrong**
Using `localhost` inside a container refers to the container itself. Deleting volumes (`down -v`) destroys data. Different MySQL versions locally and in production cause surprises; pin to the production version.

**Practical check**
Bring up the stack, stop and restart MySQL and verify the data persists; then run `down -v` and confirm it is wiped.

**Follow-ups to expect**
- *Why does my app fail at startup in Compose?* MySQL is not ready yet; add a healthcheck and retries.
- *Bridge versus host network?* Bridge isolates; host shares the host network stack.

**60-second answer**
A Compose file with the app and a pinned MySQL, service-name URLs, named volumes, healthcheck-based startup ordering, env-file secrets kept out of Git and resource limits aligned with JVM settings.

**Further reading**
- [Docker Compose](https://docs.docker.com/compose/)

### Q233 [senior] Troubleshoot a Java container that keeps restarting: a decision tree.
qid: vector-java-233
tags: vector, docker, debugging
objective: debugging

**Start here: the concepts**
A restart loop has a small set of causes: the process exits (error or exit code), the orchestrator kills it (probe failure or memory limit) or the entry command is wrong.

**What the interviewer is checking**
A structured investigation with exit codes.

**How I answer it**
- `docker ps -a` / `kubectl describe pod`: exit code and last state. Exit 137 = SIGKILL, often OOMKilled (memory limit); 143 = SIGTERM; 1 = application error; 126/127 = command not executable or not found.
- Logs: `docker logs --tail 200`, including the previous instance (`kubectl logs --previous`); look for startup analyzer messages (port, bean, datasource).
- Memory: container limit versus heap plus native memory; check `OOMKilled: true`; reduce `MaxRAMPercentage` or raise the limit; look for leaks.
- Probes: a liveness probe that fires before startup completes kills the app repeatedly; use a startup probe or longer initial delay (Q154).
- Dependencies: database or secrets unreachable at startup (security group, DNS, credentials); use readiness gating rather than crashing, or retry.
- Config: missing environment variables or wrong profile; compare effective config.
- Filesystem: read-only root with the app writing to a non-writable directory; permission errors for the non-root user.
- Reproduce locally with the same image and environment variables.

**Trade-offs and what can go wrong**
Increasing the memory limit hides a leak. Disabling probes hides unhealthy instances.

**Practical check**
Run a container with `-m 128m` and a heap larger than that and watch it get OOMKilled with exit 137.

**Follow-ups to expect**
- *Exit 137 versus Java OOM error?* 137 is the kernel or runtime killing the process; a Java OOM prints an exception first.
- *How to capture a heap dump from a dying container?* Write to a volume with `HeapDumpPath`.

**60-second answer**
Read the exit code and previous logs, separate OOMKill, probe kills, startup failures, dependency and config problems, check permissions and reproduce locally with the same image and settings.

**Further reading**
- [Docker container exit codes](https://docs.docker.com/engine/containers/run/#exit-status)

### Q234 [senior] AWS building blocks for a Java service: EC2, ECS/Fargate, Lambda, API Gateway, RDS, S3, SQS/SNS, Secrets Manager and CloudWatch. Choose and justify.
qid: vector-java-234
tags: vector, aws
objective: design

**Start here: the concepts**
Pick the smallest managed service that fits the workload and operational skills. This is a hypothetical design; no resources are created.

**What the interviewer is checking**
Sound service selection and awareness of security and operations.

**How I answer it**
- Compute: EC2 (full control, patching burden), ECS on Fargate (serverless containers, no node management), EKS (Kubernetes if the organisation needs it), Lambda (event-driven or spiky short tasks; cold starts matter for Java, mitigated with SnapStart where available).
- Entry: Application Load Balancer for containers; API Gateway for managed APIs, throttling and authorisers.
- Data: RDS or Aurora MySQL (Multi-AZ, automated backups, read replicas), S3 for files and certificate PDFs with encryption and presigned URLs, ElastiCache for caching.
- Messaging: SQS for queues with a dead-letter queue, SNS for fan-out, EventBridge for event routing, Kafka via MSK when streaming is needed.
- Secrets and config: Secrets Manager (rotation) and Parameter Store.
- Observability: CloudWatch Logs, metrics and alarms, X-Ray or OpenTelemetry.
- Security: IAM roles per service with least privilege (no long-lived keys), VPC with private subnets for compute and database, security groups as the primary firewall, KMS for encryption.
- Scaling: Auto Scaling policies on CPU, request count or queue depth.

**Trade-offs and what can go wrong**
Overly broad IAM policies are a common finding. Lambda with a heavy Spring context has slow cold starts. Cost surprises come from NAT gateways and idle resources.

**Practical check**
Draw the hypothetical deployment: client, ALB, ECS service in private subnets, RDS in isolated subnets, S3, SQS, Secrets Manager and CloudWatch, and mark the IAM role of each.

**Follow-ups to expect**
- *ECS versus Lambda for a Spring Boot app?* ECS or Fargate for steady traffic and a heavier runtime; Lambda for event-driven small units.
- *How do containers get credentials?* Task roles via the metadata endpoint, no keys in config.

**60-second answer**
ECS on Fargate behind an ALB for the API, Aurora or RDS MySQL in private subnets, S3 for files, SQS with DLQ for async work, Secrets Manager for credentials, IAM task roles with least privilege and CloudWatch for logs, metrics and alarms.

**Further reading**
- [AWS Well-Architected Framework](https://docs.aws.amazon.com/wellarchitected/latest/framework/welcome.html)

### Q235 [senior] ALB health checks and rolling deployments on ECS: why do new tasks get killed or traffic drop during deploys?
qid: vector-java-235
tags: vector, aws, debugging
objective: debugging

**Start here: the concepts**
The load balancer sends traffic only to targets that pass health checks. ECS replaces tasks according to deployment settings, so health check configuration and startup time determine whether a deploy succeeds.

**What the interviewer is checking**
Practical AWS troubleshooting for Java services with slow startup.

**How I answer it**
- Symptom: tasks start, fail the target group health check, are marked unhealthy and replaced in a loop; or users see 502/503/504 during a deploy.
- Causes: the health check path requires authentication or hits a dependency that fails; the check interval and thresholds are shorter than JVM and Spring startup time; the security group does not allow the ALB to reach the task port; the container listens on a different port than the target group.
- Fixes: a dedicated unauthenticated readiness endpoint; set `healthCheckGracePeriodSeconds` on the ECS service to cover startup; tune interval and thresholds; correct ports and security groups.
- Zero-downtime: `minimumHealthyPercent` and `maximumPercent` (for example 100 and 200) keep old tasks until new ones are healthy; enable the deployment circuit breaker with automatic rollback.
- Connection draining: deregistration delay should exceed in-flight request time; the app handles SIGTERM gracefully (Q161).
- Observability: ALB access logs, target group health reason codes, ECS service events, CloudWatch alarms on 5xx counts.

**Trade-offs and what can go wrong**
A very long grace period delays detection of truly broken tasks. Health endpoints that check the database can take the entire service out if the database blips.

**Practical check**
Set the grace period to zero for a slow-starting app and observe repeated task replacement in the service events.

**Follow-ups to expect**
- *What does a 502 from the ALB mean?* The target returned an invalid response or closed the connection.
- *What is the deployment circuit breaker?* It stops a failing rollout and rolls back automatically.

**60-second answer**
Make sure the health path is simple and reachable, set a grace period covering startup, keep 100 percent minimum healthy during rolling deploys, tune draining and graceful shutdown and enable the circuit breaker with rollback.

**Further reading**
- [ECS service deployments](https://docs.aws.amazon.com/AmazonECS/latest/developerguide/deployment-types.html)

### Q236 [senior] CI versus continuous delivery versus continuous deployment, and a pipeline for the Java service with quality gates.
qid: vector-java-236
tags: vector, cicd
objective: design

**Start here: the concepts**
Continuous integration merges and verifies changes frequently. Continuous delivery keeps the main branch always releasable with a manual release decision. Continuous deployment releases automatically after passing checks.

**What the interviewer is checking**
Pipeline structure and meaningful gates.

**How I answer it**
- Triggers: pull request and main branch; protected main requiring reviews and green checks.
- Stages: checkout, restore caches, build and unit tests (`./gradlew build`), static analysis (Checkstyle or Spotless, SonarQube quality gate), dependency and secret scanning, integration tests with Testcontainers, package, build the image, scan the image, push to a registry with an immutable tag (commit SHA), deploy to a test environment, smoke and contract tests, approval gate, deploy to production with canary or rolling strategy, post-deploy verification and automatic rollback on failing health or error-rate signals.
- Artifacts: build once, promote the same image through environments; configuration differs by environment, not code.
- Secrets: from the CI secret store or OIDC federation to AWS (no static keys).
- Speed: parallel jobs, caches, fail fast order (cheap checks first).
- Visibility: build status, test reports, coverage, deploy history and a changelog.
- Jenkins uses a `Jenkinsfile` pipeline; GitHub Actions uses workflows with reusable actions; both express the same stages.

**Trade-offs and what can go wrong**
Slow pipelines get bypassed. Rebuilding per environment breaks "tested artefact equals deployed artefact".

**Practical check**
Write a GitHub Actions or Jenkinsfile with build, test, Sonar scan and Docker build stages; run it locally with a runner or an equivalent script.

**Follow-ups to expect**
- *Why build once?* To deploy exactly what was tested.
- *How do you handle flaky tests?* Quarantine and fix quickly; do not ignore them.

**60-second answer**
PR checks run build, tests, static analysis and scans; main builds an immutable image once and promotes it through environments with smoke tests, an approval or automated gate, canary rollout and automatic rollback on health signals.

**Further reading**
- [Continuous delivery (Fowler)](https://martinfowler.com/bliki/ContinuousDelivery.html)

### Q237 [senior] A local CI pipeline you can run without cloud resources: GitHub Actions or Jenkins file for this repo and what each step proves.
qid: vector-java-237
tags: vector, cicd, coding
objective: coding

**Start here: the concepts**
A pipeline is code. Even a local runner (for example `act` for GitHub Actions or a Jenkins container) can validate it without provisioning cloud resources.

**What the interviewer is checking**
Ability to express a pipeline concretely.

**How I answer it**
- GitHub Actions sketch: trigger `pull_request`; job `build` on `ubuntu-latest`; steps: `actions/checkout`, `actions/setup-java` with Temurin 21 and Gradle cache, `./gradlew build` (compile, tests, JaCoCo), upload test and coverage reports as artifacts, `./gradlew sonar` guarded by a token secret, build the Docker image with the commit SHA tag.
- Pin action versions to a full commit SHA for supply-chain safety; grant the workflow minimal `permissions`.
- Jenkins sketch: declarative pipeline with `agent { docker { image 'eclipse-temurin:21-jdk' } }`, stages Build, Test, Quality Gate (`waitForQualityGate`), Package and Deploy with `post { always { junit ... } }`.
- Each step proves one thing: compilation, behaviour, coverage and quality thresholds, container buildability, and so on.
- Use a matrix to test on Java 17 and 21 when supporting both.
- Fail the pipeline on test failures and gate violations; publish results where reviewers see them.
- Never echo secrets; mask them and avoid using them in pull requests from forks.

**Trade-offs and what can go wrong**
Third-party actions are code you run with your secrets; review and pin them. Caches can mask dependency problems; occasionally build clean.

**Practical check**
Run the workflow locally with `act` (or run the same Gradle commands in a clean container) and confirm the stages pass.

**Follow-ups to expect**
- *What is OIDC federation for AWS?* The pipeline obtains short-lived credentials by assuming a role without stored keys.
- *Why a matrix?* To validate multiple Java versions during a migration.

**60-second answer**
A declarative pipeline checks out, sets up the JDK with caching, runs the Gradle build and tests, publishes reports, runs the quality gate and builds an image, pinned, least-privilege and secret-safe, and I run the same commands locally to validate it.

**Further reading**
- [Security hardening for GitHub Actions](https://docs.github.com/actions/security-for-github-actions/security-guides/security-hardening-for-github-actions)

### Q238 [senior] Secrets, IAM and supply-chain security in the pipeline and runtime.
qid: vector-java-238
tags: vector, cicd, aws, security
objective: design

**Start here: the concepts**
Credentials should be short-lived, scoped and never stored in code, images or logs. Dependencies and base images are part of the attack surface.

**What the interviewer is checking**
Concrete controls spanning build and runtime.

**How I answer it**
- Runtime secrets: AWS Secrets Manager or Parameter Store, read through the task role at startup or injected by ECS as environment variables; rotation enabled for database credentials; the application tolerates credential change by refreshing the pool.
- CI to AWS: OIDC role assumption with a trust policy limited to the repository and branch; no long-lived access keys.
- IAM: least privilege, per-service roles, resource-level permissions, deny by default, access analysis (IAM Access Analyzer).
- Secret scanning in pre-commit hooks and CI (gitleaks, GitHub secret scanning); if a secret leaks, rotate immediately (Q177).
- Supply chain: dependency scanning (OWASP Dependency-Check, Dependabot), generate an SBOM, verify checksums, pin versions and use a private artifact proxy; scan images; sign images (cosign) where policy requires.
- Branch protection, code review, signed commits and restricted deploy permissions.
- Audit logs: CloudTrail for AWS actions, retained and monitored.

**Trade-offs and what can go wrong**
Overly strict policies block deploys without clear errors; test policies in a sandbox. Rotation without application support causes outages.

**Practical check**
List every secret your service uses, where it is stored, who can read it, how often it rotates and how a compromise is handled.

**Follow-ups to expect**
- *Why prefer roles over keys?* Roles issue temporary credentials automatically.
- *What is an SBOM?* A software bill of materials listing components for vulnerability tracking.

**60-second answer**
Short-lived credentials through roles and OIDC, secrets in a manager with rotation, least-privilege IAM, scanning for secrets, dependencies and images, protected branches and audited deployments.

**Further reading**
- [AWS Secrets Manager](https://docs.aws.amazon.com/secretsmanager/latest/userguide/intro.html)

### Q239 [senior] Hypothetical AWS deployment diagram for the practice application, and what to monitor.
qid: vector-java-239
tags: vector, aws, diagrams
objective: design

**Start here: the concepts**
A diagram communicates trust boundaries, data flows and failure points. This one is fictional and is not provisioned.

**What the interviewer is checking**
Whether you can draw and defend an architecture.

**How I answer it**
```mermaid
flowchart LR
    U[Users / browsers] --> CF[CloudFront + WAF]
    CF --> ALB[Application Load Balancer]
    ALB --> API[ECS Fargate service: Spring Boot API]
    API --> RDS[(Aurora MySQL, Multi-AZ)]
    API --> S3[(S3 certificates)]
    API --> SQS[[SQS notifications + DLQ]]
    SQS --> W[ECS worker: notification sender]
    W --> SES[SES email]
    API --> SM[Secrets Manager]
    API --> CW[CloudWatch logs, metrics, alarms]
```
- Network: ALB in public subnets; ECS tasks and database in private subnets; VPC endpoints for S3 and Secrets Manager to avoid NAT costs where appropriate.
- Monitor: ALB 5xx and target response time, ECS CPU and memory, task restarts, RDS connections, CPU, replica lag and slow queries, SQS queue age and DLQ depth, application error rate and p95 latency.
- Alarms route to an on-call channel with runbooks.
- Backups: automated RDS snapshots with a tested restore; S3 versioning for certificates.
- Disaster recovery: define RPO and RTO, with a cross-region copy only if required.
- Cost guardrails: budgets and tagging.

**Trade-offs and what can go wrong**
More components mean more failure modes; start with the minimum that meets requirements. NAT gateway costs surprise small projects.

**Practical check**
For each arrow, name the failure mode and the signal that reveals it.

**Follow-ups to expect**
- *Where is TLS terminated?* At CloudFront and the ALB, with encryption inside the VPC where policy demands.
- *What happens if the worker crashes mid-message?* The message becomes visible again after the visibility timeout; the handler is idempotent.

**60-second answer**
CloudFront and WAF to an ALB, ECS Fargate API and worker in private subnets, Aurora MySQL, S3, SQS with a DLQ, SES and Secrets Manager, observed through CloudWatch with alarms on errors, latency, saturation and queue depth.

**Further reading**
- [Amazon ECS best practices](https://docs.aws.amazon.com/AmazonECS/latest/bestpracticesguide/intro.html)

### Q240 [senior] Auto Scaling and zero-downtime deployments: what do you scale on and what protects users during a deploy?
qid: vector-java-240
tags: vector, aws, scaling
objective: design

**Start here: the concepts**
Scale on the signal closest to the user-visible bottleneck, and ensure new capacity is ready before it receives traffic.

**What the interviewer is checking**
Metric choice and understanding of warm-up.

**How I answer it**
- Target tracking on CPU is simple but can lag; `ALBRequestCountPerTarget` or queue depth (for workers: backlog per task) often tracks demand better.
- Scale-out should be quick, scale-in slow, with cooldowns, to avoid flapping.
- Java warm-up: a JVM serves slowly until JIT compiles hot paths; use readiness gating, a warm-up routine or slow-start on the target group.
- Minimum capacity across at least two Availability Zones; maximum guards cost and the database's connection limits (instances times pool size).
- Database is the usual limit: scaling the API 10x may exhaust connections; scale read replicas, use RDS Proxy and tune pools.
- Deploys: rolling or blue-green with health-based gating, connection draining, backward-compatible schemas and a rollback plan.
- Load test to find real limits and set alarms before they are hit (Little's Law gives a first estimate).

**Trade-offs and what can go wrong**
Aggressive scale-in kills in-flight work. Scaling on CPU alone for I/O-bound services misses saturation.

**Practical check**
Run a load test ramping from 100 to 600 requests per second and record when latency rises and what resource saturates first.

**Follow-ups to expect**
- *Why scale in slowly?* To avoid oscillation and dropped requests.
- *What limits horizontal scaling?* Shared state, the database and downstream rate limits.

**60-second answer**
Scale on request count or queue depth with fast out and slow in, gate traffic on readiness, protect the database from connection storms and deploy with draining and backward-compatible changes.

**Further reading**
- [ECS service auto scaling](https://docs.aws.amazon.com/AmazonECS/latest/developerguide/service-auto-scaling.html)
