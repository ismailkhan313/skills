#!/usr/bin/env bash
# List every git repo under a root that has uncommitted changes or unpushed commits.
# Usage: scan.sh [root]   (default: ~/Workspace)
root="${1:-$HOME/Workspace}"
find "$root" -maxdepth 4 -name .git -not -path '*/node_modules/*' 2>/dev/null | sort | while read -r g; do
  d="$(dirname "$g")"
  changes="$(git -C "$d" status --porcelain 2>/dev/null)"
  branch="$(git -C "$d" status -sb 2>/dev/null | head -1)"
  remote="$(git -C "$d" remote | head -1)"
  if [ -n "$changes" ] || echo "$branch" | grep -q 'ahead'; then
    echo "== $d  [$branch]  remote: ${remote:-none}"
    [ -n "$changes" ] && echo "$changes" | head -20
    n=$(printf '%s\n' "$changes" | grep -c . )
    [ "$n" -gt 20 ] && echo "   … $n changes in all"
  fi
done
