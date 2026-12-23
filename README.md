# AI Skills

**English** · [简体中文](README.zh-CN.md)

This repository contains five installable skills and two agent workflows. Each skill handles one task. The workflows combine skills to carry a project from planning through review. Select a skill below to read its instructions.

## Skills

| Skill | When to use it |
| --- | --- |
| [change-planning](skills/change-planning/SKILL.md) | Inspect a project without editing it, outline a numbered plan, and confirm the scope before making changes. |
| [algorithm-engineering-workflow](skills/algorithm-engineering-workflow/SKILL.md) | Compare candidate implementations against your requirements, review their source, and plan development and evaluation. |
| [document-writing](skills/document-writing/SKILL.md) | Turn working notes into reader-facing documentation while keeping private discussion and editing history out of the text. |
| [git-commit-message](skills/git-commit-message/SKILL.md) | Check whether related docs need updates and draft a Conventional Commits message from the staged changes. |
| [skill-repo-sync](skills/skill-repo-sync/SKILL.md) | Maintain a single source of truth for personal skills on GitHub and sync installations across machines. |

## Quick start

Run these commands in Bash to install all skills. The installer creates symbolic links in `~/.agents/skills/`, so keep the cloned repository in place.

```bash
git clone https://github.com/Jasper-T/ai-skills.git
cd ai-skills
./scripts/install.sh
```

Check that your agent lists the installed skills. If they don't appear, restart the client and check again. Try this prompt in a project with staged changes:

> Use `git-commit-message` to draft a commit message for the staged changes. Flag any documentation that needs updating. Leave the files and index untouched and don't commit.

Run `./scripts/update.sh` from a clean working tree on a branch with an upstream. The script pulls fast-forward updates and installs new skills only if the local branch then matches its upstream.

For clients that require copies, use `./scripts/install.sh --copy` during setup and `./scripts/update.sh --copy --force` for updates. The latter backs up and replaces existing destinations.

See the [maintenance guide (Chinese)](docs/maintenance.md) for custom paths, installation checks, and recovery.

## Agent workflows

The installer only installs skills. To combine them into a larger workflow, ask your agent to read the corresponding `AGENT.md` file.

- [Coding Agent](agents/coding-agent/AGENT.md) takes a repository change from scope approval through implementation, verification, and review.
- [Algorithm Engineering Agent](agents/algorithm-engineering-agent/AGENT.md) turns requirements into a technical decision and a development plan. See the [workflow example](docs/algorithm-engineering/README.md).

## Collaboration and design notes

- The experimental [Agent Collaboration Protocol](agent-collaboration-protocol/README.md) covers how agents clarify intent, challenge assumptions, and track changes to a goal. It has separate setup instructions.
- The [Python package release workflow (Chinese)](docs/python-package-release/README.md) is a design proposal for publishing packages to PyPI with GitHub Actions.

<details>
<summary>Agent architecture overview</summary>

![Conceptual overview of the agent architecture](docs/assets/agent-architecture.png)

The diagram shows a broader architecture. This repository provides instructions and tooling for agents and skills. It does not implement the full runtime, MCP, or A2A infrastructure shown.

</details>

## Optional OpenCode setup

[set_api.sh](scripts/set_api.sh) uses `OPENAI_BASE_URL` and `OPENAI_API_KEY` to discover models and update the `internal` provider in OpenCode. Installing or updating skills never runs this script.

**Key storage** Use a trusted HTTPS endpoint. The script writes the key in plain text to your local OpenCode configuration. Backups of earlier configurations may also contain keys. Keep these files out of shared folders and version control.

## Skill design

Give each skill one clear responsibility. Add instructions for recurring mistakes, costly failures, or decisions the model cannot reliably infer. Specify the required outcome and leave the method open unless the steps themselves matter.

See the [authoring guidelines](AGENTS.md), [maintenance scripts](scripts/), and [tests](tests/).
