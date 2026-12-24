#!/usr/bin/env bash
# Verify a green start, then create or remove a worktree.
#
# prepare  Refuse tracked modifications, run the project's tests and the
#          gauntlet, and create a dedicated branch in a worktree. The same
#          branch, prepared again, reuses the worktree already there and
#          checks nothing: a round of fixes starts from unfinished work.
# cleanup  Remove that worktree only after its branch is merged into the
#          branch the session started from. A squash counts when merging the
#          branch into that start branch would change nothing.
#
# Exit codes:
#   0  worktree created, or removed
#   1  tracked files are modified; nothing was created or removed
#   2  tests or the gauntlet failed; worktree not created
#   4  not a git repository, or git refused (usage, detached HEAD, name, path)
#   5  cleanup refused; the worktree is left in place
#
# The script never stashes, discards, or deletes a worktree that still holds
# work. Untracked files do not block prepare, nor does an unstaged change to the
# decision log (docs/business/decisions.md) alone. Both block cleanup.

set -euo pipefail

die() {
  local code="$1"
  shift
  printf 'baseline: %s\n' "$*" >&2
  exit "$code"
}

say() {
  printf 'baseline: %s\n' "$*"
}

common_dir() {
  local common top
  common=$(git rev-parse --git-common-dir)
  if [ "${common#/}" = "$common" ]; then
    top=$(git rev-parse --show-toplevel)
    common="$top/$common"
  fi
  (cd "$common" && pwd -P)
}

record_get() {
  local key="$1" line
  line=$(grep "^${key} " "$RECORD" 2>/dev/null | head -n 1 || true)
  printf '%s' "${line#"$key "}"
}

# Branch names may contain slashes. Encode those, and the escape itself.
record_name() {
  local branch="$1"
  branch=${branch//%/%25}
  branch=${branch//\//%2F}
  printf '%s' "$branch"
}

record_path() {
  printf '%s/%s' "$RECORD_DIR" "$(record_name "$1")"
}

list_records() {
  local file
  [ -d "$RECORD_DIR" ] || return 0
  for file in "$RECORD_DIR"/*; do
    [ -f "$file" ] || continue
    printf '%s\n' "$file"
  done
}

# 0 when the branch is an ancestor of base, or when merging it into base
# would leave base's tree unchanged. That second case is a squash, or a
# merge whose commits were rewritten, with every change already in base.
branch_contained() {
  local branch="$1" base="$2" base_tree merged status
  if git merge-base --is-ancestor "$branch" "$base"; then
    return 0
  fi
  base_tree=$(git rev-parse "$base^{tree}")
  set +e
  merged=$(git merge-tree --write-tree "$base" "$branch")
  status=$?
  set -e
  [ "$status" -eq 0 ] || return 1
  merged=${merged%%$'\n'*}
  [ "$merged" = "$base_tree" ]
}

# 0 when a tracked file is modified, staged, deleted or renamed. Untracked
# lines (??) do not count.
tracked_dirty() {
  local repo="$1" line status
  set +e
  status=$(git -C "$repo" status --porcelain=v1)
  set -e
  while IFS= read -r line || [ -n "$line" ]; do
    [ -z "$line" ] && continue
    case "$line" in
      \?\?*) ;;
      *) return 0 ;;
    esac
  done <<< "$status"
  return 1
}

print_tracked() {
  local repo="$1" line status
  set +e
  status=$(git -C "$repo" status --porcelain=v1)
  set -e
  while IFS= read -r line || [ -n "$line" ]; do
    case "$line" in
      ""|\?\?*) ;;
      *) printf '%s\n' "$line" >&2 ;;
    esac
  done <<< "$status"
}

untracked_present() {
  local repo="$1" line status
  set +e
  status=$(git -C "$repo" status --porcelain=v1)
  set -e
  while IFS= read -r line || [ -n "$line" ]; do
    case "$line" in
      \?\?*) return 0 ;;
    esac
  done <<< "$status"
  return 1
}

# New entries of the decision log are written in the starting checkout during a
# run, before the worktree exists: on their own, and unstaged, they do not block.
only_decision_log_modified() {
  [ "$(git -C "$1" status --porcelain=v1 --untracked-files=no)" = " M docs/business/decisions.md" ]
}

refuse_if_tracked_dirty() {
  local repo="$1" where="$2"
  if tracked_dirty "$repo" && ! only_decision_log_modified "$repo"; then
    print_tracked "$repo"
    die 1 "tracked files are modified; worktree ${where}"
  fi
}

# First match wins. The command is stored in TEST_ARGV.
choose_tests() {
  local candidate dir
  if [ -f package.json ] && package_has_test_script; then
    if [ -f pnpm-lock.yaml ]; then
      TEST_ARGV=(pnpm test)
    elif [ -f yarn.lock ]; then
      TEST_ARGV=(yarn test)
    elif [ -f bun.lockb ] || [ -f bun.lock ]; then
      TEST_ARGV=(bun test)
    else
      TEST_ARGV=(npm test)
    fi
    return 0
  fi
  if [ -f Cargo.toml ]; then
    TEST_ARGV=(cargo test)
    return 0
  fi
  if [ -f go.mod ]; then
    TEST_ARGV=(go test ./...)
    return 0
  fi
  if [ -f pom.xml ]; then
    TEST_ARGV=(mvn -B -q test)
    return 0
  fi
  if [ -f gradlew ]; then
    TEST_ARGV=(./gradlew test)
    return 0
  fi
  if [ -f build.gradle ] || [ -f build.gradle.kts ]; then
    TEST_ARGV=(gradle test)
    return 0
  fi
  for candidate in GNUmakefile makefile Makefile; do
    if [ -f "$candidate" ]; then
      if grep -qE '^test[[:space:]]*:' "$candidate"; then
        TEST_ARGV=(make test)
        return 0
      fi
      break
    fi
  done
  if [ -f pytest.ini ] || [ -f conftest.py ] \
      || grep -q '\[tool\.pytest' pyproject.toml 2>/dev/null \
      || grep -qE '\[(pytest|tool:pytest)\]' setup.cfg 2>/dev/null; then
    TEST_ARGV=(python3 -m pytest)
    return 0
  fi
  for dir in tests test; do
    if compgen -G "${dir}/test_*.py" >/dev/null; then
      TEST_ARGV=(python3 -m unittest discover -s "$dir" -t "$dir")
      return 0
    fi
  done
  return 1
}

package_has_test_script() {
  if command -v node >/dev/null 2>&1; then
    node -e 'const p=require("./package.json"); process.exit(p.scripts && p.scripts.test ? 0 : 1)'
    return
  fi
  if command -v python3 >/dev/null 2>&1; then
    python3 -c 'import json,sys; p=json.load(open("package.json")); s=p.get("scripts") or {}; sys.exit(0 if s.get("test") else 1)'
    return
  fi
  return 1
}

joined() {
  local part
  printf '%s' "$1"
  shift
  for part in "$@"; do
    printf ' %s' "$part"
  done
}

run_tests() {
  local status shown
  if ! choose_tests; then
    say "no test command found; the start is not verified"
    return 0
  fi
  shown=$(joined "${TEST_ARGV[@]}")
  set +e
  "${TEST_ARGV[@]}"
  status=$?
  set -e
  if [ "$status" -ne 0 ]; then
    die 2 "tests failed (${shown}, exit ${status}); worktree not created"
  fi
  say "tests: ${shown} (exit 0)"
}

run_gauntlet() {
  local script="tools/harness/run_all.sh" status
  if [ ! -f "$script" ]; then
    say "no gauntlet"
    return 0
  fi
  set +e
  bash "$script"
  status=$?
  set -e
  if [ "$status" -eq 0 ]; then
    say "gauntlet: bash ${script} (exit 0)"
  elif [ "$status" -eq 2 ]; then
    # The harness uses 2 for warnings. A project lives there while rules are
    # still in warn, so that exit does not block the worktree.
    say "gauntlet: bash ${script} (exit 2, warnings)"
  else
    die 2 "gauntlet failed (bash ${script}, exit ${status}); worktree not created"
  fi
}

prepare() {
  local branch="" root base start dest
  while [ $# -gt 0 ]; do
    case "$1" in
      --branch)
        [ $# -ge 2 ] || die 4 "a branch name is required"
        branch="$2"
        shift 2
        ;;
      *)
        die 4 "unknown argument; worktree not created"
        ;;
    esac
  done
  [ -n "$branch" ] || die 4 "a branch name is required"

  git rev-parse --show-toplevel >/dev/null 2>&1 \
    || die 4 "not a git repository; worktree not created"
  root=$(cd "$(git rev-parse --show-toplevel)" && pwd -P)
  cd "$root"

  git check-ref-format --branch "$branch" >/dev/null 2>&1 \
    || die 4 "branch name is not valid; worktree not created"
  git rev-parse --verify HEAD >/dev/null 2>&1 \
    || die 4 "the repository has no commit yet; worktree not created"

  RECORD_DIR="$(common_dir)/isolated-worktree"
  RECORD=$(record_path "$branch")
  if [ -f "$RECORD" ]; then
    dest=$(record_get path)
    if [ -z "$dest" ] || [ ! -d "$dest" ]; then
      die 4 "recorded worktree is gone; worktree not created"
    fi
    if [ "$(git -C "$dest" branch --show-current)" != "$branch" ]; then
      die 4 "recorded worktree is not on ${branch}; worktree not created"
    fi
    say "worktree reused: ${dest}"
    say "branch: ${branch}"
    return 0
  fi

  base=$(git branch --show-current)
  [ -n "$base" ] || die 4 "detached HEAD; worktree not created"

  refuse_if_tracked_dirty "$root" "not created"

  if git show-ref --verify --quiet "refs/heads/$branch"; then
    die 4 "branch ${branch} already exists; worktree not created"
  fi

  run_tests
  run_gauntlet
  refuse_if_tracked_dirty "$root" "not created"

  start=$(git rev-parse HEAD)
  dest="$(dirname "$root")/$(basename "$root").worktrees/${branch}"
  if [ -e "$dest" ]; then
    die 4 "worktree path already exists; worktree not created"
  fi
  mkdir -p "$(dirname "$dest")" "$RECORD_DIR"
  if ! git worktree add -b "$branch" "$dest" HEAD >/dev/null; then
    die 4 "git could not create the worktree; worktree not created"
  fi
  {
    printf 'branch %s\n' "$branch"
    printf 'path %s\n' "$dest"
    printf 'base %s\n' "$base"
    printf 'start %s\n' "$start"
  } > "$RECORD"
  say "worktree created: ${dest}"
  say "branch: ${branch}"
}

main_worktree() {
  local line
  while IFS= read -r line || [ -n "$line" ]; do
    case "$line" in
      worktree\ *)
        printf '%s' "${line#worktree }"
        return 0
        ;;
    esac
  done <<EOF
$(git worktree list --porcelain)
EOF
  return 1
}

cleanup() {
  local path branch="" base start tip main records count
  while [ $# -gt 0 ]; do
    case "$1" in
      --branch)
        [ $# -ge 2 ] || die 4 "a branch name is required"
        branch="$2"
        shift 2
        ;;
      *)
        die 4 "unknown argument; worktree left in place"
        ;;
    esac
  done

  git rev-parse --show-toplevel >/dev/null 2>&1 \
    || die 4 "not a git repository; worktree left in place"
  cd "$(git rev-parse --show-toplevel)"
  RECORD_DIR="$(common_dir)/isolated-worktree"
  if [ -z "$branch" ]; then
    records=$(list_records)
    count=$(printf '%s\n' "$records" | grep -c . || true)
    if [ "$count" -eq 0 ]; then
      die 5 "no worktree recorded; worktree left in place"
    fi
    if [ "$count" -gt 1 ]; then
      die 5 "several worktrees are recorded; pass --branch; worktree left in place"
    fi
    RECORD=$records
    branch=$(record_get branch)
  else
    RECORD=$(record_path "$branch")
  fi
  [ -f "$RECORD" ] || die 5 "no worktree recorded; worktree left in place"

  path=$(record_get path)
  branch=$(record_get branch)
  base=$(record_get base)
  start=$(record_get start)
  [ -n "$path" ] && [ -n "$branch" ] && [ -n "$base" ] && [ -n "$start" ] \
    || die 5 "the worktree record is unreadable; worktree left in place"
  [ -d "$path" ] || die 5 "recorded worktree is gone; worktree left in place"

  if tracked_dirty "$path"; then
    print_tracked "$path"
    die 1 "tracked files are modified; worktree left in place"
  fi
  if untracked_present "$path"; then
    die 5 "the worktree has untracked files; worktree left in place"
  fi

  tip=$(git rev-parse "$branch")
  if [ "$tip" = "$start" ]; then
    die 5 "branch ${branch} has no commits past the start; worktree left in place"
  fi
  if ! branch_contained "$branch" "$base"; then
    die 5 "branch ${branch} is not merged into ${base}; worktree left in place"
  fi

  main=$(main_worktree) || die 5 "the main checkout could not be found; worktree left in place"
  cd "$main"
  if ! git worktree remove "$path"; then
    die 5 "git could not remove the worktree; worktree left in place"
  fi
  # -d refuses a squash: the commits are not ancestors. The content check
  # above already showed the branch adds nothing base does not have.
  if ! git branch -d "$branch" >/dev/null 2>&1; then
    if ! git branch -D "$branch" >/dev/null; then
      die 5 "branch ${branch} could not be deleted; the worktree is already gone"
    fi
  fi
  rm -f "$RECORD"
  rmdir "$RECORD_DIR" 2>/dev/null || true
  parent=$(dirname "$path")
  rmdir "$parent" 2>/dev/null || true
  rmdir "$(dirname "$parent")" 2>/dev/null || true
  say "worktree removed: ${path}"
}

main() {
  local command="${1:-}"
  [ $# -gt 0 ] || die 4 "unknown command"
  shift
  case "$command" in
    prepare) prepare "$@" ;;
    cleanup) cleanup "$@" ;;
    *) die 4 "unknown command" ;;
  esac
}

main "$@"
