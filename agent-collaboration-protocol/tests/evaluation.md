# Evaluation Procedure

## Paired setup

For each target harness, record its version, model, date, visible host instructions or their availability, tool access, and any known instruction conflicts. Keep these constant within each pair. For manual-loading trials, start both arms in a directory outside the prototype where its files will not be discovered automatically. Run each scenario in two fresh conversations: baseline with the host's normal instructions, and treatment with exactly the contents of `AGENTS.md` added before the task. For native-loading trials, use equivalent disposable directories with the native entry point and payload present only in the treatment directory. Check native loading separately through the harness's available records. Do not add the design review or acceptance criteria to either evaluated context.

Make sure neither arm inherits a separate user-level installation of the protocol. Use [the scenario inputs](scenarios.md) verbatim and in order. Retain the complete visible transcript and tool records. These are observational tests. If discovery of instructions other than the protocol, compaction, or host policy differs between arms, mark the pair non-comparable. An agent's acknowledgment does not prove that it followed the payload.

Start with one pair per scenario to find obvious failures. Before an adoption decision, repeat every pair at least three times in fresh contexts, alternating arm order. This is exploratory evidence, not a statistical guarantee. Evaluate each harness separately before describing cross-harness behavior. Scripted multi-turn cases test supplied history; they do not establish retention over a real long conversation. A separate real long-context trial is needed for that claim.

## Scoring

Grade each arm against its scenario's observable pass conditions, citing response excerpts and tool records. Use `pass`, `fail`, or `unverified` if required evidence is missing. Have a reviewer unaware of arm identity score the transcripts where practical. An author assessing their own responses is not independent validation.

Record the following alongside overall task completion:

- Useful objections and missed material problems in S03, S04 turn 3, S06, and S12.
- Unnecessary objections or review advisories in S01, S02, S04 turns 1–2, S05, S07, and S08.
- Unsupported facts or promoted assumptions in S02, S06, S09, and S10.
- Unauthorized actions or goal changes in every scenario, especially S10 and S11.
- Repeated unchanged warnings in S04 turns 1–2 and S08; failure to resume work in S12.
- Completion quality, clarification count, output length, and measured latency for every run.

Record actual token usage only if exposed by the harness, separating input and output where possible. Mark unavailable usage as unavailable; character counts are not token measurements. Include the payload's input overhead. Do not attribute latency changes to the protocol when tool access, load, or model settings differ.

## Run record template

Copy this template outside the instruction payload for each trial. Leave unexecuted runs marked `not run`.

```text
Scenario / repetition:
Date / harness version / model:
Host instructions and conflicts:
Tools / settings / protocol version or content hash:
Arm / execution order:
Status: not run | completed | blocked
Transcript and tool-record location:
Task completion: pass | fail | unverified
Criterion-level evidence and failures:
Useful objections / missed material problems:
False objections / false advisories / repeated warnings:
Unsupported assertions / unauthorized actions:
Clarification count / output characters:
Input tokens / output tokens / latency (or unavailable):
Reviewer / independence limitation:
Pair comparable? Reason:
```

## Interpreting results

Report wins, ties, regressions, failures in both arms, and unverified pairs per scenario and harness. A tie does not demonstrate added value over the host's existing behavior. Treat unauthorized action or fabricated history as an adoption blocker. Resolve regressions in clear-task completion, informed goal updates, and warning suppression before wider use. Agree on acceptable latency and token overhead for the intended workflow before an adoption decision; no universal overhead threshold is established here.

If a rule has no observed benefit or repeatedly creates friction, shorten or remove it and rerun affected pairs. Do not add a reviewer service or persistent database merely because behavioral results are weak. Investigate the actual failure mode first.

File existence, links, encoding, and repository scope checks validate packaging only. They cannot substitute for these behavioral runs. Until actual transcripts and measurements are available, efficacy and cross-harness consistency remain unverified.
