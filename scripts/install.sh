#!/usr/bin/env bash
# install.sh — symlink every skill in the repository into each AI tool's skills dir.
#
# Source of truth: the stable tims-agent-skills checkout. Running this script
# from a disposable Codex worktree falls back to ~/Desktop/Projects/tims-agent-skills
# (or the old personal-skills name)
# so global skill links do not point at a worktree that may be deleted.
# Symlink targets:
#   ~/.agents/skills/<skill-name>           (shared discovery)
#   ~/.claude/skills/<skill-name>           (Claude Code)
#   ~/.cursor/skills/<skill-name>           (Cursor)
#   ~/.codex/skills/<skill-name>            (Codex)
#   ~/.config/opencode/skills/<skill-name>  (OpenCode)
#   ~/.hermes/skills/<skill-name>           (Hermes, if ~/.hermes exists)
#   ~/.gemini/config/skills/<skill-name>    (Antigravity, if ~/.gemini/config exists)
#
# Idempotent: skipping skills already symlinked correctly. Re-run any time
# you add a new skill folder here to fan it out to every configured tool.

set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
REPO_DIR="$(cd "${SCRIPT_DIR}/.." && pwd)"
# Stable checkouts to try, newest name first. personal-skills is the old clone name.
DEFAULT_SOURCE_DIRS=(
  "${HOME}/Desktop/Projects/tims-agent-skills"
  "${HOME}/Desktop/Projects/personal-skills"
)
SOURCE_DIR="${PERSONAL_SKILLS_SOURCE_DIR:-${REPO_DIR}}"

has_skills() {
  local dir="$1"
  [[ -d "${dir}" ]] && find "${dir}" -mindepth 2 -maxdepth 2 -name "SKILL.md" -print -quit | grep -q .
}

if [[ -z "${PERSONAL_SKILLS_SOURCE_DIR:-}" && "${REPO_DIR}" == "${HOME}/.codex/worktrees/"* && "${PERSONAL_SKILLS_ALLOW_WORKTREE_SOURCE:-}" != "1" ]]; then
  stable_dir=""
  for candidate in "${DEFAULT_SOURCE_DIRS[@]}"; do
    if has_skills "${candidate}"; then
      stable_dir="${candidate}"
      break
    fi
  done
  if [[ -n "${stable_dir}" ]]; then
    SOURCE_DIR="${stable_dir}"
    echo "running from Codex worktree; using stable source: ${SOURCE_DIR}"
    echo "set PERSONAL_SKILLS_ALLOW_WORKTREE_SOURCE=1 to install from this worktree"
    echo
  else
    echo "error: refusing to install skills from disposable Codex worktree: ${REPO_DIR}" >&2
    echo "       stable source not found at: ${DEFAULT_SOURCE_DIRS[*]}" >&2
    echo "       set PERSONAL_SKILLS_SOURCE_DIR=/path/to/tims-agent-skills or PERSONAL_SKILLS_ALLOW_WORKTREE_SOURCE=1" >&2
    exit 1
  fi
fi
TARGETS=(
  "${HOME}/.agents/skills"
  "${HOME}/.claude/skills"
  "${HOME}/.cursor/skills"
  "${HOME}/.codex/skills"
  "${HOME}/.config/opencode/skills"
)

if [[ -d "${HOME}/.hermes" ]]; then
  mkdir -p "${HOME}/.hermes/skills"
  TARGETS+=("${HOME}/.hermes/skills")
fi

if [[ -d "${HOME}/.gemini/config" ]]; then
  mkdir -p "${HOME}/.gemini/config/skills"
  TARGETS+=("${HOME}/.gemini/config/skills")
fi

if [[ ! -d "${SOURCE_DIR}" ]]; then
  echo "error: ${SOURCE_DIR} does not exist" >&2
  exit 1
fi

# Collect skill folders (anything under SOURCE_DIR that has a SKILL.md).
skills=()
while IFS= read -r -d '' skill_md; do
  skills+=("$(dirname "${skill_md}")")
done < <(find "${SOURCE_DIR}" -mindepth 2 -maxdepth 2 -name "SKILL.md" -print0)

if [[ ${#skills[@]} -eq 0 ]]; then
  echo "no skills found under ${SOURCE_DIR} (expected ${SOURCE_DIR}/<name>/SKILL.md)"
  exit 0
fi

echo "Found ${#skills[@]} skill(s): $(printf '%s ' "${skills[@]##*/}")"
echo

linked=0
skipped=0
errors=0

for target_root in "${TARGETS[@]}"; do
  if [[ ! -d "${target_root}" ]]; then
    mkdir -p "${target_root}"
  fi

  while read -r alias_name canonical; do
    [[ -z "${alias_name}" || "${alias_name}" == \#* ]] && continue
    old="${target_root}/${alias_name}"
    if [[ -L "${old}" && -d "${old}" && -d "${SOURCE_DIR}/${canonical}" ]] &&
       [[ "$(cd "${old}" && pwd -P)" == "$(cd "${SOURCE_DIR}/${canonical}" && pwd -P)" ]]; then
      rm "${old}"
      echo "  removed old alias: ${old}"
    fi
  done < "${SCRIPT_DIR}/legacy-aliases.txt"

  for skill_dir in "${skills[@]}"; do
    skill_name="${skill_dir##*/}"
    link_path="${target_root}/${skill_name}"

    if [[ -L "${link_path}" ]]; then
      current="$(readlink "${link_path}")"
      if [[ "${current}" == "${skill_dir}" ]]; then
        skipped=$((skipped + 1))
        continue
      fi
      echo "  fixing stale symlink: ${link_path} -> ${current}"
      rm "${link_path}"
    elif [[ -e "${link_path}" ]]; then
      echo "  ERROR: ${link_path} exists and is not a symlink — refusing to overwrite"
      errors=$((errors + 1))
      continue
    fi

    ln -s "${skill_dir}" "${link_path}"
    echo "  linked: ${link_path} -> ${skill_dir}"
    linked=$((linked + 1))
  done
done

echo
echo "Done. ${linked} created, ${skipped} already correct, ${errors} errors."
if [[ "${errors}" -eq 0 ]]; then
  python3 "${SOURCE_DIR}/scripts/apply-skill-policy.py"
fi
exit "${errors}"
