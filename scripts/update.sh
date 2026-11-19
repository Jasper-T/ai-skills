#!/usr/bin/env bash

set -euo pipefail

script_dir="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
repo_root="$(cd "$script_dir/.." && pwd)"

# Validate all options before any Git operation.
args=()
install=true
validate=false
while (($# > 0)); do
  case "$1" in
    --no-install) install=false ;;
    --validate) validate=true ;;
    --link|--copy|--force) args+=("$1") ;;
    --target)
      if (($# < 2)) || [[ -z "$2" || "$2" == --* ]]; then
        printf 'Error: --target requires a path.\n' >&2
        exit 2
      fi
      args+=("$1" "$2")
      shift
      ;;
    -h|--help)
      printf 'Usage: ./scripts/update.sh [--no-install] [--validate] [--link|--copy] [--target PATH] [--force]\n'
      printf 'Fast-forward the current branch and verify upstream equality, then optionally validate and install Skills.\n'
      printf -- '--no-install skips installation and cannot be combined with installer options.\n'
      printf -- '--validate runs the repository Skill metadata and resource-link validator using python3.\n'
      exit 0
      ;;
    *)
      printf 'Error: unknown option: %s\n' "$1" >&2
      exit 2
      ;;
  esac
  shift
done
if [[ "$install" == false ]] && ((${#args[@]} > 0)); then
  printf 'Error: --no-install cannot be combined with installer options.\n' >&2
  exit 2
fi
if [[ "$validate" == true ]] && ! command -v python3 >/dev/null 2>&1; then
  printf 'Error: --validate requires python3.\n' >&2
  exit 1
fi

if ! git_root="$(git -C "$repo_root" rev-parse --show-toplevel 2>/dev/null)" ||
   [[ "$(cd "$git_root" && pwd -P)" != "$(cd "$repo_root" && pwd -P)" ]]; then
  printf 'Error: %s is not a Git working-tree root. Clone the repository before updating.\n' "$repo_root" >&2
  exit 1
fi

if ! branch="$(git -C "$repo_root" symbolic-ref --quiet --short HEAD)"; then
  printf 'Error: detached HEAD; select a branch before updating.\n' >&2
  exit 1
fi
if ! upstream="$(git -C "$repo_root" rev-parse --abbrev-ref --symbolic-full-name '@{upstream}' 2>/dev/null)"; then
  printf 'Error: branch %s has no upstream; configure the intended upstream before updating.\n' "$branch" >&2
  exit 1
fi

if [[ -n "$(git -C "$repo_root" status --porcelain)" ]]; then
  printf 'Error: the repository has uncommitted changes. Commit or preserve them before pulling.\n' >&2
  git -C "$repo_root" status --short >&2
  exit 1
fi

printf 'Updating %s from %s\n' "$branch" "$upstream"
git -C "$repo_root" pull --ff-only
# pull --ff-only can succeed when local commits are ahead of the upstream.
counts="$(git -C "$repo_root" rev-list --left-right --count "HEAD...@{upstream}")"
read -r ahead behind <<< "$counts"
if [[ "$ahead" != 0 || "$behind" != 0 ]]; then
  printf 'Error: branch %s differs from %s (%s local-only, %s upstream-only commits). No automatic push; validation and installation skipped.\n' "$branch" "$upstream" "$ahead" "$behind" >&2
  exit 1
fi
printf 'Source synchronized: %s at %s\n' "$branch" "$(git -C "$repo_root" rev-parse --short HEAD)"
if [[ "$validate" == true ]]; then
  if ! python3 "$repo_root/scripts/validate_skills.py"; then
    printf 'Error: source synchronized, but Skill validation failed; installation skipped.\n' >&2
    exit 1
  fi
fi
if [[ "$install" == true ]]; then
  if ! "$repo_root/scripts/install.sh" ${args[@]+"${args[@]}"}; then
    printf 'Error: source synchronized, but installation failed. Preserve completed installs and backups; repair installation without resetting Git.\n' >&2
    exit 1
  fi
else
  printf 'Installation skipped.\n'
fi
