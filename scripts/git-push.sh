#!/usr/bin/env bash
set -euo pipefail

# Usage: set env variables before invoking
# GIT_REMOTE - URL of your GitHub repository (e.g. https://github.com/username/repo.git)
# GIT_BRANCH - branch to push to (default: main)
# GIT_USER_NAME, GIT_USER_EMAIL - commit author identity; optional

GIT_BRANCH=${GIT_BRANCH:-main}

if [ -z "${GIT_REMOTE:-}" ]; then
  echo "Please set GIT_REMOTE environment variable. Example:"
  echo "  export GIT_REMOTE=https://github.com/username/repo.git"
  exit 1
fi

if [ -n "${GIT_USER_NAME:-}" ]; then
  git config user.name "$GIT_USER_NAME"
fi
if [ -n "${GIT_USER_EMAIL:-}" ]; then
  git config user.email "$GIT_USER_EMAIL"
fi

git add -A
git commit -m "chore: update docs and example scripts" || true
git remote remove origin 2>/dev/null || true
git remote add origin "$GIT_REMOTE"
git push -u origin "$GIT_BRANCH"

echo "Pushed to $GIT_REMOTE ($GIT_BRANCH)" 
