# Vector senior Java interview deck

[Open the dedicated Interview Coach topic](http://127.0.0.1:8100/#/java/topic/vector-java) · [Preparation roadmap](00-Preparation-Roadmap.md) · [Top 100 with spoken answers](25-Top-100-Questions.md) · [Last-minute revision](26-Last-Minute-Revision.md) · [Mock interviews](24-Mock-Interviews.md) · [Validation and status](VALIDATION.md)

This directory is the Vector deck. Its source prompt, [Vector_Java_Interview_Master_Prompt.md](../Vector_Java_Interview_Master_Prompt.md), stays one directory above it. The decision to use a dedicated `vector-java-interview/` folder is recorded here, as the prompt requires. The Coach reads the same Markdown as the offline deck through [`skills/java/19_vector_java.md`](../../../interview-coach/skills/java/19_vector_java.md). Each question has a stable ID, a spoken answer, a practical check and answered follow-ups. In Coach, use **Practice mode** to answer before revealing the explanation, or **Mock round on this topic** to rehearse this deck alone.

**Honest status:** 267 of the 600 planned primary questions are written, with full answers. The rest of the master prompt's targets are still open; [VALIDATION.md](VALIDATION.md) lists the exact gaps per module and the next work.

## Where things are

| Need | File |
|---|---|
| Schedules (24 hours, 3 days, 7 days) | [00-Preparation-Roadmap.md](00-Preparation-Roadmap.md) |
| 25 mandatory questions | [25-Rapid-Revision.md](25-Rapid-Revision.md) |
| Module banks 01-20 | [Core Java](01-Core-Java.md) · [Patterns](02-Design-Patterns.md) · [Collections](03-Collections.md) · [Concurrency](04-Multithreading.md) · [Exceptions](05-Exception-Handling.md) · [Modern Java](06-Modern-Java.md) · [JVM](07-JVM-Performance.md) · [Spring Core](08-Spring-Core.md) · [Spring MVC](09-Spring-MVC.md) · [Spring Boot](10-Spring-Boot.md) · [Security](11-Spring-Security.md) · [JPA](12-JPA-Hibernate.md) · [Microservices](13-Microservices-REST.md) · [MySQL](14-MySQL-SQL.md) · [Testing](15-JUnit-Mockito.md) · [Migration](16-Technology-Migration.md) · [AWS/Docker/CI](17-AWS-Docker-CICD.md) · [SonarQube](18-SonarQube.md) · [AI](19-Claude-AI-Engineering.md) · [Resume](20-Resume-Based-Questions.md) |
| P0 implementation drills | [01-P0-Implementation.md](01-P0-Implementation.md) |
| 30 production scenarios | [22-Production-Scenarios.md](22-Production-Scenarios.md) |
| Runnable coding exercises | [coding/](coding/) (32 checked exercises in five Java programs) |
| Six mock rounds and key | [24-Mock-Interviews.md](24-Mock-Interviews.md) · [answer key](24-Mock-Answer-Key.md) |
| Cheat sheets and flashcards | [26-Last-Minute-Revision.md](26-Last-Minute-Revision.md) · [28-Flashcards.md](28-Flashcards.md) |
| Progress | [27-Interview-Readiness-Tracker.md](27-Interview-Readiness-Tracker.md) |
| Client research (unverified) | [29-Account-Research.md](29-Account-Research.md) |
| Machine-readable index | [manifest.json](manifest.json) |

## Ten-question diagnostic

Answer Q1, Q2, Q5, Q8, Q10, Q12, Q14, Q18, Q23 and Q25 without notes. Allow 60 seconds per answer and two minutes per practical check. Mark each as **explain**, **trace**, or **revisit** according to what you could demonstrate. For Q25, distinguish your own contribution from hypothetical advice. The numbering of the first 29 questions is unchanged.

## Study routes

| Time available | Sequence |
|---|---|
| Next 24 hours | Follow the [crash course](00-Preparation-Roadmap.md): the [Top 100](25-Top-100-Questions.md) in three blocks with breaks and sleep, the cheat sheets, the resume stories and one combined mock. |
| Three days | Day 1 Java foundations, day 2 Spring and persistence, day 3 migration, SQL, testing, DevOps, stories and a timed mock. |
| Seven days | One theme per day, then two timed mocks and a second attempt on missed cards. Details in the roadmap. |

## Rules this deck follows

- Hypothetical practice scenarios are labelled as hypothetical. Nothing here describes the real client's architecture.
- Your own experience is never invented. The [resume module](20-Resume-Based-Questions.md) and the [migration checklist](16-Technology-Migration.md) mark every personal fact as **CONFIRM**; fill them from your tickets and commits before saying them aloud.
- SonarLint is explained conceptually only, because no hands-on experience is claimed.
- Version-sensitive statements carry their version. Verify against the linked official documentation before quoting a number you are unsure of.

## Maintaining the deck

```text
py build_manifest.py      # rebuild manifest.json, extend the tracker, check IDs, sections and relative links
py build_top100.py        # regenerate 25-Top-100-Questions.md from the cards
java coding/StringsAndArrays.java    # and the other programs in coding/
```

Add a question by appending a `### Qnn [senior] title` block with a unique `qid: vector-java-nnn` to the right module, then run the manifest script. The Coach picks it up without a code change.
