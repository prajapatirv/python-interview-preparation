# Module 20 — Resume and project-based questions (P0)

**Read this first.** Everything here is built only from the facts in the master prompt and the evaluation email. Items marked **CONFIRM** are things you must verify from your own memory, tickets, commits or documents before saying them aloud. Never state a version, metric, responsibility or outcome you cannot defend under follow-up questions. These are rehearsal frameworks, not statements of fact about your work.

Candidate profile as reported: Ravikumar Bhalsod, Senior System Analyst, Cybage Software; 12 years 6 months total, 5 years 6 months at Cybage; Oracle Certified Associate Java SE 8; 4+ years of technical leadership; Python and AWS automation, Quarkus, Dropwizard, Claude via Bedrock and Amazon Q.

### Q256 [senior] Give me a 60-second introduction.
qid: vector-java-256
tags: vector, resume, behavioral
objective: behavioral

**Start here: the concepts**
A good introduction answers who you are, what you have built, what you are strongest at and why you fit this role, in a short, natural narrative.

**What the interviewer is checking**
Clarity, relevance to a senior hands-on Java role and honesty about recent focus.

**How I answer it**
- Identity: senior system analyst at Cybage with about 12.5 years of experience, 5.5 of them at Cybage. **CONFIRM** your preferred phrasing of title and tenure.
- Strengths: Core Java and backend services, the Spring ecosystem, MySQL and testing, modernization work (REST API rewriting, Gradle and Java upgrades, security updates) and technical leadership.
- Recent work: Python and AWS automation, Quarkus and Dropwizard services and extensive use of Claude in the last project. **CONFIRM** details you can discuss.
- Fit: you want to return to hands-on Spring and Spring Boot development on a product, and you have been refreshing implementation fluency (be ready to show it).
- Close with one sentence about what you are looking for and invite questions.
- Keep it under 60 seconds; do not list every technology.

**Trade-offs and what can go wrong**
Overclaiming recent Spring depth invites a hard follow-up. Underplaying leadership loses your differentiator.

**Practical check**
Record yourself, time it and remove any claim you cannot support in two follow-up questions.

**Follow-ups to expect**
- *Which of those is your strongest?* Pick one and prove it with a specific example.
- *What have you done most recently in Spring?* Answer truthfully and say how you refreshed.

**60-second answer**
"I'm a senior system analyst at Cybage with about twelve and a half years in Java backend work, five and a half at Cybage. My core is Java and the Spring stack, MySQL, testing and modernisation, including REST API rewriting and Java and Gradle upgrades, and I've led teams. Recently I've worked on Python and AWS automation, Quarkus and Dropwizard services and used Claude extensively. I'm keen to get back to hands-on Spring Boot product engineering." Adjust to match your confirmed facts.

**Further reading**
- [Self-introduction guide](https://www.themuse.com/advice/how-to-answer-tell-me-about-yourself)

### Q257 [senior] Give me a two-minute career overview.
qid: vector-java-257
tags: vector, resume, behavioral
objective: behavioral

**Start here: the concepts**
A career overview shows progression: what you did, what you learned and how responsibility grew.

**What the interviewer is checking**
Coherence, growth and fit.

**How I answer it**
- Order chronologically or by theme; keep each stop to one or two sentences about the problem, your role and the technology. **CONFIRM** dates and employers.
- Projects documented in the resume: theater and billing system (Spring MVC, Hibernate, MySQL); e-commerce and eFax (Groovy/Grails, REST, framework upgrade); FEC file submission (Spring Batch and MVC, Hibernate, Oracle, REST integration, TDD); CentralBOS ERP (Spring Boot 2.0, PostgreSQL, inventory and manufacturing, iDempiere/OSGi); Cvent conference Struts migration (Dropwizard, upgrades, OpenSearch, RabbitMQ, API key rotation); SambaSafety data acquisition (Quarkus, Picocli parsers, Python, Airflow on AWS, ETL); AI hackathon (Ops Master Agent).
- Highlight the through-line: backend services, data, migration and quality.
- Show leadership growth: from developer to leading work and reviewing code. **CONFIRM** team sizes and your exact role.
- Finish with the current direction and why this role.

**Trade-offs and what can go wrong**
Reciting every project is too long. Pick three that best support the role.

**Practical check**
Prepare a two-minute version and a thirty-second version; use the long one only if asked.

**Follow-ups to expect**
- *Which project are you proudest of?* Choose one with a clear challenge, your actions and an outcome you can prove.
- *Why did you move between technologies?* Explain with project needs, not just interest.

**60-second answer**
Walk through three or four projects chronologically with the problem, your role and the lesson, then connect them to a return to hands-on Spring product development.

**Further reading**
- [STAR method overview](https://www.themuse.com/advice/star-interview-method)

### Q258 [senior] SambaSafety data acquisition: describe the architecture, your role and the hardest problem.
qid: vector-java-258
tags: vector, resume, project
objective: behavioral

**Start here: the concepts**
This project, as summarised in the resume, involved Java with Quarkus and Picocli parsers, Python automation, AWS (MWAA/Airflow, S3, Lambda, SES), ETL, large files, monitoring, Kafka downstream workflows and Claude-assisted engineering. **CONFIRM** which parts you built.

**What the interviewer is checking**
Depth of ownership and ability to reason about data pipelines and operations.

**How I answer it**
- Situation: why the data was acquired and in what formats and volumes. **CONFIRM** scale numbers; if unknown, say so.
- Architecture (describe only what you know): files arrive in S3, an Airflow DAG on MWAA orchestrates parsing steps, Java Quarkus/Picocli command-line parsers transform records, Lambda and SES for triggers and notifications, outputs flow to downstream consumers, possibly through Kafka.
- Your role: which components you wrote, which you designed and which you reviewed. **CONFIRM**.
- Technical decisions to discuss: streaming parsing instead of loading whole files, idempotent reruns of DAG tasks, retries and failure alerts, schema validation, memory control for large files.
- Hardest problem: pick a real one (for example a very large file, malformed records or a flaky source) and explain diagnosis and fix. **CONFIRM** the real example.
- Monitoring: Airflow task states, alerting, data-quality checks, dashboards.
- Claude assistance: what you used it for and how you verified output.

**Trade-offs and what can go wrong**
Mixing hypothetical design advice with real history can mislead; label which is which. Do not claim Kafka work if you only consumed from it.

**Practical check**
List every component with a tag: built by me, designed by me, reviewed by me, used by me.

**Follow-ups to expect**
- *How do you make a DAG task idempotent?* Deterministic outputs keyed by run date, overwrite or upsert semantics.
- *How did you handle very large files?* Stream and chunk with bounded memory (give your real approach and real sizes, or say you do not remember them).

**60-second answer**
Describe the pipeline end to end, state your concrete contribution, one hard problem you solved with evidence, how it was monitored and what you would improve, labelling any hypothetical parts clearly.

**Further reading**
- [Amazon MWAA](https://docs.aws.amazon.com/mwaa/latest/userguide/what-is-mwaa.html)

### Q259 [senior] Cvent conference Struts migration: walk me through the technical decisions, upgrades and leadership.
qid: vector-java-259
tags: vector, resume, project, migration
objective: behavioral

**Start here: the concepts**
Per the resume summary this work involved a Struts migration to Dropwizard, Maven-related upgrades, Elasticsearch to OpenSearch, logging changes, API key rotation, RabbitMQ, Oracle and PostgreSQL, code review and leadership. **CONFIRM** exactly which of these you personally did.

**What the interviewer is checking**
Your ability to reason about migration strategy and to lead a team.

**How I answer it**
- Situation: why leave Struts (end-of-life, security, maintainability). **CONFIRM** the stated driver.
- Strategy: incremental migration of actions to REST resources in Dropwizard, contract tests to protect behaviour, parallel running where possible. **CONFIRM** what you actually used.
- Technical items: dependency and Maven plugin upgrades, replacing Elasticsearch with OpenSearch (client and API compatibility differences), logging framework changes, rotating API keys safely with an overlap window (Q177), RabbitMQ integration for asynchronous work, Oracle and PostgreSQL data access differences.
- Leadership: how you split work, reviewed code, mentored and made decisions; what you did personally versus delegated. **CONFIRM** team size.
- Risks and rollout: feature flags, canaries, monitoring, rollback.
- Outcome: only measurable results you know; otherwise describe qualitative improvements honestly.

**Trade-offs and what can go wrong**
Taking credit for the whole migration invites follow-ups. Be precise about your portion.

**Practical check**
Prepare three tough follow-ups (what failed, what you would change, how you convinced others) with honest answers.

**Follow-ups to expect**
- *Why OpenSearch?* Licensing and AWS alignment (verify the project's actual reason).
- *How did you rotate keys without downtime?* Dual-valid keys for a transition period and staged client updates.

**60-second answer**
State the driver, the incremental strategy, your technical contributions, how you led and reviewed, how you de-risked rollout and the outcome, using only confirmed details.

**Further reading**
- [Dropwizard documentation](https://www.dropwizard.io/en/stable/)

### Q260 [senior] CentralBOS ERP (Spring Boot 2.0, PostgreSQL, inventory, warehouse and manufacturing, iDempiere/OSGi): what did you build and what would you do differently with Boot 3?
qid: vector-java-260
tags: vector, resume, project, spring-boot
objective: behavioral

**Start here: the concepts**
This is your most direct Spring Boot reference from the resume. Expect depth questions. **CONFIRM** modules you built, versions and database design decisions.

**What the interviewer is checking**
Real Spring Boot fluency and honest awareness of change since Boot 2.0.

**How I answer it**
- Domain: inventory, warehouse and manufacturing workflows; PostgreSQL; integration with iDempiere (an open-source ERP) built on OSGi. **CONFIRM** the integration style and your part.
- Technical topics to prepare: transaction boundaries across inventory movements, concurrency on stock levels (optimistic locking or conditional updates), REST design, validation and error handling, testing approach.
- Boot 2.0 era facts: Java 8, `javax.*` namespace, `WebSecurityConfigurerAdapter`, Hibernate 5, no Micrometer Tracing.
- With Boot 3 today: Java 17 minimum, Jakarta namespace, SecurityFilterChain beans, Hibernate 6, Actuator and Micrometer observability, test slices, native image options and virtual threads (Boot 3.2+).
- Be ready to answer "when did you last write Spring code?" truthfully, with the refresh plan: this practice repository, the hypothetical application and the Boot 3 migration lab.
- Problems you may be asked: stock going negative under concurrency, N+1 in lists, slow reports.

**Trade-offs and what can go wrong**
Claiming familiarity with Boot 3 features you have only read about is risky; say "I have studied and practised it in a lab".

**Practical check**
Prepare a 3-minute explanation of one design decision in this project with its alternatives and trade-offs.

**Follow-ups to expect**
- *How do you prevent oversell of stock?* A conditional update or locking (Q85, Q183).
- *What would you change in Boot 3?* Security configuration, observability and Jakarta rename.

**60-second answer**
Explain the domain, your contribution, one concrete design and concurrency decision, and contrast what Boot 2.0 required with what Boot 3 changes, honestly stating how you have refreshed your current skills.

**Further reading**
- [iDempiere project](https://www.idempiere.org/)

### Q261 [senior] FEC file submission: Spring Batch and MVC, Hibernate, Oracle, REST integration and TDD. How did the batch work and how did you test it?
qid: vector-java-261
tags: vector, resume, project, batch
objective: behavioral

**Start here: the concepts**
Spring Batch structures jobs into steps with readers, processors and writers, chunked commits, restartability and a job repository. **CONFIRM** your actual usage.

**What the interviewer is checking**
Batch design understanding and testing discipline.

**How I answer it**
- Job structure: read a source (file or database) in chunks, process or validate, write to Oracle through Hibernate or JDBC, call a REST endpoint for submission. **CONFIRM** the real flow.
- Chunk size trade-off: transaction size, memory, rollback scope.
- Fault tolerance: skip and retry policies, listeners, restart from the last committed chunk, idempotent submissions with unique keys.
- Testing with TDD: unit tests for processors, `JobLauncherTestUtils` for jobs, embedded database or Testcontainers for integration, mocked REST endpoints with WireMock or MockRestServiceServer.
- Oracle specifics: sequence-based IDs (batching works), date/time handling, locking behaviour. **CONFIRM** versions.
- Monitoring: job execution tables, alerting on failed jobs, audit of submitted files.

**Trade-offs and what can go wrong**
Large chunk sizes make failures expensive; tiny sizes are slow. Non-idempotent submissions duplicate on restart.

**Practical check**
Describe how a failed job restarts and what prevents double submission.

**Follow-ups to expect**
- *How do you test a failing step?* Inject bad input and assert skip counts and execution status.
- *Why TDD here?* Business rules for submission needed exact, repeatable verification (adjust to your truth).

**60-second answer**
Chunked steps with fault tolerance and restartability, idempotent submission, TDD at processor and job levels, and an explanation of Oracle and REST integration details I actually handled.

**Further reading**
- [Spring Batch reference](https://docs.spring.io/spring-batch/reference/)

### Q262 [senior] Theater DNA (Spring MVC, Hibernate, MySQL, billing and reporting) and E-Commerce/eFax (Grails 2.2.3 to 2.4.4 upgrade): what do you remember and what did you learn?
qid: vector-java-262
tags: vector, resume, project
objective: behavioral

**Start here: the concepts**
These are older projects. Interviewers use them to check breadth and to test whether you can speak about them accurately without inflating them. **CONFIRM** what you remember well.

**What the interviewer is checking**
Depth where you claim it and honesty about older work.

**How I answer it**
- Theater DNA: Spring MVC with Hibernate on MySQL; billing and reporting. Likely topics: transaction boundaries for billing, report query performance, indexing, Hibernate mapping and N+1. **CONFIRM** your role.
- E-Commerce/eFax: Groovy and Grails with REST, MySQL and Oracle; the framework upgrade from Grails 2.2.3 to 2.4.4 and unit and integration tests.
- For the upgrade story use STAR: what changed between versions (plugins, GORM, Groovy version, dependency resolution), how you found breakages (test suite), how you resolved them and how you verified. **CONFIRM** the real issues you hit.
- Lessons that carry to modern work: upgrade in small steps, protect behaviour with tests, check plugin compatibility first.
- If you cannot recall specifics, say what you can recall and the general approach rather than inventing details.
- Keep these answers short unless asked; the interview focus is likely recent and Spring-related.

**Trade-offs and what can go wrong**
Long answers about very old work waste time. Inventing details is worse than saying "I don't remember the exact version".

**Practical check**
Write three true sentences about each project and one lesson you still apply.

**Follow-ups to expect**
- *Compare Grails to Spring Boot?* Grails builds on Spring with Groovy conventions and GORM; Boot is more explicit and Java-centric.
- *Hardest bug there?* Use a real, specific one.

**60-second answer**
Briefly describe the stack and your role, tell one upgrade or performance story with real specifics and state the lesson you apply today, without padding.

**Further reading**
- [Grails documentation](https://docs.grails.org/)

### Q263 [senior] AI hackathon: the Ops Master Agent (TypeScript, Bedrock/Claude, Terraform, ECS Fargate, RDS, approval gates and audit trail). Explain the design.
qid: vector-java-263
tags: vector, resume, project, ai
objective: behavioral

**Start here: the concepts**
As summarised, this was an agent that helps with operations tasks using Claude through Bedrock, deployed on ECS Fargate with RDS, defined with Terraform, with approval gates and an audit trail. **CONFIRM** whether you built it alone or in a team, and what was demonstrated versus production.

**What the interviewer is checking**
Pragmatic AI engineering and safety design.

**How I answer it**
- Purpose: operations assistance (for example diagnosing issues and proposing actions). **CONFIRM** the actual use cases.
- Architecture: a TypeScript service calls Claude via Bedrock, tools expose read-only diagnostics and mutating actions; ECS Fargate runs it; RDS stores state and audit records; Terraform defines infrastructure.
- Safety: mutating actions need an explicit human approval step; every request, model response, tool call and approval is logged in an append-only audit table with the user, time and correlation ID.
- Guardrails: least-privilege IAM roles, allow-listed tools, input validation, timeouts, budgets, treating tool output as untrusted (Q252).
- Evaluation: how you tested prompts and tool selection. **CONFIRM**.
- Limits: it was a hackathon prototype; list what you would harden for production (authN/authZ, rate limits, secrets, monitoring).
- Relevance to Java roles: the same principles apply to Java services calling AI through an interface.

**Trade-offs and what can go wrong**
Overselling a hackathon prototype as production-grade is easy to expose. State its maturity plainly.

**Practical check**
Draw the architecture and mark the approval gate and the audit trail write points.

**Follow-ups to expect**
- *What prevents a destructive action?* The approval gate, narrow tool permissions and no delete tools.
- *How do you audit?* Append-only records with correlation IDs.

**60-second answer**
Describe the agent loop, the tool boundary, the approval gate and audit trail, the AWS and Terraform deployment and be explicit that it was a prototype with a short list of production hardening steps.

**Further reading**
- [Terraform documentation](https://developer.hashicorp.com/terraform/docs)

### Q264 [senior] After recent Python, AWS and AI work, how ready are you to be hands-on in Spring development again?
qid: vector-java-264
tags: vector, resume, behavioral
objective: behavioral

**Start here: the concepts**
This is a direct challenge to the recency of Spring work. Answer honestly, show evidence of refreshing and describe how you will ramp quickly.

**What the interviewer is checking**
Honesty, self-awareness and a credible plan.

**How I answer it**
- Acknowledge: recent projects used Quarkus, Dropwizard, Python and AWS; your Spring Boot experience in the evaluation was reported as about 4.5 years combined across Spring technologies (self-rated 7 of 10). **CONFIRM** the phrasing you want.
- Evidence of refresh: studying and practising the Spring and Boot internals, building the practice application and migration lab in this repository, and working through the question bank. State this only if you have done it.
- Transferable skills: Core Java strength (rated 8 of 10), testing, SQL, migrations, design and review.
- Ramp plan: first two weeks on the codebase and conventions with pairing, small tickets first, then ownership of a module.
- What you will ask: Java and Boot versions, build tooling, testing and deployment practices.
- Do not claim you wrote Boot 3 production code if you did not.

**Trade-offs and what can go wrong**
Defensiveness or exaggeration damages trust. Clear honesty plus a plan builds it.

**Practical check**
Rehearse the answer in 60 seconds and include one concrete Spring task you completed recently in practice.

**Follow-ups to expect**
- *Show me you remember Spring.* Be ready to explain a bean lifecycle, transaction proxy or Security filter chain.
- *What is your weakest area?* Name a real one and your plan.

**60-second answer**
"My recent projects used Quarkus, Dropwizard, Python and AWS, so I've deliberately refreshed my Spring Boot work through hands-on practice and a migration lab. My core Java, SQL, testing and migration skills transfer directly, and I'd expect to be productive on small tickets quickly with the team's conventions."

**Further reading**
- [Spring Boot reference](https://docs.spring.io/spring-boot/reference/index.html)

### Q265 [senior] Technical leadership versus individual contribution: how do you describe your role truthfully?
qid: vector-java-265
tags: vector, resume, leadership
objective: behavioral

**Start here: the concepts**
The target is a senior hands-on engineer. Leadership experience is valuable, but interviewers will test whether you still write and own code.

**What the interviewer is checking**
Balanced credibility.

**How I answer it**
- State the split plainly: the resume shows 4+ years of technical leadership; describe what that meant (design decisions, code review, mentoring, planning, client communication) and what share was hands-on coding. **CONFIRM** the actual split and team sizes.
- Provide proof of hands-on work: concrete code you wrote recently, upgrades you executed, bugs you diagnosed.
- Leadership examples: how you set standards, handled disagreements, unblocked others and communicated risk. Use STAR with real facts.
- Preference: say you want a senior engineer role with hands-on delivery and technical influence, if true.
- Avoid titles-as-claims; talk about decisions and outcomes.
- Be ready to discuss how you stay technical: reading code, reviews, building prototypes.

**Trade-offs and what can go wrong**
Presenting only as a manager risks rejection for a hands-on role; presenting only as an individual contributor hides a strength. Present both with evidence.

**Practical check**
Write two examples: one where you wrote the critical code and one where you enabled others, with outcomes you can verify.

**Follow-ups to expect**
- *Do you still code daily?* Answer truthfully with a typical week.
- *How do you handle a weaker teammate?* Specific coaching steps from real experience.

**60-second answer**
I say what leadership meant in practice, show recent hands-on evidence, give one example of each, and state that I want to be a hands-on senior engineer who also raises team quality.

**Further reading**
- [The Staff Engineer's Path (Reilly)](https://www.oreilly.com/library/view/the-staffengineers-path/9781098118723/)

### Q266 [senior] How would you answer the evaluation-form numbers: 4.5 years on Spring-family technologies at 7/10, 8+ years on CI/CD, AWS and Docker at 6/10?
qid: vector-java-266
tags: vector, resume, behavioral
objective: behavioral

**Start here: the concepts**
Self-ratings and combined durations invite probing. The honest approach explains what the numbers cover and what they do not claim.

**What the interviewer is checking**
Consistency between ratings and demonstrated depth, and your ability to calibrate.

**How I answer it**
- The 4.5 years are a combined figure across Spring, Spring Boot, Spring Security, JPA, Hibernate and microservices; do not claim 4.5 years of each. Do not infer individual durations.
- The 7/10 means strong working knowledge with room to deepen; give examples of what a 7 looks like (you can explain internals, write and debug typical features, but have gaps in the newest versions).
- CI/CD, AWS and Docker "8+ years as collectively reported" at 6/10: you have used them across projects, with the strongest recent experience in AWS automation (MWAA, S3, Lambda, SES, ECS Fargate in the hackathon) and CI pipelines; gaps could include deep Kubernetes or advanced networking.
- Core Java at 8/10 and MySQL/JUnit at 8/10: back them with depth (concurrency, collections, indexing, testing patterns).
- SonarQube 6/10 hands-on and no SonarLint experience (Q246).
- If a question lands in a gap, say what you know, how you would find out and give a related example.
- Do not retroactively inflate ratings in the interview.

**Trade-offs and what can go wrong**
Contradicting your submitted ratings looks careless. Be consistent and explain.

**Practical check**
For each rating write the three strongest and three weakest topics you can name.

**Follow-ups to expect**
- *Why only 6 for AWS?* Breadth versus depth; name what you have not done.
- *What would make you an 8?* Concrete experiences you plan to gain.

**60-second answer**
I explain that the durations are combined and the ratings reflect strong working knowledge with identified gaps, back each with specific strengths, and say plainly where I am still growing.

**Further reading**
- [Calibrating self-assessment (general guidance)](https://hbr.org/2018/06/how-to-accurately-assess-your-own-skills)

### Q267 [senior] Questions you should ask the interviewer about the team, stack and expectations.
qid: vector-java-267
tags: vector, resume, behavioral
objective: behavioral

**Start here: the concepts**
Good questions show seniority and help you assess fit. They also clarify which parts of this deck matter most.

**What the interviewer is checking**
Curiosity, judgement and priorities.

**How I answer it**
- Technology: which Java, Spring Boot and Gradle or Maven versions are in use; any planned upgrades; database and cloud services; testing and CI practices.
- Process: how code review, releases and on-call work; what a typical first 30, 60 and 90 days look like.
- Product and domain: which part of the platform the role touches (training, compliance, reporting); scale and reliability expectations.
- Team: size, seniority mix, how technical decisions are made and how knowledge is shared.
- Expectations: what "success in six months" looks like; the mix of new development, modernization and maintenance.
- AI usage: approved tools and policies for AI-assisted development (ties to your Claude experience).
- Do not ask about information you were told not to seek (confidential client details) and keep it professional.

**Trade-offs and what can go wrong**
Asking only about compensation or leave early in a technical round looks unprepared. Ask questions whose answers you actually care about.

**Practical check**
Pick five questions and rank them by what would change your decision.

**Follow-ups to expect**
- *Any concerns about your fit?* Invite the feedback and respond constructively.
- *Do you have a timeline?* Be honest and flexible.

**60-second answer**
I ask about versions and upgrade plans, review and release process, domain and scale, team decision making, success criteria and AI tool policy, and I invite feedback on any concerns.

**Further reading**
- [Questions to ask in a technical interview (general)](https://www.themuse.com/advice/51-great-questions-to-ask-in-an-interview)
