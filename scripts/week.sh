#!/usr/bin/env bash
# Start (or switch to) the branch for a week:   ./scripts/week.sh 3
# It's branched from the latest official curriculum, so each week starts clean.
set -euo pipefail

UPSTREAM_URL="https://github.com/codejesse/Get-cracked-in-robotics.git"

if [[ $# -ne 1 || ! $1 =~ ^[0-9]+$ ]]; then
  echo "Usage: ./scripts/week.sh <week number>   e.g. ./scripts/week.sh 3" >&2
  exit 1
fi
cd "$(git rev-parse --show-toplevel)"

n=$(printf "%02d" "$((10#$1))")
branch="week-$n"

if [[ -n $(git status --porcelain) ]]; then
  echo "You have uncommitted changes. Commit them first:" >&2
  echo "  git add -A && git commit -m \"what you did\"" >&2
  exit 1
fi

# Track the official repo as "upstream" (your fork is "origin").
if ! git remote get-url upstream >/dev/null 2>&1; then
  if [[ "$(git remote get-url origin)" != "$UPSTREAM_URL" ]]; then
    git remote add upstream "$UPSTREAM_URL"
  fi
fi
remote=$(git remote get-url upstream >/dev/null 2>&1 && echo upstream || echo origin)
git fetch --quiet "$remote" main

if git show-ref --verify --quiet "refs/heads/$branch"; then
  git switch --quiet "$branch"
  echo "Switched to $branch."
elif git ls-remote --exit-code --heads origin "$branch" >/dev/null 2>&1; then
  git fetch --quiet origin "$branch"
  git switch --quiet -c "$branch" --track "origin/$branch"
  echo "Picked up $branch from your fork."
else
  git switch --quiet --no-track -c "$branch" "$remote/main"
  echo "Created $branch from the latest curriculum."
fi

folder=$(ls -d weeks/w"$n"-* 2>/dev/null | head -1 || true)
echo
[[ -n $folder ]] && echo "This week's folder: $folder/"
echo "Each day:   git add -A && git commit -m \"w$n dN: what you did\" && git push -u origin $branch"
echo "Then submit $branch once from the week $((10#$n)) page on the dashboard."
