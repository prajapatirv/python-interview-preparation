# Validation and status

Recorded on 2026-12-15. Nothing here is claimed beyond what was run. Version-sensitive statements in the cards were written from knowledge, not re-verified against official documentation in this session (no browsing was performed), and each card links the official page to check.

## Completed versus pending against the master prompt

| Deliverable | Target | Done | Pending |
|---|---:|---:|---:|
| Primary questions with full answers | 600 | **267** | 333 |
| Top 25 mandatory questions | 25 | 25 | 0 |
| Top 100 with spoken answers | 100 | 100 | 0 |
| Standalone coding exercises with checks | 50 | **32** | 18 |
| Standalone production scenarios | 30 | **30** | 0 (compact form: evidence, fix, validation) |
| Mock rounds with answer key | 6 | 6 | 0 |
| Schedules (24 h, 3-day, 7-day) | 3 | 3 | 0 |
| Cheat sheets, flashcards, tracker | yes | yes (56 flashcards) | more flashcards |
| Hands-on application (Enterprise Learning and Compliance system) | 1 | **0** | all |
| Modernization lab (legacy Java 8 to 17/21 with builds) | 1 | **0** | all |
| 25 practical SQL exercises and 10 SQL troubleshooting scenarios | 25 + 10 | 10 queries listed (Q211) and 10 symptoms (Q212) | 15 SQL exercises with sample data and expected results |
| Account research verified from official sources | yes | **no** | needs browsing; see [29-Account-Research.md](29-Account-Research.md) |

### Per-module counts (minimum from the master prompt)

| Module | Done | Minimum | Gap |
|---|---:|---:|---:|
| Rapid revision and P0 drills (counted separately) | 29 | n/a | n/a |
| 01 Core Java and OOP | 18 | 35 | 17 |
| 02 Singleton and patterns | 16 | 20 | 4 |
| 03 Collections | 15 | 30 | 15 |
| 04 Multithreading | 16 | 35 | 19 |
| 05 Exception handling | 11 | 15 | 4 |
| 06 Modern Java | 10 | 30 | 20 |
| 07 JVM and performance | 7 | 20 | 13 |
| 08 Spring Core | 13 | 35 | 22 |
| 09 Spring MVC | 11 | 35 | 24 |
| 10 Spring Boot | 20 | 60 | 40 |
| 11 Spring Security | 11 | 30 | 19 |
| 12 JPA and Hibernate | 13 | 40 | 27 |
| 13 Microservices and REST | 10 | 35 | 25 |
| 14 MySQL and SQL | 12 | 35 | 23 |
| 15 JUnit and Mockito | 8 | 25 | 17 |
| 16 Migration, Gradle, Maven | 10 | 35 | 25 |
| 17 AWS, Docker, CI/CD | 10 | 30 | 20 |
| 18 SonarQube | 7 | 15 | 8 |
| 19 Claude and AI | 8 | 20 | 12 |
| 20 Resume and projects | 12 | 20 | 8 |

No module has reached its minimum yet. `py build_manifest.py` prints these figures from the files, so they cannot drift from the content.

## Checks that were run

| Check | Command | Result |
|---|---|---|
| Manifest, unique IDs and numbers, required sections, relative links | `py build_manifest.py` | 267 questions, no problems reported |
| Top 100 generation | `py build_top100.py` | 100 entries written |
| Lint of the deck's Python scripts | `.venv/Scripts/ruff.exe check java/InterviewTopic/vector-java-interview/` | all checks passed |
| Coach parses every question (concepts and 60-second sections present) | `bank.parse_questions` over each module file | 267 parsed, none missing a section |
| Coach test suite | `cd interview-coach && ../.venv/Scripts/python.exe -m pytest -q` | all passed (4 live-Supabase tests skipped by design) |
| Java exercises | `java StringsAndArrays.java`, `CollectionsAndStreams.java`, `ConcurrencyExercises.java`, `DesignAndExceptions.java`, `EnrollmentCounts.java` from `coding/` | every assertion passed, no failure output |

### Environment and caveat

The Java programs were run with **OpenJDK 26.0.1** (IntelliJ's JDK on this machine), not the Java 21 baseline the deck teaches. They use nothing newer than Java 17 features (records, pattern `instanceof`, `Stream.toList`), so they should run on 17 and 21, but that was **not** verified here. Run them on JDK 21 before you rely on that. No Spring, Gradle, MySQL or Docker build was run, because the hands-on application and modernization lab do not exist yet.

## Assumptions and risks

- The cards describe Spring Boot 2.7 and 3.x, Spring Security 5.7 and 6, Hibernate 5 and 6, JUnit 5, Mockito 5, MySQL 8.0 and Java 8, 11, 17 and 21. Statements about later releases (Boot 4, Java 22+) were deliberately not made.
- Specific numbers (default thresholds, version where a feature became final) come from memory of official documentation. The riskiest to double-check before quoting: the Boot version in which structured logging, `RestClient` and the virtual-thread property arrived, the Java 21 generational ZGC flag, and JaCoCo or Gradle support for newer JDKs.
- Resume answers use only the facts in the master prompt. Every personal claim is marked **CONFIRM**. No result, metric or version from your projects was invented.
- Client identification (Vector Solutions) and the Cybage case study are unverified leads.

## Recommended next study action

Do the diagnostic in [README.md](README.md), then the [Top 100](25-Top-100-Questions.md) aloud over a day, then fill the resume **CONFIRM** items from your own records. These matter more for the interview than the remaining 333 questions.

## Resume instruction for the next build session

Continue module by module in this order, appending questions with the next free number (Q268 onward) and re-running `py build_manifest.py` after each batch:

1. Spring Boot (40 more), Spring Core (22), Spring MVC (24): the deepest P0 modules.
2. Collections (15), Multithreading (19), Core Java (17), Modern Java (20).
3. JPA (27), Security (19), Microservices (25), MySQL (23), Migration (25), Testing (17).
4. P1 modules: JVM (13), AWS/Docker/CI (20), SonarQube (8), AI (12), Resume (8).
5. Build the Enterprise Learning and Compliance application under `23-Hands-On-Project/` and the legacy-to-modern lab under `23b-Modernization-Lab/`, with real Gradle wrappers, then record exact commands and test results here.
6. Add the remaining 18 coding exercises and 15 SQL exercises with sample data.
