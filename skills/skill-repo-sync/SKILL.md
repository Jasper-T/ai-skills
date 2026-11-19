---
name: skill-repo-sync
description: Maintain a GitHub-backed source-of-truth repository for personal AI Skills across machines. Use when initializing, cloning, installing, syncing, updating, or versioning a Skills repository; do not use for publishing secrets or silently overwriting local Skills.
---

# Skill Repository Sync

Keep one Git repository as the editable source of truth. Treat client Skill directories as installations derived from that repository, not as independent sources.

## Identify the operation

Determine whether the user needs to:

- initialize and publish a repository;
- clone it onto another machine;
- install or relink Skills into a client;
- pull updates safely;
- add or revise a Skill and version the change;
- diagnose divergence or an installation conflict.

Inspect the repository, current branch, remote, working-tree state, and target Skill directory before changing anything. Preserve the user's repository host, visibility, install location, and requested workflow when specified.

## Prefer repository scripts

For operations covered by repository scripts, use those scripts instead of reproducing their checks and mutations with ad hoc commands. Inspect the available script's help or implementation to confirm supported options; do not assume another checkout has the same version.

| Requested operation | Preferred entrypoint |
| --- | --- |
| Pull upstream updates and install Skills | `./scripts/update.sh` |
| Pull upstream updates without installation | `./scripts/update.sh --no-install` |
| Install or refresh Skills without pulling | `./scripts/install.sh` |
| Inspect installation state | `python scripts/check_installation.py` with the applicable Python interpreter |
| Validate Skill metadata and resource links | `python scripts/validate_skills.py` with the applicable Python interpreter |

Pass the intended installation mode and target explicitly when they differ from defaults. Use optional update validation only when requested or relevant; it does not replace behavioral verification.

“Sync the remote” after local edits normally means committing and pushing the intended changes. The update script only pulls; it neither commits nor pushes. Use scoped Git commands for publishing, initialization, cloning, and operations the scripts do not cover. Do not run an installer merely because the user requested publication.

Use direct commands as a fallback only when the script is absent or demonstrably does not support the authorized operation, and preserve the same safety boundaries. A script's dirty-tree, divergence, conflict, or permission failure is not a reason to bypass its protection.

## Initialize a repository

For a new personal repository, use this minimal structure unless the user needs more:

```text
README.md
scripts/install.sh
scripts/update.sh
skills/<skill-name>/SKILL.md
```

Default to a private GitHub repository when visibility is unspecified because Skills may encode personal workflows. Do not create the remote or push until the user has authorized those external changes. Initialize the local repository on `main`, add the remote, review the complete initial diff, commit, and push.

Document the exact clone URL and first-machine/new-machine commands in the README. Keep credentials, tokens, private certificates, `.env` files, and machine-specific state out of version control.

## Keep repository artifacts durable

Write repository files for future users, not as a transcript of the current task. Include only durable operating instructions, interfaces, commands, constraints, and information needed to maintain the repository.

Keep migration commentary, approval history, progress reports, rejected alternatives, and explanations of what was excluded in the conversation unless the user explicitly requests an ADR, changelog, decision record, or similar artifact. Before committing documentation, remove any sentence whose main purpose is to explain this turn's planning or decisions rather than the repository's enduring behavior.

## Install Skills

Prefer the repository's `scripts/install.sh` when present.

- Use symbolic links by default on machines where the repository will be edited. This keeps installed Skills current without duplicate sources.
- Use copy mode only when the client cannot follow symbolic links or when the user requests an isolated snapshot.
- Never overwrite an existing destination silently. Stop and show the conflict, or use the repository's explicit backup-and-replace option after authorization.
- Keep the repository's directory names aligned with each Skill's frontmatter name.

After installation, verify that each destination exists and that linked paths resolve to the repository copy. The installer preflights conflicts and source overlap; backups use sibling `.<target-basename>.backups/<skill>.<unique>/original`. On partial failure, report completed items and backups; do not claim rollback or auto-delete partial results.

## Sync and update

Use the update entrypoint above for pulling. Let the script perform its preflight, fast-forward update, and installation checks rather than duplicating that workflow. If it fails, identify the completed phase from its output; a nonzero exit does not mean no changes occurred. If source synchronization succeeded but validation or installation failed, repair that phase without resetting Git or unnecessarily pulling again.

Before pulling, a dirty working tree, divergence, or conflict requires preserving the current state and resolving the specific blocker; do not automatically stash, reset, clean, rewrite history, or force-push. An explicitly requested publication may commit the intended local changes while leaving unrelated edits untouched; it does not authorize committing every dirty file.

## Check installation status

When checking installation status, and after installing or syncing Skills, prefer the repository's `scripts/check_installation.py` when present. Run `python3 scripts/check_installation.py` from the repository root, passing `--target` for the actual installation directory when needed. Start with the read-only check and report missing Skills, incorrect links, and real directories that still need content comparison; do not treat a real directory as proof of synchronization.

Use `--prune` only when the user has authorized cleanup and the read-only check has identified candidates. It removes only broken symbolic links pointing inside this repository's `skills/` directory; preserve real directories, valid links, and links to other repositories. Re-run the read-only check after cleanup and report any remaining issues. Follow the repository's documented exit codes and partial-failure behavior.

## Add or update a Skill

Edit the canonical copy under `skills/`. Keep `SKILL.md` concise and place only genuinely reusable scripts, references, or assets beside it. Validate a new or substantially revised Skill with the available Skill validator, and run any added helper script through a meaningful non-destructive test.

Before committing:

- review status and the complete diff;
- confirm no secret or machine-specific file is included;
- review each new documentation paragraph and keep it only when a future user needs it and it describes enduring behavior;
- include only the intended Skill and supporting repository changes;
- use a focused commit message, preferably Conventional Commits when that matches the repository;
- push only when the user asked to publish or sync the change.

On another machine, clone once, run the installer, and use the updater thereafter.

## Safety boundaries

- Never make the installed directory a second editable source of truth.
- Never expose a private repository, add collaborators, change permissions, or publish a Skill without explicit authorization.
- Never resolve sync problems through destructive Git commands unless the user explicitly selects that recovery path after seeing what will be lost.
- Prefer backups over deletion when replacing an installed Skill.
