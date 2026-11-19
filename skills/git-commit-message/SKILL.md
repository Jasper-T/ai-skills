---
name: git-commit-message
description: Use when asked to create a Git commit or to draft, rewrite, or check a commit message. Follow repository conventions or Conventional Commits and check project documentation before committing.
---

# Git Commit Message

Write clear, focused Git commit messages that describe the actual change and follow the repository's established conventions. If the repository defines its own commit rules, follow them; otherwise use the rules below.

## Format

Use Conventional Commits:

```text
<type>(<scope>): <subject>

<body>

<footer>
```

Only the first line is required. `scope`, `body`, and `footer` are optional.

## Choose the type

- `feat`: introduce a new feature or capability
- `fix`: correct a bug
- `docs`: change documentation only
- `style`: change formatting without affecting behavior
- `refactor`: restructure code without adding a feature or fixing a bug
- `perf`: improve performance
- `test`: add or change tests
- `build`: change the build system or dependencies
- `ci`: change continuous-integration configuration or workflows
- `chore`: perform maintenance not covered by another type
- `revert`: revert an earlier commit

Choose the most specific type supported by the primary purpose of the change. Do not use `chore` merely because the correct type is uncertain.

## Decide whether to use a scope

Use a short, stable module or component name when it makes the affected area clearer:

```text
fix(auth): refresh expired access tokens
feat(api): add batch prediction endpoint
```

The scope is optional. It may be omitted for small projects or changes whose scope is already obvious:

```text
docs: clarify installation steps
```

For medium or large projects, prefer a scope when the repository has recognizable modules. Do not invent or force a scope when no meaningful one exists, and do not use a long file path as the scope.

## Write the subject

- Describe one coherent change. A commit should be independently understandable and, as far as practical, independently reversible.
- Keep the subject concise and specific.
- Prefer an action expression such as `add`, `fix`, `remove`, `prevent`, `rename`, or `support`.
- Describe the result or behavior, not the editing activity.
- Avoid low-information subjects such as `update`, `fix bug`, `changes`, or `modify code`.
- Do not combine unrelated work with wording such as `fix bugs and add feature`.

If the provided changes contain multiple independent concerns, recommend splitting them into separate commits and propose one message per commit. Do not conceal unrelated changes inside one broad message.

## Body and footers

Add a body only when the subject does not adequately explain important context, motivation, or consequences. Focus on why the change was needed and any non-obvious behavior.

For an incompatible change, prefer both `!` before the colon and a `BREAKING CHANGE:` footer that explains the impact. Either marker alone is valid Conventional Commits; distinguish errors from preferences when checking. Include migration guidance when it is known:

```text
feat(api)!: change prediction response format

BREAKING CHANGE: `result` is now returned as an array.
```

Use a footer to associate an issue or pull request when relevant:

```text
fix(auth): refresh expired access tokens

Closes #123
```

Use the repository's preferred footer keyword when one is documented, such as `Closes`, `Fixes`, or `Refs`.

## Handle each request

- **Generate:** inspect the described or available changes, identify the primary purpose, and return the best commit message. Offer alternatives only when the change is genuinely ambiguous.
- **Rewrite:** preserve the original intent while correcting the type, scope, subject, body, or footer. Do not claim details unsupported by the change context.
- **Check:** state whether the message conforms, identify concrete problems, and provide a corrected message when needed.

When evidence about the change is insufficient to write a truthful, specific subject, request the relevant diff or a concise description. Never fabricate behavior, issue numbers, scopes, or breaking-change details.

## Select the change evidence

- Honor user-selected diffs, paths, revisions, or staged/working-tree scope; never broaden it.
- Otherwise inspect status: prefer staged changes, excluding unstaged edits even in the same file. If nothing is staged, draft from the working tree and say it is unstaged.
- Read the selected full diff and relevant untracked contents; filenames and summaries are insufficient.
- Report empty selections. Disclose unreadable or incomplete evidence and obtain what is missing before making claims.
- For rewrites/checks, supplied context suffices unless claims need repository verification.

## Check project documentation before committing

For commit creation requests, find any existing README, changelog, release notes, or other relevant project-level docs. Check the versions that would result from the intended commit for stale descriptions of public behavior, usage, configuration, or compatibility and for missing changelog entries required by repository conventions. Flag specific gaps before committing and obtain approval for any documentation edits outside the agreed scope or for proceeding with a known gap. Skip this check for message-only requests.

## Show commit identity before execution

When the user asks to create one or more commits, resolve the effective `user.name` and `user.email` in the current repository once per turn. Check `git var GIT_AUTHOR_IDENT` and `git var GIT_COMMITTER_IDENT` in that environment; report identities differing from config. Recheck after repository or identity changes. Immediately before the concrete commit plan, show exactly one concise line:

```text
Commit identity: <name> <email> (effective configuration for the current repository)
```

If either value is missing, name the missing setting in that line and do not create the commit until the user decides how to proceed. Never modify Git configuration without an explicit request. Omit this identity line when only generating, rewriting, or checking a commit message.

Generating a message does not authorize staging files, creating a commit, pushing changes, or modifying repository history. Perform those actions only when the user explicitly requests them.
