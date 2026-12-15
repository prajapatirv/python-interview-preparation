# Preparation roadmap

Three schedules for the same material: a 24-hour crash course, a three-day intensive and a seven-day plan. The 24-hour plan is **24 elapsed hours with sleep and breaks**, not 24 hours of study. The allocation below is a proposal for this account, not an official scoring pattern.

| Area | Share | Where to study |
|---|---:|---|
| Core Java, modern Java, concurrency | 25% | [01](01-Core-Java.md), [03](03-Collections.md), [04](04-Multithreading.md), [06](06-Modern-Java.md), [05](05-Exception-Handling.md) |
| Spring Boot | 20% | [10](10-Spring-Boot.md) |
| Spring Core, MVC, Security | 15% | [08](08-Spring-Core.md), [09](09-Spring-MVC.md), [11](11-Spring-Security.md) |
| JPA, Hibernate, MySQL | 10% | [12](12-JPA-Hibernate.md), [14](14-MySQL-SQL.md) |
| Microservices and REST | 10% | [13](13-Microservices-REST.md) |
| Modernization, Gradle, Maven | 7% | [16](16-Technology-Migration.md) |
| JUnit, SonarQube | 5% | [15](15-JUnit-Mockito.md), [18](18-SonarQube.md) |
| AWS, Docker, CI/CD | 5% | [17](17-AWS-Docker-CICD.md) |
| AI engineering | 3% | [19](19-Claude-AI-Engineering.md) |

Always include the stories: [resume and project questions](20-Resume-Based-Questions.md) and the [confirmation checklist](16-Technology-Migration.md) must be filled with facts you can defend.

## Day zero (30 minutes): diagnose

Answer Q1, Q2, Q5, Q8, Q10, Q12, Q14, Q18, Q23 and Q25 from the [rapid revision deck](25-Rapid-Revision.md) aloud without notes, 60 seconds each. Mark each **explain**, **trace** or **revisit** in the [tracker](27-Interview-Readiness-Tracker.md). Revisit items drive the order of the plan below.

## 24-hour crash course (elapsed time, with sleep)

| Block | Time | Content |
|---|---|---|
| 1 | 75 min | [Top 100](25-Top-100-Questions.md) items 1-8, run `coding/StringsAndArrays.java` and `coding/CollectionsAndStreams.java` |
| break | 20 min | walk, water |
| 2 | 75 min | Items 9-16 (Spring IoC, MVC, Boot startup, auto-configuration) |
| break | 45 min | meal |
| 3 | 75 min | Items 17-25 (transactions, security, JPA, N+1, caches) |
| 4 | 45 min | [Last-minute revision](26-Last-Minute-Revision.md) cheat sheets |
| evening | 60 min | Resume stories: fill the confirmation checklist and rehearse the 60-second introduction |
| sleep | 7-8 h | do not trade sleep for cards |
| morning | 30 min | repeat your **revisit** diagnostics aloud |
| morning | 60 min | one [mock round](24-Mock-Interviews.md) (round 6, combined) |
| before the interview | 15 min | skim Q14 and Q23 only |

## Three-day intensive

- **Day 1: Java foundations.** Core Java and OOP (module 01), singleton and patterns (02), collections (03), concurrency (04), streams and modern Java (06), JVM basics (07). Run all four `coding/` programs. Evening: mock round 1.
- **Day 2: Spring and data.** Spring Core (08), MVC (09), Boot (10), Security (11), JPA (12), REST implementation (Q139). Evening: mock round 2.
- **Day 3: Migration and delivery.** Migration (16), SQL and testing (14, 15), microservices (13), AWS, Docker and CI/CD (17), SonarQube (18), project stories (20), AI (19). Mock rounds 3 to 6 compressed to a 60-minute combined session.

## Seven-day plan

| Day | Focus | Output |
|---|---|---|
| 1 | Core Java, equals and hashCode, collections internals | answer Q30-Q47, Q64-Q78 aloud; run the string and collection programs |
| 2 | Concurrency and exceptions | Q79-Q105; run `ConcurrencyExercises.java` and explain each check |
| 3 | Spring container and MVC | Q123-Q146; draw the startup and request diagrams from memory |
| 4 | Boot, transactions, security, persistence | Q147-Q190; write the migration and access-matrix examples |
| 5 | REST, SQL, tests | Q191-Q220; run EXPLAIN exercises on a local MySQL |
| 6 | Migration, DevOps, AI, projects | Q221-Q267; complete the STAR checklist |
| 7 | Two timed mocks and revisits | rounds 5 and 6; second attempt on every missed question |

## Spaced revision

Re-attempt a missed card after 1 day, 3 days and 7 days. Move on only when you can state the mechanism, a failure case and a verification step. Do not read answers before attempting: use Practice mode in the Coach, or cover the page.

## Commands you can ask a coding agent

CRASH COURSE, LEARN topic, DEEP DIVE topic, QUESTION BANK module, CODING, DEBUG, MOCK INTERVIEW, CROSS QUESTION, REVISION, FLASHCARDS, RESUME REVIEW, MIGRATION LAB, FINAL EVALUATION. In interactive practice an agent should ask one question at a time, wait for your answer, cross-question, then score correctness, depth, practical judgement, clarity and coding separately. No score guarantees selection.
