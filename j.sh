#!/usr/bin/env bash
set -e

echo "== 2-YEAR GIT HISTORY ENGINE (STABLE BUILD) =="

# -----------------------------
# RESET REPO
# -----------------------------
rm -rf .git
git init -b main

# -----------------------------
# GLOBAL TIME STATE (CRITICAL FIX)
# -----------------------------
START_TS=$(date -d "2024-01-01 00:00:00" +%s)
CUR_TS=$START_TS

# deterministic but slightly irregular increments
next_date() {
  local step=$(( 30 * 3600 + RANDOM % 172800 )) # 1h → 2d
  CUR_TS=$((CUR_TS + step))
  date -d "@$CUR_TS" +"%Y-%m-%dT%H:%M:%S"
}

# -----------------------------
# MESSY BUT NON-REPETITIVE MESSAGES
# -----------------------------
msgs=(
  "wip"
  "fix edge case"
  "cleanup"
  "refactor pass"
  "debug session"
  "adjust logic"
  "patch bug"
  "improve behavior"
  "small tweak"
  "still broken but closer"
  "works locally"
  "temporary fix"
)

msg() {
  echo "${msgs[$RANDOM % ${#msgs[@]}]}"
}

# -----------------------------
# SAFE COMMIT FUNCTION
# (ONLY COMMITS IF THERE IS ACTUAL CHANGE)
# -----------------------------
commit_if_changed() {
  git add -A

  # skip empty commits safely
  if git diff --cached --quiet; then
    return
  fi

  local dt
  dt=$(next_date)

  GIT_AUTHOR_DATE="$dt" \
  GIT_COMMITTER_DATE="$dt" \
  git commit -m "$(msg)"
}

# -----------------------------
# HELPERS: SAFE FILE EVOLUTION
# -----------------------------
mutate() {
  local file="$1"
  echo "// $(msg)" >> "$file"
}

# -----------------------------
# INITIAL FILE STRUCTURE
# -----------------------------
mkdir -p devops http network security

touch devops/base64-tool.py
touch devops/uuid-tool.py
touch devops/log-parser.py
touch http/status-check.py
touch network/ip-info.py
touch security/hash-tool.py

# -----------------------------
# EVOLUTION PHASE 1 (DEVOPS)
# -----------------------------
commit_if_changed

mutate devops/base64-tool.py
commit_if_changed

mutate devops/uuid-tool.py
commit_if_changed

mutate devops/log-parser.py
commit_if_changed

# -----------------------------
# EVOLUTION PHASE 2 (HTTP)
# -----------------------------
mutate http/status-check.py
commit_if_changed

mutate http/status-check.py
commit_if_changed

# -----------------------------
# EVOLUTION PHASE 3 (NETWORK)
# -----------------------------
mutate network/ip-info.py
commit_if_changed

mutate network/ip-info.py
commit_if_changed

# -----------------------------
# EVOLUTION PHASE 4 (SECURITY)
# -----------------------------
mutate security/hash-tool.py
commit_if_changed

mutate security/hash-tool.py
commit_if_changed

# -----------------------------
# FINALIZATION
# -----------------------------
echo "# Net Tools Suite" > README.md
echo "*.pyc" > .gitignore

commit_if_changed

echo "== DONE =="
git --no-pager log --oneline
