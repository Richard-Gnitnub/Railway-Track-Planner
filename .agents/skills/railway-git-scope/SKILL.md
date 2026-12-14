---
name: railway-git-scope
description: Keep Railway Track Planner branches, commits and pull requests scoped to one reviewable outcome. Use when choosing a checkout, changing or staging files, opening or extending a pull request, merging an approved request, or syncing main.
---

# Scope Railway Track Planner changes

## Set the boundary

- Identify the requested outcome, target branch, checkout, worktrees and pre-existing edits. Use `git status --short --branch` and `git worktree list`. Fetch the target before branching, publishing, merging or syncing. Record its Git commit. For a layout change, recover the accepted source hash separately using [railway-layout-context](../railway-layout-context/SKILL.md).
- Start an independently reviewable outcome on a topic branch from the current target, normally `origin/main`. Keep the implementation, directly related tests and necessary evidence together. Extend an open pull request for corrections to its outcome or an explicitly agreed addition. A clean checkout can still carry commits from an earlier task.
- Reuse a clean, suitable worktree when available. Preserve existing changes and isolate the new work when they overlap. Give parallel contributors distinct file ownership, then review the combined diff.

## Keep the diff focused

- Keep Maryport, Barrow and synthetic examples independent. Playbook edits can update their diagrams and index. Changes to accepted layout geometry, the planner kernel or TrackTemplate need their own justification in the requested outcome. TrackTemplate owns detailed drawings and CAD.
- Keep routine outputs in the ignored `build/` directory. Include generated diagrams, regression fixtures or native evidence only when the task calls for a tracked artifact. Preserve existing accepted sources and their provenance.
- Stage named paths or hunks. Inspect `git diff --cached --name-status`, `git diff --cached` and `git diff --cached --check`. Before publishing, review the full `git diff <target>...HEAD` and `git log <target>..HEAD`. Check unstaged changes separately. If the comparison includes unrelated inherited work, move the intended changes to a branch from the correct target.

## Verify, merge and sync

- Run `./scripts/check.sh` on the committed candidate. Record the checked commit and confirm the pull request lists that exact head with a passing `regression` check.
- Merge the pull request covered by the owner’s request. Recheck its target, mergeability, head and required checks. Use the expected head SHA on the merge call. Accepted-layout promotion still requires its own owner decision tied to the exact candidate hash.
- After merging, fetch and fast-forward the local target. Verify its HEAD matches the remote target and contains the merge result. If a fast-forward is blocked, preserve the checkout and report the specific divergence. Treat branch and worktree cleanup as separate from a merge and sync.

Report the pull request, checked commit, scope and any unresolved checks or unrelated work left in the checkout.
