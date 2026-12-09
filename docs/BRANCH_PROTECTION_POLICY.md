# Main Branch Protection Policy

**Repository:** Mohammad8917/MetaTrader-5.1  
**Scope:** `main` only  
**Status:** Required configuration; not currently enforced

## 1. Observed state — 2026-12-09

- GitHub reports `main.protected = false`.
- The repository has no active rulesets (live rulesets listing returned an empty array).
- The current inventory contains five branches; all five report `protected = false`.
- CI runs on the engineering branch, but the repository currently does not enforce those checks as merge requirements.
- Therefore, the zero-divergence and evidence gates are documented and tested in CI, but a repository administrator can still bypass them by pushing or merging without the required controls.

## 2. Required ruleset

Create a branch ruleset targeting the exact branch name `main` with these settings:

1. Require a pull request before merging.
2. Require at least one approval from a reviewer other than the author.
3. Dismiss stale approvals when new commits are pushed.
4. Require all review conversations to be resolved.
5. Require the branch to be up to date before merging (strict status-check policy).
6. Require these exact checks:
   - `Python 3.13.17 quality (Ubuntu)`
   - `MetaTrader5 CPython 3.13 Windows wheel`
   - `Secret scanning`
7. Block force pushes and branch deletion.
8. Do not configure a bypass actor for ordinary contributors or automation.
9. Do not permit direct pushes to `main`; all project changes enter through reviewed PRs.

Do not require linear history as a substitute for review or evidence. The project may use merge commits where its history policy requires them.

## 3. Verification after configuration

A repository administrator must verify all of the following:

- GitHub reports `main.protected = true` or shows the active ruleset targeting `main`.
- The three required status checks are selectable and required, not merely visible in Actions.
- A PR with a failing or pending required check cannot merge.
- A PR without the required independent approval cannot merge.
- Force-push and branch deletion are blocked.
- No unintended bypass actors are present.

Record the ruleset ID/name, effective settings, verification date and verifier in the project evidence register.

## 4. Owner action and stop rule

The available repository connection can inspect protection state but cannot create or change repository rulesets. A repository owner/admin must configure this policy in GitHub **Settings → Rules → Rulesets** (or the equivalent branch protection settings).

Until the configuration is verified, `main` is not protected and Stage 0 must not be declared fully closed. No production Batch 01 may start on the assumption that CI checks are enforced.
