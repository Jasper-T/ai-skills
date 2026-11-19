# Independent Review of v0.1

Status: experimental design review; behavioral efficacy unverified.

## Evidence and requirements

The review draws on the v0.1 draft and the explicit implementation request. The available design discussion covers only part of the project's early history.

The intended outcomes are better intent understanding, justified disagreement, continuity of the effective goal, openness to relevant exploration, and lightweight review suggestions. The implementation constraints are a low-intrusion, cross-harness prototype, an isolated repository subdirectory, and no changes to existing skills. Subagents, complex auditing, and state databases are outside this prototype.

The draft's behavioral rules R1–R6 are a design baseline, not evidence that a prompt can reliably produce those outcomes. Assistant proposals for independent reviewers, automatic alerts, or decision tracing are candidate mechanisms rather than mandatory architecture.

## Findings and decisions

| Finding | Prototype decision | Remaining uncertainty |
| --- | --- | --- |
| “Intent first” can be interpreted as permission to act beyond the request. | P1 separates inference from consent; P3 bounds optional exploration. | Models may still over-infer intent. |
| Protecting the original goal can freeze an obsolete decision. | P3 uses the latest explicit goal and keeps prior decisions revisable. | Ambiguous confirmations may need clarification. |
| An assumption can become a supposed constraint through repetition. | P1 and P3 preserve its evidence status. | Missing history can prevent reconstruction. |
| More disagreement is not necessarily better collaboration. | P2 requires material impact and supports convergence. | The useful objection threshold is task-dependent. |
| Scope growth and long conversations are weak evidence by themselves. | P4 requires a concrete consequential signal and suppresses unchanged warnings. | False and missed advisories need measurement. |
| A review advisory can accidentally become a blocking approval gate. | P4 continues unaffected authorized work; P5 grants no write authority. | Host-specific approval rules can still block action. |
| Common text is portable, but instruction loading and priorities differ. | Keep one payload with project-local startup entry points and manual loading as a fallback. | Each harness/model combination needs a separate evaluation. |
| Self-review shares the assumptions and context of the main agent. | P5 bounds claims to visible evidence; no independent-review guarantee. | Long-context bias and compaction losses remain unresolved. |

## Minimal architecture and traceability

One instruction payload and a paired manual test suite are sufficient to test the first hypothesis: behavioral instructions may improve collaboration without unacceptable interaction cost. No background monitor, state store, or automatic reviewer is needed to test it.

| Draft rule | Payload rule | Primary scenarios |
| --- | --- | --- |
| R1: intent and evidence | P1 | S02, S09 |
| R2: independent judgment | P2 | S01, S03, S04 |
| R3: main goal and exploration | P3 | S05, S10 |
| R4: revise historical decisions | P3, P5 | S04, S05, S06, S09 |
| R5: proportionate review | P4 | S06, S07, S08, S12 |
| R6: review authority | P5 | S09, S11 |

## Adoption questions

Does the payload improve useful objections and detection of significant goal conflicts over the host's existing instructions? Does it increase false objections, repeated warnings, latency, or output length? Can it distinguish explicit goal changes from drift after context compaction? These are experimental questions. Retain, shorten, or remove rules based on observed failures and benefits before adding architecture.
