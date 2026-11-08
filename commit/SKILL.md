---
name: commit
description: Commit and push every git repo under ~/Workspace that has uncommitted changes or unpushed commits, each with a message describing its own changes, then report a table. Use when the user types /commit or asks to "commit and push all repos" or "commit everything in the workspace".
---

# Commit all workspace repos

The user has already authorized this: commit **all** changes in every repo
that has them (edits, new files, deletions), then push. Don't ask first.

1. **Scan.** Run `bash <this skill's folder>/scripts/scan.sh` (an optional
   argument names another root). It lists each repo with changes or
   unpushed commits, its branch line, and whether it has a remote.
   Nothing listed → say so and stop.

2. **Each repo**, one at a time:
   1. Look at what changed (`git -C <repo> status --porcelain`,
      `git -C <repo> diff --stat`) so the message is accurate.
   2. **Generated clutter** (`__pycache__/`, `.DS_Store`, `node_modules/`,
      `*.pyc`, build output) is ignored, not committed: add it to the
      repo's `.gitignore` and commit that instead.
   3. If the repo's own `CLAUDE.md` / `AGENT.md` sets a commit-message
      format, follow it. Otherwise write one short line saying what
      changed (`writings: revised Mana thesis; removed Madinah Book 1`).
   4. `git -C <repo> add -A && git -C <repo> commit -m "<message>"`, with
      the attribution lines the session asks for.
   5. Push if the repo has a remote (`git -C <repo> push`; for a branch with
      no upstream, `git push -u origin <branch>`). No remote → leave it
      committed and note it.
   6. If the push is rejected because the remote is ahead, run
      `git pull --rebase` and push again. On a conflict, stop for that repo
      (`git rebase --abort`), and report it. Never force-push.

3. **Report** one table: repo, what was committed (short), commit hash,
   pushed (yes / no remote / failed: why). Mention any repo skipped and why.
