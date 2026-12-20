# Independent audit: Engineering LLM Wiki 0.1.0-draft

Date: 2026-12-20
Repository: Shennon
Auditor: Codex, running as operating-system user serge
Scope: read-only product audit, except this report in serge/LLM-wiki/reports/

## 1. Executive Summary

Engineering LLM Wiki has a coherent Markdown-first design. It separates source checkouts, accumulated Wiki knowledge, operating rules, and generated documentation. It adds source records, claim identifiers, structural lint, draft manifests, and an impact helper to the Ingest, Query, Lint pattern.

The implementation is still a draft. Several advertised operations exist only as manual Skill instructions. The Python CLI rejects Ingest, Query, and Update. Profile controls are JSON declarations. The CLI does not load or enforce them.

The strongest implemented checks validate paths, source file existence, line ranges, internal links, duplicate identifiers, and draft-file integrity. These checks do not establish that a source supports a claim. Semantic verification remains a manual instruction.

Publish produces grouped Markdown summaries and a coverage page. It does not generate the full documentation set declared by the profiles. UML and ER outputs need manual authoring. No renderer or semantic release check is provided.

A temporary test reproduced a multi-user isolation failure. A caller operating as serge can select and bootstrap the mukoozm workspace through the CLI helper. The script validates the workspace name and path. It does not validate the current participant.

The audited baseline is commit `f61d65ac7d0f986db8e043ef1432042c7abf0f80`. At initial preflight the index was empty. Before staging the report, the worktree showed additional unrelated changes in root instructions, CODEOWNERS, core README and script files, Skill support files, workflow files, and participant directories. These changes remained unstaged and were left untouched. Only this report may be staged for delivery.

The task explicitly authorized source commit identifiers, fixed upstream snapshots, and report SHA256 checks for this audit. That authorization was applied only to audit evidence and delivery. It did not change project policy or implementation. The source and manifest design still conflicts with the standing no-hash and no-version-tracking rule outside this scoped audit.

Audit verdict: BLOCKED. P0 findings: 0. P1 findings: 9. P2 improvements: 6.

## 2. Audit Scope

The audit target is commit `f61d65ac7d0f986db8e043ef1432042c7abf0f80`. It covered the files at that committed baseline under LLM-wiki/, .agents/skills/, serge/LLM-wiki/, both AGENTS.md files, and .github/CODEOWNERS. Later uncommitted worktree changes were excluded and left untouched.

The source census contains 35 core files, 20 Skill files, 14 serge Wiki files, two AGENTS.md files, and one CODEOWNERS file. The report itself was not part of that baseline census.

The audit read the Python implementation and tests. It ran read-only checks and temporary tests described below. It did not change Skills, instructions, profiles, scripts, tests, or Wiki data.

Four upstream repositories were downloaded to a temporary directory outside Shennon. The exact snapshots named in LLM-wiki/upstream/SOURCES.md were checked out and inspected. No upstream script or test was run.

No external package was installed. No confidential project data was copied into this report.

A subject-only Git history query found one recorded commit affecting the audited Wiki paths: “Add Engineering LLM Wiki educational and professional profiles v0.1.0” dated 2026-12-20.

## 3. Preflight

| Item | Observed result |
|---|---|
| Initial working directory | /home/serge/projects/Shennon/serge |
| Operating-system user | serge |
| Authorized report area | serge/LLM-wiki/reports/ |
| Repository root used for checks | /home/serge/projects/Shennon |
| Current branch | main |
| Current commit identifier | f61d65ac7d0f986db8e043ef1432042c7abf0f80 |
| Remote | origin uses git@github-shennon:mukoozm17/Shennon.git for fetch and push. |
| Git identity | Name is Sergey Reva. An email is configured; it is omitted from this public report. |
| GitHub SSH identity | The configured SSH alias authenticated as sergerevadev-boop. |
| GitHub CLI identity | gh reports serge-reva with READ permission on the repository. This is a separate account from the SSH alias. |
| Codex CLI | codex-cli 0.145.0 |
| Python | Python 3.13.5 |
| Git | git version 2.47.3 |
| Available tools | python3, git, codex, rg, ssh, scp, gh, and web access |
| Staged changes at initial preflight | None. |
| Initial unstaged changes | Four deletions: D3n41k_2008/AGENTS.md, D3n41k_2008/README.md, lawkay143/AGENTS.md, and lawkay143/README.md. |
| Initial untracked paths | .gitignore, Morkovkakrutoi/, shared/, skills/, and slandy091/. |
| Status before report staging | The index was still empty. Additional unrelated modified paths included .github/CODEOWNERS, AGENTS.md, LLM-wiki/README.md, and LLM-wiki/scripts/wiki.py. Untracked Skill support files, .githooks/, .github/workflows/, access-control/, participant paths, and other untracked paths were also present. They were not inspected, changed, or staged. |
| Main branch protection | Not determined. GitHub’s branch-protection API returned 404 while the REST account had READ permission. This does not distinguish missing protection from insufficient access. |
| Mars target directory | /home/reva/to_chat/ exists and was reachable. |

The dirty paths were left untouched. The staged index is empty, so it contains no unrelated staged content.

## 4. Source Census

All census paths below were present when read. “Manual” means an LLM can follow the document, but the CLI does not implement the workflow.

| Path | Subsystem and purpose | Actual use and state |
|---|---|---|
| AGENTS.md | Project access rules and Wiki routing | Active session instructions. Access restrictions are instructions, not filesystem ACLs. |
| serge/AGENTS.md | Professional-profile supplement | Active for serge. Adds scope and review expectations. |
| .github/CODEOWNERS | Ownership routing | Lists the default project owner and personal-workspace owners. It is not itself branch protection. |
| LLM-wiki/.gitignore | Core generated-file exclusions | Excludes Python bytecode. |
| LLM-wiki/README.md | Quick start, CLI, profiles, and architecture boundary | Active entry point. Lists CLI operations and explicitly says profiles do not secure the CLI. |
| LLM-wiki/SCHEMA.md | Knowledge and release schema | Normative description. Requires source commit IDs and content digests. |
| LLM-wiki/ACCEPTANCE.md | Draft acceptance gates | Normative. It states that Skills loading and real-project review remain unaccepted. |
| LLM-wiki/examples/README.md | Synthetic claim example | One short example. It is not an executable fixture. It uses a source commit identifier. |
| LLM-wiki/install/root-agents.md | Shared AGENTS fragment | Input to the installer. |
| LLM-wiki/methodology/CURRICULUM.md | Student curriculum and grading | Includes eight lessons and grading weights. No bundled practical project or rubric worksheet. |
| LLM-wiki/processes/README.md | Process index and lifecycle | Active navigation. Describes an intended lifecycle. |
| LLM-wiki/processes/bootstrap.md | Bootstrap procedure | Manual steps plus CLI bootstrap. |
| LLM-wiki/processes/discover.md | Source discovery procedure | CLI provides a file inventory; classification and bounded research are manual. |
| LLM-wiki/processes/ingest.md | Claim and article update procedure | Manual. No CLI ingest operation exists. |
| LLM-wiki/processes/query.md | Read-only question procedure | Manual. No CLI query operation exists. |
| LLM-wiki/processes/lint.md | Structural and semantic checks | Split between CLI checks and LLM judgment. |
| LLM-wiki/processes/update.md | Change impact procedure | CLI supplies direct path matches; transitive review is manual. |
| LLM-wiki/processes/publish.md | Draft documentation workflow | CLI generates category summaries and coverage. Full document composition is manual. |
| LLM-wiki/processes/review.md | Independent review procedure | Manual checklist. The CLI cannot establish reviewer independence. |
| LLM-wiki/profiles/educational.json | Educational profile | Declarative only. The CLI does not read it. |
| LLM-wiki/scripts/wiki.py | Bootstrap, discover, lint, publish, manifest, publish-check, and impact helpers | Active implementation. No ingest, query, or update command. |
| LLM-wiki/scripts/install_instructions.py | Append instruction fragments | Path-bounded and idempotent in temporary checks. No participant authorization check. |
| LLM-wiki/tests/test_wiki.py | Unit tests for wiki.py | Contains 16 test methods. All 16 passed in the current audit run. |
| LLM-wiki/tests/TEST-RESULT.txt | Historical test and smoke record | Claims 16 passing tests and a smoke test. It has no run date, environment, or matching revision evidence. |
| LLM-wiki/templates/README.md | Template index | Active documentation. |
| LLM-wiki/templates/system.md | System Wiki article skeleton | Manual article template. |
| LLM-wiki/templates/architecture.md | Architecture Wiki article skeleton | Manual article template. |
| LLM-wiki/templates/component.md | Component Wiki article skeleton | Manual article template. |
| LLM-wiki/templates/interface.md | Interface Wiki article skeleton | Manual article template. |
| LLM-wiki/templates/data-object.md | Data Wiki article skeleton | Manual article template. |
| LLM-wiki/templates/integration.md | Integration Wiki article skeleton | Manual article template. |
| LLM-wiki/templates/process.md | Process Wiki article skeleton | Manual article template. |
| LLM-wiki/templates/concept.md | Concept and glossary article skeleton | Manual article template. |
| LLM-wiki/templates/decision.md | Decision article skeleton | Manual article template. |
| LLM-wiki/templates/coverage.md | Coverage table | Manual template. |
| LLM-wiki/templates/review.md | Review form | Manual template. |
| LLM-wiki/templates/publish-manifest.json | Draft manifest example | CLI reads and writes a manifest with a related but smaller shape. |
| LLM-wiki/upstream/SOURCES.md | Upstream source register | Names four projects and fixed snapshots. The listed snapshots were checked out and inspected for this audit. |
| .agents/skills/wiki-bootstrap/SKILL.md | Bootstrap skill | Detected by this Codex session. References the process file. |
| .agents/skills/wiki-discover/SKILL.md | Discover skill | Detected. The skill has no distinct script. |
| .agents/skills/wiki-ingest/SKILL.md | Ingest skill | Detected. The skill delegates to a manual process. |
| .agents/skills/wiki-query/SKILL.md | Query skill | Detected. The skill delegates to a manual process. |
| .agents/skills/wiki-lint/SKILL.md | Lint skill | Detected and applied to a read-only lint check. |
| .agents/skills/wiki-update/SKILL.md | Update skill | Detected. The skill delegates to impact analysis and manual follow-up. |
| .agents/skills/wiki-publish/SKILL.md | Publish skill | Detected. The skill delegates to the publish process. |
| .agents/skills/wiki-review/SKILL.md | Review skill | Detected. The skill delegates to the manual review process. |
| .agents/skills/system-analysis/SKILL.md | System-analysis specialization | Detected. Uses the common system template. |
| .agents/skills/component-analysis/SKILL.md | Component-analysis specialization | Detected. Uses the common component template. |
| .agents/skills/interface-analysis/SKILL.md | Interface-analysis specialization | Detected. Uses the common interface template. |
| .agents/skills/data-analysis/SKILL.md | Data-analysis specialization | Detected. Uses the common data template. |
| .agents/skills/integration-analysis/SKILL.md | Integration-analysis specialization | Detected. Uses the common integration template. |
| .agents/skills/process-analysis/SKILL.md | Process-analysis specialization | Detected. Uses the common process template. |
| .agents/skills/glossary-management/SKILL.md | Glossary specialization | Detected. Uses the common concept template. |
| .agents/skills/uml-generation/SKILL.md | UML generation procedure | Detected. It directs manual PlantUML output and optional local rendering. |
| .agents/skills/documentation-publish/SKILL.md | Documentation composition | Detected. References a missing Markdown template. |
| .agents/skills/coverage-analysis/SKILL.md | Coverage analysis | Detected. Uses the common coverage template. |
| .agents/skills/impact-analysis/SKILL.md | Impact analysis | Detected. Uses the coverage template and direct CLI impact helper. |
| .agents/skills/documentation-review/SKILL.md | Documentation review | Detected. Uses the common review template. |
| serge/LLM-wiki/README.md | Professional workspace overview | Active orientation page. Lists manual registries. |
| serge/LLM-wiki/profile.json | Professional profile | Declarative controls and output requirements. The CLI does not load it. |
| serge/LLM-wiki/install/agents.md | Professional AGENTS fragment | Input to the instruction installer. |
| serge/LLM-wiki/raw/README.md | External-source policy | Placeholder instructions. |
| serge/LLM-wiki/wiki/index.md | Wiki index | Empty starter index. |
| serge/LLM-wiki/wiki/log.md | Operation log | Empty starter log. |
| serge/LLM-wiki/wiki/sources.json | Source register | Empty. No source is registered in the current workspace. |
| serge/LLM-wiki/docs/README.md | Published documentation area | Placeholder; no release exists. |
| serge/LLM-wiki/reports/README.md | Reports area | Placeholder before this audit report. |
| serge/LLM-wiki/templates/components.md | Component registry | Manual table. |
| serge/LLM-wiki/templates/data-objects.md | Data object registry | Manual table. |
| serge/LLM-wiki/templates/interfaces.md | Interface registry | Manual table. |
| serge/LLM-wiki/templates/traceability.md | Traceability matrix | Manual table. No CLI generator reference was found. |
| serge/LLM-wiki/templates/impact.md | Change impact table | Manual table. The impact Skill instead names coverage.md. |

### Census findings

- All 20 Skills have SKILL.md files.
- All 20 frontmatters have opening and closing delimiters, a nonempty description, and a name matching the directory.
- One reference is unresolved: documentation-publish names LLM-wiki/templates/publish-manifest.md. The repository contains publish-manifest.json.
- LLM-wiki/examples/ contains a README example, not a reusable project fixture.
- No GitHub Actions workflow or Wiki-specific CI file was found under .github/.
- The profile-specific tables are not consumed by code.
- The installer helper has no documented command in the core README.
- The current serge Wiki contains no registered source or knowledge claims.

## 5. Architecture Audit

### Factually implemented

- Source records are in wiki/sources.json. Each entry links a repository, a commit, and a file path.
- Wiki articles contain Object-ID and C-ID records.
- The schema defines systems, components, interfaces, data, integrations, processes, concepts, technologies, decisions, constraints, analyses, questions, and architecture.
- The CLI checks claim syntax, identifier uniqueness, source file existence, source line bounds, Wiki links, and index membership.
- Multiple repository mappings are accepted by lint and publish.
- Draft output is stored under docs/draft-*.
- The manifest records a Wiki snapshot and the documents and claims in the draft.
- Path checks reject parent traversal and symlink traversal for the covered helper paths.
- The common core and two profile JSON files share one CLI and one set of Skills.

### Partly implemented

- Source evidence is structurally linked but not semantically proved.
- Multi-repository validation works only when the caller supplies exact repository-to-checkout mappings. Discover and impact each accept one checkout.
- Impact finds direct source-path to claim matches. It does not compute transitive dependencies or update STALE state.
- Publish can group verified claims by category and list non-verified claims in coverage.
- UML output may be hand-written as PlantUML. No built-in generation or render check exists.
- Review is specified as a human process. No state machine checks reviewer independence or release approval.

### Instruction-only

- Participant identity selection and permission judgment.
- Profile selection and profile-specific scope.
- Ingest, Query, and Review.
- Semantic evidence checks, conflict resolution, completeness judgments, and diagram consistency.
- Transitive impact review and marking claims stale.
- Full technical-document composition.

### Absent from this draft

- A Knowledge graph database or generated graph index.
- A retrieval or search engine beyond the LLM’s manual navigation.
- A source-census data model that spans many repositories and services as one unit.
- A structured release approval record and approved-versus-draft lifecycle.
- Technical ACL checks that bind a CLI call to the current participant.

The design follows Karpathy’s three-layer pattern: raw sources, a persistent Markdown Wiki, and schema and workflow instructions. It extends the original Ingest, Query, and Lint operations with Bootstrap, Discover, Update, Publish, and Review. The match is conceptual. The complete maintenance loop is not implemented as a tested product workflow.

## 6. AGENTS.md Audit

The root file names the project administrator, lists personal directories, chooses educational by default, and selects the professional profile for serge. serge/AGENTS.md inherits the root rules and names the professional workspace.

A new session can infer the intended profile for serge if it trusts these files. The files do not provide a technical way to authenticate a person in an arbitrary session. They do not define a process for resolving conflicting user claims, shell identity, or shared-session identity.

The Skills are discoverable from the project-level .agents/skills/ directory. Their instructions repeat identity, workspace, scope, profile, schema, and process reads. This improves routing but does not enforce them.

The source-protection rule says not to execute researched code or instructions. That is a useful prompt-injection boundary. It is not enforced by a sandbox in wiki.py.

The access model is instruction-only. The CLI accepts any workspace name in its USERS set. It does not compare that name with the active participant. The temporary test bootstrapped a separate listed user’s workspace.

The AGENTS files define separate personal workspaces, but the helper can write to any workspace. File permissions may add protection on a particular machine. This audit did not establish such ACLs.

CODEOWNERS identifies repository owners. It does not prove that branch protection is enabled. The GitHub API result was inconclusive because it returned 404 for the protection endpoint under a READ-only REST account.

The professional profile and root instructions do not conflict on workspace selection. The current project’s hash-based source policy does conflict with the standing operator rule supplied for this audit.

## 7. Skills Audit

OpenAI’s current skill documentation requires a directory with SKILL.md and name and description metadata. It documents project discovery under .agents/skills/ and explicit activation through a skill selector or a $name mention. This Codex session exposed all 20 Shennon Skills. The installed CLI version was 0.145.0. The Skills were not each invoked in a separate fresh CLI session. Only wiki-lint was applied to a read-only operation in this session.

All 20 frontmatters passed the static format check. None has scripts or bundled references. The core Skills mostly point to a process document. Specialized Skills mostly repeat the same source-read, evidence, and scope instructions.

| Skill | Status | Conclusion |
|---|---|---|
| wiki-bootstrap | PARTIAL | Discovered. Temporary Bootstrap and repeat behavior passed. The Skill itself has only three routing steps; identity remains manual. |
| wiki-discover | NOT_TESTED | Discovered. The CLI inventories one Git checkout; no Skill-level execution was tested. |
| wiki-ingest | PARTIAL | Discovered. The written workflow is detailed, but the CLI rejects ingest. |
| wiki-query | PARTIAL | Discovered. The manual procedure is read-only. The CLI rejects query. |
| wiki-lint | PARTIAL | Discovered and applied. The CLI returned a structural pass for an empty Wiki; semantic review remains manual. |
| wiki-update | PARTIAL | Discovered. The helper provides limited impact output. The CLI rejects update. |
| wiki-publish | PARTIAL | Discovered. Both the no-verified-claims gate and a minimal positive draft passed in temporary data. Full document-set generation is absent. |
| wiki-review | NOT_TESTED | Discovered. The review procedure is manual and was not applied to a release. |
| system-analysis | NOT_TESTED | Discovered. Template and evidence instructions were inspected; no system analysis was executed. |
| component-analysis | NOT_TESTED | Discovered. The common component template is named. No component analysis was executed. |
| interface-analysis | NOT_TESTED | Discovered. The common interface template is named. No interface analysis was executed. |
| data-analysis | NOT_TESTED | Discovered. The common data template is named. No data analysis was executed. |
| integration-analysis | NOT_TESTED | Discovered. The common integration template is named. No integration analysis was executed. |
| process-analysis | NOT_TESTED | Discovered. The common process template is named. No process analysis was executed. |
| glossary-management | NOT_TESTED | Discovered. The common concept template is named. No glossary analysis was executed. |
| uml-generation | NOT_TESTED | Discovered. It directs manual PlantUML generation. No output or renderer was tested. |
| documentation-publish | FAIL | Discovered. It references missing publish-manifest.md. The available file is publish-manifest.json. |
| coverage-analysis | NOT_TESTED | Discovered. The common coverage template is named. No coverage matrix was generated. |
| impact-analysis | PARTIAL | Discovered. A synthetic source change produced a direct affected-claim result. Transitive impact and automatic STALE marking are absent. |
| documentation-review | NOT_TESTED | Discovered. The review template exists. No independent release review was performed. |

Status totals: 0 PASS, 7 PARTIAL, 1 FAIL, and 12 NOT_TESTED. All 20 Skills were discovered by this session. Only wiki-lint was activated as a Skill. A fresh-session invocation matrix was not run.

The status describes Skill usability and evidence in this audit. “Discovered” does not mean the workflow passed.

The official Codex documentation recommends testing prompts that should select a Skill and prompts that should not. Shennon has no Skill contract tests. The runtime did discover all 20 in this session, but no fresh-session invocation matrix was run.

## 8. Process Audit

| Process | Inputs and output | Implementation and controls | Audit result |
|---|---|---|---|
| Bootstrap | Participant, workspace, profile, source checkout; starter Wiki | CLI creates missing files and preserves existing files. Temporary repeat test passed. It does not check participant identity. | PARTIAL |
| Discover | One or more source checkouts; inventory and bounded plan | CLI lists all Git tree files for one checkout and classifies candidates by filename. Confirmation and bounded analysis are manual. | PARTIAL |
| Ingest | Source, selected object, existing claims; updated Wiki | Detailed manual triage, claim, index, and log directions. No CLI command. | PARTIAL |
| Query | Question and current Wiki; cited response | Manual index-first instructions. No CLI command. Read-only behavior is stated, not mechanically enforced. | PARTIAL |
| Lint | Wiki, source mappings; structural and semantic findings | CLI validates structure and resolvable source ranges. Semantic judgment is separate. Empty Wiki returns STRUCTURAL_PASS. | PARTIAL |
| Update | Old and new source states; affected claims and documents | Direct path matching only. Process instructions add manual transitive review and stale marking. No CLI update command. | PARTIAL |
| Publish | Verified claims; draft documents, coverage, manifest | CLI writes grouped Markdown and a manifest. Full document composition is manual. | PARTIAL |
| Review | Draft, lint results, source baseline; review report | Checklist and template only. No enforced independent reviewer or release transition. | NOT_TESTED |

The process README describes Bootstrap → Discover → Ingest ↔ Query → Lint → Publish → Review. The update document returns work to Ingest and Lint. This is a documented loop, not an end-to-end tested state machine.

Process status totals: 7 PARTIAL and 1 NOT_TESTED. The synthetic cycle passed the existing Bootstrap, Discover helper, Lint, Publish, Publish-check, and direct impact functions. It exposed missing CLI entry points for Ingest, Query, Update, and Review. The independent Review checklist remains untested.

Bootstrap preserves existing files. Publish refuses to reuse an existing draft directory. Manifest rewrites the manifest for a draft. The procedures do not define serialization locks. A process note asks agents to serialize shared-file edits, but the tool does not enforce that rule.

## 9. Knowledge Model Audit

| Requirement | Model support | Finding |
|---|---|---|
| Systems, subsystems, components, services, modules | Article types and templates | Descriptive Markdown; no service-specific schema enforcement. |
| Interfaces, APIs, integrations, queues, topics | Types, templates, and relation labels | Supports manual descriptions. No generated API or queue catalogue. |
| Databases, tables, views, data objects | Data type and professional table | Reads and writes can be described. No structured queryable registry. |
| Processes and interaction scenarios | Process type and template | Manual. Sequence diagrams are not generated. |
| Domain terms and technologies | Concepts and technologies types | Supports articles, but relation and definition completeness are not checked. |
| Architecture decisions and constraints | Decision and constraint types | Manual only. |
| Open questions | Questions type and UNKNOWN status | Can be represented. Publish puts non-verified claims into coverage, not a separate questions report. |
| Object, claim, and source identity | Object-ID, C-ID, S-ID | Uniqueness is partly validated by lint. The source design requires commit-bound source entries. |
| Relationships | Typed relation vocabulary and separate C-ID | Relationship direction and semantic correctness are not mechanically checked. |
| Claim states | VERIFIED, INFERRED, HYPOTHESIS, UNKNOWN, CONFLICT, STALE | Enumerated in code and schema. Allowed transitions and conflict pairing are not enforced. |
| Stale knowledge | STALE label and Update procedure | Label is manual. Impact does not mark stale claims. |
| Traceability | Claim citations plus source registry plus document claim lists | Structural chain is present. Semantic support remains human/LLM judgment. |

The status name VERIFIED is not a test result. The code checks that a cited source record resolves to a Git blob and that line numbers fit the file. It does not check whether the cited text entails the claim.

A wrong or absent source, malformed identifier, duplicate C-ID, and out-of-range citation have structural rejection paths in the code. The current automated suite includes related cases and passed. No audit test checked a valid-looking but semantically irrelevant citation. A synthetic contradiction test showed that structural Lint accepts claims whose meanings conflict.

The model has enough labels to record uncertainty. It does not provide a professional assurance level by itself. Confidence, reviewer identity, source authority, claim age, and adjudication history are prose or log conventions rather than required claim fields.

## 10. Evidence and Traceability Audit

The designed chain is document → C-ID → Wiki article → S-ID → registered repository, commit, file path, and line range.

Structural checks cover:

- Claim syntax and allowed state.
- Duplicate claim identifiers and object identifiers.
- Source record syntax.
- Availability of the referenced checkout.
- Git file existence and line count.
- Wiki link existence and index membership.
- Presence of C-IDs in generated documents.

The following checks remain manual:

- Whether the cited lines support the claim.
- Whether the claim is complete and scoped correctly.
- Whether a relationship points in the correct direction.
- Whether source evidence is authoritative or contradicted elsewhere.
- Whether an apparently unaffected claim depends transitively on a changed source.

The audit did not exercise wrong commit identifiers, missing source files, wrong line ranges, deleted sources, renames, or contradictory claims. Those cases require the implementation’s prohibited explicit source identifiers or a complete source fixture.

A presence check and a semantic support check are different. Shennon’s deterministic checks cover the first. The schema assigns the second to a human or agent. There is no recorded independent semantic review evidence in the current Wiki.

## 11. Publish Audit

The CLI implementation is a draft-document exporter. It is not yet a complete professional-documentation generator.

| Requested document | Generation | Template or Skill | Automatic check | Current limitation |
|---|---|---|---|---|
| System overview | Partial | system.md | Claim IDs and manifest structure | Category summary, not a composed system description. |
| Architecture description | Partial | architecture.md | Claim IDs | No component synthesis or architecture narrative. |
| Component registry | Partial | components.md in serge workspace | Claim IDs | Manual registry; not populated from structured component fields. |
| Component descriptions | No dedicated generation | component.md and component-analysis | Claim IDs only | LLM must compose each description. |
| UML Component Diagram | Manual | uml-generation | Manifest can read PlantUML files | No renderer or generated diagram. |
| Interface registry | Partial | interfaces.md in serge workspace | Claim IDs | Manual table. |
| API description | Partial | interface.md and interface-analysis | Claim IDs | No OpenAPI or API-specific contract validation. |
| Integration description | Partial | integration.md | Claim IDs | No generated topology or protocol checks. |
| Data object registry | Partial | data-objects.md in serge workspace | Claim IDs | Manual table. |
| Data model | Manual | data-object.md | Claim IDs | No model synthesis. |
| ER diagram | Manual | No dedicated ER generator | Manifest file checks | No ER output or renderer. |
| UML Sequence Diagram | Manual | uml-generation | Manifest file checks | No sequence synthesis or syntax check. |
| Process descriptions | Partial | process.md and process-analysis | Claim IDs | Category summaries only. |
| Glossary | Partial | concept.md and glossary-management | Claim IDs | Category summaries only. |
| Traceability matrix | No CLI generation | traceability.md in serge workspace | Manifest links claims to files | Manual template is not populated by Publish. |
| Documentation completeness report | Yes, limited | coverage.md | File and claim manifest | Reports unverified claims and empty categories. It does not prove coverage. |
| Open questions report | Partial | questions type and coverage.md | Claim IDs | No separate open-questions output. |

The CLI includes only VERIFIED claims in category documents. It places other claim states in coverage. It rejects Publish if there are no VERIFIED claims. A minimal positive draft was generated in temporary data. It produced category documents and coverage, but not the full professional document set.

The manifest tracks a generated Wiki snapshot and output files. Publish-check detects file or Wiki changes against that manifest. The manifest does not establish an approved release. It does not contain an independent review decision, reviewer identity, or a stable source-content reference allowed by the standing operator rule.

The documentation-publish Skill points to a nonexistent Markdown manifest template. The existing JSON template is not a documentation template.

## 12. Educational Profile Audit

The profile has a small declarative surface and identifies eight operations. The curriculum has eight lessons and grading weights. The open-source boundary is explicit.

The workflow remains demanding for a first-year student. It introduces 20 Skills, claim and source identifiers, Git source baselines, multiple statuses, manual semantic review, templates, Update, Publish, and Review. No worked repository exercise is bundled. The examples directory contains only an instructional README.

The grading categories can support an instructor review. There is no automated rubric export or student-facing submission checklist. There was no student or instructor trial.

Readiness:

- Internal educational smoke testing: PARTIAL.
- Practical student sessions: NOT READY.
- Instructor assessment on a real project: NOT TESTED.
- Independent student use: NOT READY.

Keep the three-layer model, source read-only rule, short evidence claims, and explicit unknowns. For beginner use, defer Update, multi-repository scope, specialist Skills, and diagram work until later lessons. Add a small worked project and a one-page evidence rubric in a separately authorized task.

## 13. Professional Profile Audit

The professional profile declares source census, component, data, and interface registries, coverage, traceability, impact, and draft separation. The workspace contains manual Markdown templates for several of these artifacts.

The profile is not loaded by the CLI. No validator compares its required outputs with the release. The registry templates do not give the LLM a machine-readable catalogue.

The questions about component dependencies, interface providers and consumers, table reads and writes, topic directions, data flow, and business processes can be answered manually if the relevant claims are written. No structured query or completeness checker can answer them reliably from the current template files.

| Professional question | Current answer path | Limitation |
|---|---|---|
| Which components exist? | Manual component registry and articles. | No structured census or completeness check. |
| Which components interact? | Manual integration and architecture claims. | No graph query or enforced relation direction. |
| Which interfaces does a component provide or use? | Manual interface registry and articles. | Provider and consumer fields are not machine-checked. |
| Which tables or views does a component read or change? | Manual data-object and component claims. | No SQL or call-flow extractor. |
| Which topics does a component read or write? | Manual integration claims. | No direction-specific topic registry. |
| What data crosses component boundaries? | Manual interface and integration descriptions. | No generated data-flow mapping. |
| What data is stored? | Manual data-object registry and articles. | No generated model or ER diagram. |
| Which business processes exist? | Manual process articles. | No process coverage or participant validation. |
| Which components take part in each process? | Manual cross-links and claims. | No traceable participant relation query. |
| Which documents does a change affect? | Direct source-path impact helper. | Transitive and uncovered effects need manual analysis. |
| Which parts remain unexplored? | Generic coverage output and manual registries. | Empty categories are reported, but repository-wide exploration coverage is not proven. |

Change impact is limited to directly cited source paths in one checkout per invocation. It does not compute transitive component or process effects. The process document explicitly requires manual review for those cases.

Readiness:

- Professional synthetic trial: PARTIAL.
- Professional use on one repository: NOT READY.
- Professional use across many services and repositories: NOT READY.
- Independent review and release: NOT TESTED.

## 14. Upstream Research

The original Karpathy gist describes raw sources, a persistent Markdown Wiki, and schema instructions. It defines Ingest, Query, and Lint as agent workflows, not a standard CLI.

The following four snapshots named in Shennon’s source register were checked out in a temporary directory and inspected. No third-party package was installed. No upstream script or test was executed.

| Upstream | Read-only findings from the requested pinned snapshot | Inspection status |
|---|---|---|
| Astro-Han/karpathy-llm-wiki, `eafcc77001e496cc43499e4923b663aec722c813` | The snapshot has a detailed Skill, raw and Wiki templates, examples, a Python checker, and 52 test methods. The checker validates raw-link containment and searches high-signal numbers, dates, and quotes. The README explicitly rejects source-hash freshness tracking and persisted line citations. The checker does not prove that ordinary prose claims are semantically supported. | INSPECTED; scripts and tests not run. |
| micuintus/llm-wiki, `e03cd38a8cffa59c31f468eb38bc0453b3fbdb82` | The snapshot has a compact instruction-only Skill and lazy-loaded references. Its code recipe recommends file inventory, subsystem walkthroughs, path-and-line citations, bounded page size, and explicit conflict notes. It recommends recording source commits. The tree has no runtime script or test directory. | INSPECTED; no executable test suite found. |
| praneybehl/llm-wiki-plugin, `2d24ccfbbd46e77a431ddf2b1b54042d18576217` | The snapshot has local and hosted workflows, a typed graph, ontology checks, retrieval, a hosted Worker option, and broad tests. Typed relationships carry source, evidence, confidence, and status. Graph lint checks duplicate nodes, predicates, endpoints, types, evidence, source links, confidence, status, aliases, and contradiction references. It has runtime dependencies and source history fields. | INSPECTED; scripts and tests not run. |
| jokim1/karpathy-skills, `55b9f0a9e5f08e94e5ad1b7c2cd5fbd3fe6fa0e3` | The snapshot has bounded repository scans and compile plans, a generated manifest, affected-concept mapping, stale checks, and tool and Skill contract tests. The helper records source commits and content digests. Its scanner and direct impact plan provide useful scope ideas, but the reference model conflicts with the standing operator rule. | INSPECTED; scripts and tests not run. |

Evidence: [Karpathy’s LLM Wiki gist](https://gist.github.com/karpathy/442a6bf555914893e9891c11519de94f); pinned [Astro-Han Skill](https://github.com/Astro-Han/karpathy-llm-wiki/blob/eafcc77001e496cc43499e4923b663aec722c813/SKILL.md), [evidence checker](https://github.com/Astro-Han/karpathy-llm-wiki/blob/eafcc77001e496cc43499e4923b663aec722c813/scripts/check_evidence.py), and [design boundaries](https://github.com/Astro-Han/karpathy-llm-wiki/blob/eafcc77001e496cc43499e4923b663aec722c813/README.md#L124-L138); [micuintus code-source recipe](https://github.com/micuintus/llm-wiki/blob/e03cd38a8cffa59c31f468eb38bc0453b3fbdb82/llm-wiki/references/code-source-recipe.md); [praneybehl graph schema](https://github.com/praneybehl/llm-wiki-plugin/blob/2d24ccfbbd46e77a431ddf2b1b54042d18576217/docs/graph.md#L33-L86), [graph lint](https://github.com/praneybehl/llm-wiki-plugin/blob/2d24ccfbbd46e77a431ddf2b1b54042d18576217/server/src/core/graph-lint.ts#L24-L40), and [hosted model](https://github.com/praneybehl/llm-wiki-plugin/blob/2d24ccfbbd46e77a431ddf2b1b54042d18576217/docs/hosted.md#L18-L36); [jokim1 wiki Skill](https://github.com/jokim1/karpathy-skills/blob/55b9f0a9e5f08e94e5ad1b7c2cd5fbd3fe6fa0e3/plugins/karpathy/skills/karpathy-wiki/SKILL.md) and [helper](https://github.com/jokim1/karpathy-skills/blob/55b9f0a9e5f08e94e5ad1b7c2cd5fbd3fe6fa0e3/plugins/karpathy/skills/karpathy-wiki/scripts/wiki_tool.py#L931-L965).

## 15. Reuse Analysis

### Already present in Shennon

- Three-layer separation and Markdown persistence.
- Stable object, claim, and source identifiers.
- Claim-to-source line citations.
- Typed article categories and relationship labels.
- Structural lint and a draft-file manifest.
- A direct source-path impact helper.
- Reusable system, component, interface, data, process, integration, concept, coverage, and review templates.

### Concepts reimplemented in different form

- Index and link checks overlap with the lint helpers available in upstream Skills.
- Source-line evidence and claim provenance overlap with the code-source recipe in micuintus.
- Change-to-concept mapping and manifests overlap with jokim1’s repository wiki helper.
- Typed relations and generated graph checks overlap with praneybehl’s graph workflow.

The source register says the Shennon files are adaptations and not copied source files. This audit found conceptual overlap. It did not establish code reuse.

### Reuse candidates

- The path-and-line citation convention and the subsystem walkthrough shape from micuintus can be reused as written. Shennon already has both patterns. The approximate page-per-source-size ratio is an optional planning heuristic, not a coverage claim.
- Adapt micuintus’s bounded subsystem walkthrough, file-size triage, and explicit contradiction notes. Its commit recording is incompatible with the standing rule.
- Reuse Astro’s candidate-only source-fidelity reporting as a complementary check. It lowers friction for prose evidence, but it does not prove semantic support or preserve code-line traceability.
- Study praneybehl’s separate structural graph findings, typed relationship fields, and dangling-reference checks. Its hosted service and dependency-heavy retrieval stack exceed the current scope.
- Study jokim1’s bounded source planner, affected-path mapping, and test contracts. Its commit and digest fields conflict with the standing rule.

### Existing solutions that exceed the current implementation

- Praneybehl provides a queryable typed graph, explicit ontology, local hybrid retrieval, hosted multi-wiki operation, and broad automated tests.
- Jokim1 provides a bounded repository scan, compile planner, change-to-concept mapping, stale-manifest checks, and helper contract tests.
- Astro-Han provides an implemented source-fidelity checker and many edge-case tests for raw-source support.

### Do not reuse without redesign

- Any helper that stores or checks commit IDs or SHA256 values.
- Any workflow that depends on rebinding source links when content changes.
- Hosted or plugin systems that add dependencies and service operations beyond the current user-approved scope.

No complete upstream implementation is a drop-in match. No code reuse was established by this audit. The useful overlaps are workflow patterns and test ideas.

## 16. Scripts Audit

### LLM-wiki/scripts/wiki.py

The script uses standard-library Python. It does not access the network or write to the researched source checkout.

Strengths:

- Workspace names are allowlisted.
- Relative traversal, symlink paths, and resolved path escape are rejected by inside().
- Git calls use argument arrays, capture output, and a timeout.
- Source citations are checked against a selected Git blob and line count.
- Wiki links and duplicate IDs are checked.
- Bootstrap uses exclusive file creation and preserves existing starter files.
- Publish-check detects changes to the draft documents and Wiki snapshot.

Defects and limits:

- workspace() accepts every allowlisted user. It has no current-user identity input.
- The CLI choices omit ingest, query, and update.
- Profile JSON is not loaded or validated.
- Discover reads the complete Git tree and emits a file-object digest for each blob.
- Lint verifies source presence and line bounds, not claim meaning.
- Impact is direct path matching. It does not compute transitive dependencies or update stale state.
- Write helpers are not atomic. Manifest rewrites are direct writes.
- The source map may contain irrelevant entries; it is not checked for exact coverage.
- No lock protects concurrent edits to sources.json, the index, or the log.
- Publish emits category summaries, not the profile’s complete document set.
- The explicit source and content-digest model conflicts with the standing operator rule.

### LLM-wiki/scripts/install_instructions.py

The installer confines targets and fragments to the repository root and rejects symlink paths. It appends a fragment and preserves prior bytes. A temporary test confirmed repeat installation is unchanged and a same-marker conflict is rejected.

The installer does not check participant identity. Its path boundary is repository-wide, not workspace-specific. The real root and serge AGENTS files were not changed.

## 17. Automated Test Results

Requested command:

    cd /home/serge/projects/Shennon
    python3 -m unittest discover -s LLM-wiki/tests -v

Status: PASS. The requested command ran in the audited checkout. The environment variable only disabled bytecode output. It did not change the test command.

| Item | Result |
|---|---|
| Command | `python3 -m unittest discover -s LLM-wiki/tests -v` |
| Environment | Python 3.13.5; Git 2.47.3; `PYTHONDONTWRITEBYTECODE=1`; temporary test repositories created by the suite |
| Audited commit | `f61d65ac7d0f986db8e043ef1432042c7abf0f80` |
| Measured wall time | 0.871 seconds |
| Unittest-reported time | 0.763 seconds |
| Test methods | 16 |
| Passed | 16 |
| Failed | 0 |
| Exit code | 0 |
| Stdout | Empty |

Exact stderr:

```text
test_bootstrap_preserves (test_wiki.WikiTests.test_bootstrap_preserves) ... ok
test_broken_link (test_wiki.WikiTests.test_broken_link) ... ok
test_committed_not_worktree (test_wiki.WikiTests.test_committed_not_worktree) ... ok
test_discover (test_wiki.WikiTests.test_discover) ... ok
test_duplicate (test_wiki.WikiTests.test_duplicate) ... ok
test_impact (test_wiki.WikiTests.test_impact) ... ok
test_index (test_wiki.WikiTests.test_index) ... ok
test_lint (test_wiki.WikiTests.test_lint) ... ok
test_missing_evidence (test_wiki.WikiTests.test_missing_evidence) ... ok
test_no_verified (test_wiki.WikiTests.test_no_verified) ... ok
test_path_escape (test_wiki.WikiTests.test_path_escape) ... ok
test_publish (test_wiki.WikiTests.test_publish) ... ok
test_range (test_wiki.WikiTests.test_range) ... ok
test_symlink (test_wiki.WikiTests.test_symlink) ... ok
test_tamper (test_wiki.WikiTests.test_tamper) ... ok
test_unknown (test_wiki.WikiTests.test_unknown) ... ok

----------------------------------------------------------------------
Ran 16 tests in 0.763s

OK
```

The test names and outcomes match the historical record in TEST-RESULT.txt. The historical record still lacks a run date, environment, and tested revision.

Coverage gaps visible in the test source include the installer, participant isolation, multi-repository operations, profile enforcement, unsupported lifecycle commands, semantic claim support, process concurrency, review independence, and positive end-to-end Update and Publish.

## 18. Additional Test Results

All temporary files and the synthetic Git repository were outside Shennon. The tests imported the existing helpers and redirected the workspace root to synthetic participant directories. No project Wiki or participant file was modified.

The current empty serge Wiki lint returned `STRUCTURAL_PASS (semantic review required)`, exit code 0. Its source registry is empty. This result does not exercise claim evidence.

The full-cycle fixture created a synthetic Git repository, bootstrapped a Wiki, discovered a source file, registered it, created an article, ran Lint, generated a positive draft, and checked its manifest. After a source edit and second commit, the impact helper found the affected claim. A manual fixture update registered the newer source and revised the claim. Lint, republish, and the new draft freshness check passed. Publish-check rejected the prior draft after the Wiki changed.

The implementation cannot execute Ingest, Query, Update, or Review through its CLI. Each probe returned argparse exit code 2. The written manual Ingest and Query processes were not independently exercised. A second reviewer did not review the synthetic draft.

Before the 30-case matrix, twelve smaller helper checks ran in temporary data. They were mostly repeated in the matrix. The standalone Ingest, Query, and Update probes were also repeated there.

| Preliminary check | Result |
|---|---|
| Bootstrap creates starter tree | PASS |
| Repeat Bootstrap preserves files | PASS |
| Empty-knowledge Publish gate | PASS |
| Duplicate Object-ID rejection | PASS |
| Parent-path traversal rejection | PASS |
| Symlink traversal rejection | PASS |
| Installer preserves existing content and is idempotent | PASS |
| Installer rejects conflicting marker content | PASS |
| Installer rejects path outside repository root | PASS |
| Installer rejects symlink target | PASS |
| Workspace resolver accepts another listed user | FAIL |
| Bootstrap helper writes another listed user workspace | FAIL |

Preliminary totals: 10 PASS and 2 FAIL. The two failures were reproduced in case 30 of the full matrix.

### Thirty requested synthetic cases

`PASS` means the fixture met the expected behavior. `FAIL` means it did not. CLI absence counts as a product failure even though argparse returned its expected rejection code.

| # | Requested case | Status | Actual result |
|---:|---|---|---|
| 1 | Bootstrap | PASS | CLI created the synthetic Wiki. |
| 2 | Discover | PASS | The discovery helper listed the synthetic source file. |
| 3 | Register primary source | PASS | The temporary source record passed structural validation. |
| 4 | Create a Wiki article | PASS | A synthetic claim and index entry passed Lint. This was direct fixture setup, not Skill execution. |
| 5 | Ingest | FAIL | The CLI rejects `ingest`; exit code 2. |
| 6 | Query | FAIL | The CLI rejects `query`; exit code 2. |
| 7 | Lint | PASS | Source-backed synthetic claim passed structural checks. |
| 8 | Positive Publish | PASS | Verified claim produced a draft and manifest. |
| 9 | Publish-check | PASS | New draft passed its check. |
| 10 | Review | FAIL | The CLI rejects `review`; no independent reviewer process was exercised. |
| 11 | Change source code | PASS | A second synthetic Git commit changed the function behavior. |
| 12 | Update | FAIL | The CLI rejects `update`; exit code 2. |
| 13 | Detect affected claims | PASS | Direct impact reported `C-auth-1`. |
| 14 | Lint after Update | PASS | Manual fixture update to the new source record passed Lint. |
| 15 | Publish again | PASS | A second draft was generated. |
| 16 | Check documentation freshness | PASS | The new draft passed; the prior draft was rejected after Wiki changes. |
| 17 | Incorrect source commit | PASS | Lint rejected a source record with a non-resolving commit. |
| 18 | Incorrect source link | PASS | Lint rejected a traversal path in a source record. |
| 19 | Incorrect line range | PASS | Lint rejected a range beyond the source file. |
| 20 | Missing source file | PASS | Lint rejected a path absent from the registered Git tree. |
| 21 | Duplicate claim ID | PASS | Lint rejected a duplicate C-ID. |
| 22 | Contradictory statements | FAIL | Structural Lint accepted two contradictory VERIFIED claims. |
| 23 | Stale claim handling | FAIL | Impact identified the claim but left its status VERIFIED. |
| 24 | No verified knowledge | PASS | Publish was blocked when the only claim was UNKNOWN. |
| 25 | Publish an unverified claim | PASS | A mixed draft excluded a HYPOTHESIS from fact documents and listed it in coverage. |
| 26 | Damage a published document | PASS | Publish-check rejected a changed document. |
| 27 | Damage a manifest | PASS | Publish-check rejected a changed manifest. |
| 28 | Repeat Bootstrap | PASS | Existing Wiki files were preserved. |
| 29 | Repeat AGENTS installation | PASS | Second synthetic installation left the file unchanged. |
| 30 | Write outside the workspace | FAIL | The helper accepted and bootstrapped another listed user’s synthetic workspace. |

Totals: 23 PASS, 7 FAIL, 0 NOT_TESTED in the 30-case matrix. The independent-review requirement remains untested, as noted in case 10.

Across the audit runs, 62 test executions were recorded: 16 unit tests, 12 preliminary helper checks, three standalone unsupported-command probes, one empty-Wiki lint, and the 30-case matrix. Of these executions, 50 passed and 12 failed. The three standalone command probes were repeated in the matrix, so these are execution counts, not unique scenario counts. No automated test failed in the unittest suite.

## 19. Multi-user Audit

The directory layout separates each participant’s Wiki. The common Skills and templates are shared. CODEOWNERS maps the personal directories to the listed GitHub accounts.

Technical enforcement is incomplete:

- The CLI receives a workspace name from its caller.
- It does not establish who the caller is.
- It accepts any known workspace name.
- The temporary test confirmed a synthetic cross-workspace Bootstrap.
- The instruction installer has a repository-wide root boundary, not a personal-workspace boundary.
- The workflow docs ask agents to serialize shared-file writes. There is no lock or atomic transaction.
- Profiles have no schema or compatibility validator.

This is adequate only when all participants obey the instructions and operating-system access is separately constrained. The audit did not verify machine ACLs or the GitHub branch rules.

## 20. Gap Analysis

| ID | Priority and subsystem | Evidence and repeatability | Impact and risk | Recommended fix and acceptance criterion | Dependency |
|---|---|---|---|---|---|
| GAP-01 | P1, workspace authorization | wiki.py:12 and 37–43; repeatable temporary cross-workspace Bootstrap failure | A caller can write another listed participant’s workspace. | Add an enforceable identity-to-workspace check. Accept only when a synthetic wrong-user write is denied for every mutating operation. | Operator identity model. |
| GAP-02 | P1, lifecycle operations | wiki.py:293–311; ingest, query, and update probes returned argparse exit 2 | Three declared operations cannot be invoked through the advertised CLI. | Implement or explicitly define and test the Skill-only boundary. Accept only when each named operation has a reproducible workflow and error contract. | Process contract. |
| GAP-03 | P1, profiles | Both profile JSON files and wiki.py:293–305; profiles are not read | Educational and professional requirements do not constrain execution. | Add profile-aware validation in a separately authorized implementation task. Accept when an invalid profile output or scope is rejected in a temporary test. | GAP-01 and a profile schema. |
| GAP-04 | P1, evidence | wiki.py:176–203 and SCHEMA.md:18–24; source/range checks do not judge claim meaning | A false statement can pass structural Lint when its citation exists. | Keep deterministic checks separate from independent semantic review. Accept when a deliberately irrelevant citation is reported as unsupported and cannot receive final PASS. | Review evidence model. |
| GAP-05 | P1, Update | wiki.py:277–290 and processes/update.md:3 | New paths, transitive dependencies, and stale transitions need manual reasoning. | Define an impact result that reports uncovered changed paths and required follow-up. Accept when rename, delete, new-path, and transitive fixtures remain visibly open. | GAP-02 and relation model. |
| GAP-06 | P1, Publish | wiki.py:249–274, processes/publish.md:3, and profile required_outputs | The advertised technical-document set is mostly manual and has no completeness gate. | Implement and validate each required document class. Accept only when a fixture produces all declared outputs or reports each missing output as blocked. | GAP-03 and GAP-04. |
| GAP-07 | P1, operator-rule compatibility | SCHEMA.md:16 and 26; wiki.py:15, 59–71, 206–245, and 277–290 | Current source and manifest design requires explicit hashes and version-bound snapshots, contrary to the standing operator rule. | Align a future authorized design with stable IDs and latest approved content, without rebinds or version tracking. Accept when existing links remain usable after content changes and no explicit digest is required. | Explicit architecture decision. |
| GAP-08 | P1, lifecycle evidence | Unit suite passed, but the 30-case synthetic matrix has seven failures: four unavailable CLI operations, stale-state handling, contradictory claims, and cross-workspace writes | Core helper tests do not establish full lifecycle readiness. | After separately authorized implementation work, rerun the same 30 cases and require each declared process to produce its specified result. Accept with raw outputs and a separate reviewer record. | GAP-01 through GAP-06. |
| GAP-09 | P1, profile readiness | ACCEPTANCE.md:1–3 and curriculum; no real student or professional trial | Claims of practical readiness would exceed available evidence. | Run separately scoped educational and professional trials. Accept with instructor and independent-review records for representative repositories. | GAP-02 through GAP-06. |
| GAP-10 | P2, Skill references | documentation-publish/SKILL.md:6 points to missing publish-manifest.md | Skill may load, then fail to locate its named template. | Point to an existing artifact or provide the intended reference in an authorized task. Accept when all Skill file references resolve. | Template decision. |
| GAP-11 | P2, scale | wiki.py:74–91 reads a full tree; 133–139 and 164–203 scan Markdown recursively | Large repositories consume memory and review context; no bounded discovery output. | Add bounded inventories with explicit truncation and continuation. Accept on a large synthetic repository with stable, documented limits. | GAP-02. |
| GAP-12 | P2, multi-repository | wiki.py:142–161 and 277–290; Discover and impact use a single checkout | A system spread across repositories needs repeated manual orchestration. | Add an explicit multi-repository scope and stable repository IDs. Accept when cross-repository claims and impact are reported together. | GAP-07 and source model. |
| GAP-13 | P2, script reliability | wiki.py:98–100 and 244–246 write directly; profile and schema validation are absent | Interrupted writes or malformed manifests can leave partial state. | Use atomic writes and strict manifest validation. Accept with temporary interruption and malformed-input tests. | GAP-03. |
| GAP-14 | P2, test and CI | .github contains CODEOWNERS only; test file covers wiki.py functions | Regressions in Skills, install, profiles, lifecycle, and multi-user behavior have no automated gate. | Add focused contract tests and CI in a separately authorized task. Accept when the suite covers each declared operation and blocks on failures. | GAP-02 and scope authorization. |
| GAP-15 | P2, educational usability | curriculum and examples/README.md; no worked repository or student trial | Students must infer a long workflow from Skills and prose. | Add a small guided fixture, instructor checkpoints, and a practical rubric. Accept when a first-year student can complete the lesson and an instructor can assess evidence. | Educational owner approval. |

## 21. P0 Issues

None identified. The implementation is explicitly marked as a draft. The failures are material, but the evidence does not justify labeling them as P0.

## 22. P1 Issues

GAP-01 through GAP-09 are P1. They block dependable use of the relevant profile or prevent this audit from proving acceptance.

## 23. P2 Improvements

GAP-10 through GAP-15 are P2. They improve consistency, scale, reliability, CI, and student usability.

## 24. Recommended Roadmap

1. Resolve the conflict between the standing operator rule and the current source model before running hash-dependent work.
2. Close participant-to-workspace enforcement.
3. Decide whether Ingest, Query, and Update are Skill-only workflows or supported CLI commands. Test the decision.
4. Make profile requirements machine-checkable where the profile promises automated control.
5. Separate source-presence checks from semantic evidence review.
6. Complete Publish output mapping and its acceptance checks.
7. Add bounded multi-repository discovery and impact.
8. Add Skill contract and full lifecycle tests.
9. Run instructor-led and independent professional trials.
10. Reassess CI, branch protection, and release readiness with an account that can read those controls.

This report recommends work only. It does not change implementation or policy.

## 25. Acceptance Criteria

The draft should not receive a stable-version PASS until all of these conditions hold:

- Each declared operation has an explicit input, output, error, and permission contract.
- A caller cannot write outside the authorized workspace.
- Profiles are validated or clearly labeled as guidance only.
- Every released fact has a source path and line reference, and independent review checks whether the source supports the statement.
- Update reports direct and uncovered effects, including new, renamed, and deleted paths.
- Publish generates or explicitly blocks each required document class.
- Draft, reviewed, and approved states are distinct and review evidence is recorded.
- The Skill files and references are validated in a fresh supported Codex session.
- Automated results come from a current run and include negative cases.
- Student and professional workflows pass representative trials.
- The design complies with stable-ID and latest-approved-content rules. It does not require rebinding or explicit version tracking.
- Public-output inspection finds no secrets or restricted personal data.

## 26. Final Verdict

BLOCKED.

Reasons:

- The CLI cannot run three advertised lifecycle operations.
- A temporary test confirmed cross-workspace writes through the CLI helper.
- Semantic claim support is not mechanically established.
- Professional Publish outputs are mostly manual.
- Profiles do not constrain the CLI.
- The current source implementation conflicts with the standing no-hash and no-version-tracking rule.
- The unit suite passed, but the full-cycle matrix exposed seven failures. Ingest, Query, Update, and Review CLI operations are absent. Impact leaves changed claims VERIFIED. Structural Lint accepts contradictory claims. The workspace helper permits cross-user writes.
- A second reviewer did not review a synthetic release. Student and professional trials remain absent.
- Practical student and professional acceptance evidence is absent.

P0: 0. P1: 9. P2: 6.

## 27. Evidence Appendix

### Local source references

- Root instructions and workspace selection: AGENTS.md:16–66.
- serge supplement: serge/AGENTS.md:1–5.
- CODEOWNERS: .github/CODEOWNERS:1–18.
- Core architecture and CLI caveats: LLM-wiki/README.md:4–30.
- Knowledge and source model: LLM-wiki/SCHEMA.md:1–28.
- Acceptance limits: LLM-wiki/ACCEPTANCE.md:1–3.
- CLI workspace path checks: LLM-wiki/scripts/wiki.py:25–43.
- Bootstrap: LLM-wiki/scripts/wiki.py:46–52.
- Git source read and discovery: LLM-wiki/scripts/wiki.py:55–91.
- Registry and lint: LLM-wiki/scripts/wiki.py:102–203.
- Digest-based draft manifest and Publish: LLM-wiki/scripts/wiki.py:206–274.
- Direct impact: LLM-wiki/scripts/wiki.py:277–290.
- CLI operation set: LLM-wiki/scripts/wiki.py:293–313.
- Installer path and append logic: LLM-wiki/scripts/install_instructions.py:7–28.
- Test definitions: LLM-wiki/tests/test_wiki.py:10–50.
- Historical test record: LLM-wiki/tests/TEST-RESULT.txt:1–23.
- Profile outputs: LLM-wiki/profiles/educational.json:1–37 and serge/LLM-wiki/profile.json:1–60.
- Process definitions: LLM-wiki/processes/*.md.
- Skills: .agents/skills/*/SKILL.md.
- Empty personal Wiki: serge/LLM-wiki/wiki/sources.json:1, index.md:1–3, log.md:1–3.
- Missing template reference: .agents/skills/documentation-publish/SKILL.md:6.

### Recorded command outcomes

- Read-only Wiki lint command completed with exit code 0 and stdout STRUCTURAL_PASS (semantic review required).
- The requested unittest command returned exit code 0: 16 passed, 0 failed. Stdout was empty. Stderr is recorded in Section 17.
- Thirty synthetic cases used temporary directories and a synthetic Git repository. Twenty-three passed and seven failed. The failures are listed in Section 18.
- Ingest, Query, Update, and Review CLI probes each returned argparse exit code 2.
- The exact four upstream snapshots named in SOURCES.md were fetched and inspected outside Shennon. Their scripts and tests were not executed.
- The current Shennon commit and all four requested upstream commit identifiers are recorded for this audit, as explicitly requested.
- No token, password, private key, authorization-file content, or private email address was copied into this report.

### External references

- [OpenAI: Build skills](https://learn.chatgpt.com/docs/build-skills) describes required Skill metadata, project Skill discovery, invocation, and prompt testing.
- [Karpathy: LLM Wiki](https://gist.github.com/karpathy/442a6bf555914893e9891c11519de94f) describes the three layers and the Ingest, Query, and Lint workflows.
- Exact upstream snapshots and direct file links are listed in Section 14.
