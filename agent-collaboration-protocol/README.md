# Agent Collaboration Protocol

An experimental, text-only v0.1 prototype for intent understanding, evidence-based disagreement, goal continuity, and proportionate review advisories across agent harnesses.

## Contents

- [Protocol and Codex entry point](AGENTS.md): the complete instruction payload.
- [Claude Code entry point](CLAUDE.md): imports the same payload.
- [Codex user-level installer](codex-install): optional setup for new sessions across projects.
- [Independent design review](docs/review-v0.1.md): requirements, assumptions, and limitations.
- [Behavior scenarios](tests/scenarios.md): controlled inputs and observable acceptance criteria.
- [Evaluation procedure](tests/evaluation.md): paired runs, scoring, and evidence requirements.

## Load and use

Start a fresh Codex or Claude Code session with `agent-collaboration-protocol/` as its starting directory. Codex discovers [`AGENTS.md`](https://learn.chatgpt.com/docs/agent-configuration/agents-md) at startup. Claude Code loads [`CLAUDE.md` and its relative import](https://code.claude.com/docs/en/memory#import-additional-files). In Claude Code, `/memory` can show the loaded files. A Claude Code session started in the parent repository can also load the nested guidance on demand when it works on files in this subproject. Project instruction settings and host policy can affect discovery.

For another harness, or when native discovery is unavailable, start a fresh conversation and paste the complete contents of `AGENTS.md` as a user instruction before the task. Ask the agent to apply it to subsequent tasks. A harness with file access can also read the payload explicitly:

> Read `agent-collaboration-protocol/AGENTS.md` from the repository root and apply it to this conversation within the host's instruction hierarchy and permissions. Report if it cannot be read. Then perform the following task: [task].

Check startup discovery or explicit file reads in the harness's visible records where available. Use the paste method if file access is unavailable. Behavioral compliance requires its own evaluation. Host instructions may override the payload. Record such conflicts in evaluations.

For manual activation, supply the full text in each new conversation. After context loss or handoff, make sure the protocol is loaded and supply a short, accurate summary of the current goal, confirmed changes, assumptions, and open questions. Label the summary as supplied context.

To stop a project-level or manual trial, start a fresh conversation outside the prototype directory, omit the manual payload, and keep the prototype files outside the work of that session. If you installed the user-level protocol, uninstall it as described below.

## Install for all new Codex sessions

To install, run this command from the prototype directory with Python 3.8+ on macOS or Linux.

```sh
./codex-install install
```

`install` adds a marked copy of the protocol to `AGENTS.md` in `CODEX_HOME` (defaults to `~/.codex`). It backs up any existing file in `.agent-collaboration-protocol-backups` and prints the path. Repeating `install` leaves the existing copy in place. A non-empty `AGENTS.override.md` prevents installation because it takes precedence.

When you want to remove it, run:

```sh
./codex-install uninstall
```

`uninstall` removes the installed block and preserves instructions edited outside it. A file created by the script is removed if it has no other content. A damaged block requires manual review, and the original backup remains available. Start a fresh Codex session after either operation. With the user-level installation active, the prototype's project-level file may also load when working from this directory.

## Example advisory

> Observation: the current proposal adds a database and two services to the agreed local prototype. Impact: their operational cost may conflict with the lightweight goal; their necessity is still untested. Suggestion: continue the authorized local prototype and compare a file-based option before expanding implementation scope.

Review is advisory. Do not suspend unaffected work simply because a review might be useful.

## Validation status

The scenario suite is a manual behavioral evaluation specification, not an automated model benchmark. File integrity checks cannot demonstrate improved collaboration. No measured cross-harness efficacy, long-context recall, token savings, or latency benefit is claimed. Follow the evaluation procedure before deciding whether to adopt or extend the protocol.

The protocol itself needs no runtime. The optional installer is specific to Codex and uses the Python standard library. Claude Code user-level setup and verification are outside the installer's scope.
