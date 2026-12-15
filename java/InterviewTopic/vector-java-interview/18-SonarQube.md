# Module 18 — SonarQube and code quality (P1)

Hypothetical interview exercises. The candidate reports hands-on SonarQube experience (6/10) and **no SonarLint hands-on experience**; the SonarLint answer below is conceptual and must be presented that way. Documentation: [SonarQube documentation](https://docs.sonarsource.com/sonarqube/latest/) · [SonarQube for IDE (SonarLint)](https://docs.sonarsource.com/sonarqube-for-ide/).

### Q241 [senior] SonarQube architecture, quality gates and profiles: how do they fit together?
qid: vector-java-241
tags: vector, sonarqube
objective: concept

**Start here: the concepts**
A scanner analyses source code in the build and sends the results to the SonarQube server, which stores them in a database and evaluates them against a quality gate.

**What the interviewer is checking**
Correct vocabulary and the distinction between profile and gate.

**How I answer it**
- Components: the scanner (Gradle `sonar` task, Maven plugin or CLI), the server (web, compute engine, Elasticsearch-based search) and a database (PostgreSQL).
- Quality profile: the set of rules activated per language (what is checked), with severities. The default "Sonar way" is a baseline; teams can extend a copy.
- Quality gate: pass or fail conditions evaluated on the result (what must be true), usually on new code: no new bugs or vulnerabilities, security hotspots reviewed, coverage on new code at or above a threshold, duplication on new code below a threshold, maintainability rating A.
- "Clean as you code": focus on new code so legacy debt does not block delivery while the codebase improves.
- Pull request decoration shows issues on the changed lines (edition-dependent).
- Pipelines call `waitForQualityGate` (Jenkins) or equivalent to fail the build when the gate fails.

**Trade-offs and what can go wrong**
An overly strict gate gets disabled; an overly lax one is ignored. Quality profile drift between projects causes inconsistent results.

**Practical check**
Describe the exact path: Gradle build, JaCoCo XML, scanner upload, server compute, gate result and the pipeline step that reads it.

**Follow-ups to expect**
- *Profile versus gate?* Rules to run versus pass conditions.
- *What is "new code"?* Code changed since a reference point such as the previous version or a number of days.

**60-second answer**
The scanner uploads analysis to the server, profiles define which rules run, and the quality gate decides pass or fail, typically on new code, with the pipeline blocking merges on failure.

**Further reading**
- [Quality gates](https://docs.sonarsource.com/sonarqube/latest/instance-administration/analysis-functions/quality-gates/)

### Q242 [senior] Bugs, vulnerabilities, code smells and security hotspots: what is the difference and how do you treat each?
qid: vector-java-242
tags: vector, sonarqube
objective: concept

**Start here: the concepts**
Sonar classifies findings by impact: reliability issues (bugs), security vulnerabilities, maintainability issues (code smells) and security hotspots needing human review.

**What the interviewer is checking**
Judgement on triage and false positives.

**How I answer it**
- Bug: code likely to behave incorrectly at runtime (null dereference, resource leak); fix promptly.
- Vulnerability: an exploitable weakness (SQL injection path, hard-coded credentials); fix with priority and verify.
- Code smell: maintainability concern (long methods, duplication, cognitive complexity); schedule through refactoring, enforce on new code.
- Security hotspot: security-sensitive code that may or may not be a problem (regex use, cookies, weak crypto configurations); a reviewer marks it Safe, Acknowledged or Fixed with a reason.
- Technical debt: estimated time to fix all maintainability issues; the debt ratio compares it to development cost.
- False positives: mark "Won't fix" or "False positive" with an explanation, or tune the rule or exclusions at the profile level; do not suppress broadly with `@SuppressWarnings` or `//NOSONAR` without a comment.
- Prioritise by severity, exposure and effort.

**Trade-offs and what can go wrong**
Mass suppression hides real issues. Fixing trivial smells while ignoring vulnerabilities misdirects effort.

**Practical check**
Take ten findings from a sample project and classify each with an action and owner.

**Follow-ups to expect**
- *Why are hotspots not auto-failures?* They need context to judge.
- *What is NOSONAR?* A comment that suppresses issues on a line; use sparingly with justification.

**60-second answer**
Bugs and vulnerabilities are fixed first, hotspots are reviewed by a human, smells are handled on new code and by planned refactoring, and false positives are documented rather than silently suppressed.

**Further reading**
- [Security hotspots](https://docs.sonarsource.com/sonarqube/latest/user-guide/security-hotspots/)

### Q243 [senior] Cyclomatic versus cognitive complexity, duplication and how you refactor a method that fails the gate.
qid: vector-java-243
tags: vector, sonarqube, refactoring
objective: coding

**Start here: the concepts**
Cyclomatic complexity counts independent paths through code. Cognitive complexity estimates how hard code is for a human to understand, penalising nesting and breaks in linear flow.

**What the interviewer is checking**
Practical refactoring technique, not metric trivia.

**How I answer it**
- Cyclomatic: each `if`, loop, `case`, `&&`/`||` and catch adds a path; useful for estimating minimum test cases.
- Cognitive: increments for control-flow structures and extra for nesting; Sonar's default rule flags methods above 15.
- Refactor tactics: guard clauses and early returns to flatten nesting; extract methods with intent-revealing names; replace conditional chains with polymorphism or a strategy map (Q51); replace flag arguments with separate methods; use streams only where they clarify; split responsibilities (Q41).
- Duplication: extract shared logic to a method or class; avoid copy-paste between tests via helpers or parameterised tests.
- Keep tests green after each small step; run the characterisation test first for legacy code (Q217).
- Verify with the Sonar metric after the change, and review that readability truly improved.

**Trade-offs and what can go wrong**
Splitting a method into many tiny ones with unclear names can harm readability. Satisfying the metric without simplifying the logic is not a fix.

**Practical check**
Take a 40-line method with nested ifs, refactor with guard clauses and extraction, and compare the Sonar cognitive complexity before and after.

**Follow-ups to expect**
- *Why is cognitive complexity better than cyclomatic for readability?* It weights nesting and ignores constructs that do not hurt comprehension.
- *What duplication threshold is typical?* Gates often use 3% on new code; check your configuration.

**60-second answer**
Cognitive complexity measures understandability; I reduce it with guard clauses, extraction and polymorphism, keep tests green with each step and confirm the metric and readability both improved.

**Further reading**
- [Cognitive Complexity (SonarSource white paper)](https://www.sonarsource.com/docs/CognitiveComplexity.pdf)

### Q244 [senior] Wire SonarQube and JaCoCo into a Gradle build and a Jenkins pipeline: what do you configure?
qid: vector-java-244
tags: vector, sonarqube, gradle, cicd
objective: design

**Start here: the concepts**
The build must produce a coverage report and the scanner must know where sources, tests and reports are, then the pipeline must wait for and respect the gate.

**What the interviewer is checking**
Concrete integration points.

**How I answer it**
- Gradle: apply the `jacoco` and `org.sonarqube` plugins; configure `jacocoTestReport` to produce XML (`xml.required = true`); `test` finalizedBy `jacocoTestReport`.
- Sonar properties (in `build.gradle` or `sonar-project.properties`): `sonar.projectKey`, `sonar.host.url`, `sonar.coverage.jacoco.xmlReportPaths`, `sonar.exclusions` for generated code, `sonar.java.binaries`.
- Token: provide `SONAR_TOKEN` from the CI secret store, never in the repository.
- Jenkins: `withSonarQubeEnv('server') { sh './gradlew build sonar' }` then `timeout(time: 10, unit: 'MINUTES') { waitForQualityGate abortPipeline: true }`; the server calls a webhook back to Jenkins when analysis completes.
- Pull requests: analyse the PR branch with `sonar.pullrequest.*` parameters (edition-dependent) so feedback appears before merge.
- Multi-module projects: aggregate coverage; ensure all modules report to the same project.
- Cache the scanner and Gradle to keep builds fast.

**Trade-offs and what can go wrong**
Missing coverage paths cause "0% coverage", which fails the gate confusingly. A webhook not configured makes `waitForQualityGate` hang until timeout.

**Practical check**
Run the build locally, verify the XML report exists at the configured path and run the scanner against a local SonarQube container.

**Follow-ups to expect**
- *Why is coverage zero?* The report path is wrong or the report was not generated before the scan.
- *Where does the token go?* CI credentials, injected as an environment variable.

**60-second answer**
Generate the JaCoCo XML in Gradle, point Sonar at it, authenticate with a CI-stored token, run the scan in the pipeline, wait for the gate through the webhook and fail the build when it does not pass.

**Further reading**
- [SonarScanner for Gradle](https://docs.sonarsource.com/sonarqube/latest/analyzing-source-code/scanners/sonarscanner-for-gradle/)

### Q245 [senior] A Sonar quality gate fails a pull request. How do you investigate and respond?
qid: vector-java-245
tags: vector, sonarqube, debugging
objective: scenario

**Start here: the concepts**
Read which condition failed, locate the exact lines, decide whether the finding is real and fix or justify it.

**What the interviewer is checking**
Professional handling rather than bypassing the gate.

**How I answer it**
- Open the failed condition: coverage on new code, new vulnerability, duplication, maintainability rating or an unreviewed hotspot.
- Coverage: look at the uncovered new lines; add tests for the branches that carry logic; exclude only what is genuinely untestable (generated code) with justification.
- Vulnerability or bug: reproduce mentally or with a test; fix; if it is a false positive, mark it in Sonar with an explanation, visible to reviewers.
- Duplication: extract common code; for tests, introduce helpers.
- Hotspot: review in the UI with the secure-coding guidance and set the status.
- Re-run the analysis and confirm the gate passes; avoid lowering thresholds to get a green build.
- If the rule itself is wrong for the project, propose a profile change through the team process.
- Communicate in the PR what was fixed and what was marked.

**Trade-offs and what can go wrong**
Pressure to merge leads to suppression habits. Treat repeated false positives as a signal to tune the rule.

**Practical check**
Create a PR that introduces a hard-coded password and uncovered code and walk through the failing conditions.

**Follow-ups to expect**
- *Can you merge when the gate fails?* Only through an explicit, recorded exception policy.
- *Who owns the profile?* The engineering or quality group, with team input.

**60-second answer**
Read the failed condition, find the lines, fix real issues with tests or code changes, document genuine false positives, and never lower the threshold to pass. Repeated false positives lead to a profile discussion.

**Further reading**
- [Clean as you code](https://docs.sonarsource.com/sonarqube/latest/user-guide/clean-as-you-code/)

### Q246 [senior] SonarLint (SonarQube for IDE) versus SonarQube server: explain the difference without claiming hands-on SonarLint experience.
qid: vector-java-246
tags: vector, sonarqube, honesty
objective: comparison

**Start here: the concepts**
SonarQube for IDE (formerly SonarLint) analyses code in the editor as you type; SonarQube Server analyses the whole project centrally in the pipeline and tracks history and gates.

**What the interviewer is checking**
Accurate conceptual knowledge and honesty about experience.

**How I answer it**
- IDE tool: instant feedback on the file being edited, quick fixes and rule descriptions; "connected mode" binds it to the server so it uses the team's profile and shows server-side issues.
- Server: full-project analysis, coverage import, quality gates, history, dashboards, pull request analysis and governance.
- They complement each other: IDE catches issues before commit, the server enforces standards for everyone.
- Honest statement for the interview: "I have used SonarQube in our pipelines and with quality gates. I have not used SonarLint hands-on, but I understand it as the IDE counterpart and connected mode, and I would install and bind it to the team profile."
- If asked what you would check first when adopting it: that rule sets match the server profile, so developers do not see conflicting results.
- Do not claim you have used a feature you only know from documentation.

**Trade-offs and what can go wrong**
Without connected mode the IDE may apply different rules than the pipeline, causing confusion.

**Practical check**
Practise the one-sentence honest statement aloud and a follow-up about how you would roll it out to a team.

**Follow-ups to expect**
- *Does SonarLint replace SonarQube?* No; it lacks project history, gates and coverage.
- *What is connected mode?* Linking the IDE to a server project to share rules and issue status.

**60-second answer**
The IDE tool gives instant per-file feedback and, in connected mode, uses the server's profile. The server provides project-wide analysis, gates and history. I say clearly that I know the pipeline side hands-on and the IDE side conceptually.

**Further reading**
- [Connected mode](https://docs.sonarsource.com/sonarqube-for-ide/intellij/team-features/connected-mode/)

### Q247 [senior] Code review and static analysis together: what do you check that tools cannot?
qid: vector-java-247
tags: vector, sonarqube, review
objective: behavioral

**Start here: the concepts**
Static analysis finds pattern-based defects. Reviews judge design, intent, tests and risk.

**What the interviewer is checking**
Review maturity, relevant to a candidate with technical-leadership experience.

**How I answer it**
- Tools cover: style, common bugs, known vulnerable patterns, complexity, duplication, coverage numbers.
- Humans cover: does it solve the right problem; is the design simple; are boundaries and naming clear; do tests prove behaviour rather than inflate coverage; are failure modes, security and tenant isolation considered; is the change reversible and observable; does the migration or schema change follow safe steps.
- Review checklist for this stack: transaction boundaries, N+1 risks, idempotency of handlers, error handling and logging of sensitive data, API contract changes, configuration and secrets.
- Keep reviews small and fast; automate everything automatable so reviewers focus on judgement.
- Give feedback with reasons and suggestions; separate must-fix from nice-to-have.
- As a lead: set expectations, pair on tricky changes and share recurring findings in the team.

**Trade-offs and what can go wrong**
Large pull requests get rubber-stamped. A tool-green PR can still be wrong.

**Practical check**
Prepare a real example of a review comment you gave that caught something no tool would, only if it is true.

**Follow-ups to expect**
- *How do you handle disagreement?* Discuss trade-offs, use evidence and escalate to a team convention if it recurs.
- *What do you automate?* Formatting, linting, tests and scans.

**60-second answer**
Tools check patterns, reviewers check design, tests, failure modes, security and reversibility. I keep PRs small, automate the mechanical parts and give reasoned, prioritised feedback.

**Further reading**
- [Google engineering practices: code review](https://google.github.io/eng-practices/review/)
