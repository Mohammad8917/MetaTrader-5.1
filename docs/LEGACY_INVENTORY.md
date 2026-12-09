# Legacy Branch and Regression Inventory

**Repository:** Mohammad8917/MetaTrader-5.1  
**Inventory date:** 2026-12-07  
**Purpose:** Record old refs and tests before any cleanup. This is an inventory, not authorization to delete or merge anything.

## 1. Reference baseline

- `main` SHA: `7dbd78d19e6418d692f8de6bfbf290ed9de8138e`.
- The baseline main tree contains eight documentation files only; it has no tracked production source, executable test suite, or CI workflow.
- PR #1, `Define single-responsibility and low-coupling architecture rules`, is merged at `b43bb9912a23ee93ca3d756bbf705032236b09ca`.
- PR #2, `Govern chart-native analyst architecture and zero-divergence batch delivery`, is merged at `7dbd78d19e6418d692f8de6bfbf290ed9de8138e`.
- No open PRs were present at inventory time.

## 2. Branch inventory

| Branch | Ref state | Content and disposition |
|---|---|---|
| `planning/ten-file-implementation-roadmap` | Exact same SHA as main; 0 ahead / 0 behind | No unique commit or unique tree content. Candidate for retirement only after final owner approval. |
| `governance/modular-single-responsibility` | Head `70c2d869afa17010f635190d922e1af6823fc4f3`; 2 ahead / 28 behind main | Two unique documentation commits; four tracked files only. Do not merge this stale branch. Retain as historical evidence until an explicit owner decision. |
| `engineering/stage0-architecture-gates-20261207` | 68 commits ahead / 0 behind at inventory time | Contains the Stage 0 support implementation and its granular work history. Retain until the clean review candidate is accepted and evidence is preserved. |

The two unique commits on the governance branch are:

1. `03bc5686a82d6c70cca28c4c67407e422f59cbea` — `docs: define modular ownership and dependency governance`
2. `70c2d869afa17010f635190d922e1af6823fc4f3` — `docs: render repository tree correctly and record architecture risk decisions`

The governance branch's README still identifies the project as `MT5-INTELLIGENCE`. Its architecture, dependency and responsibility documents are older snapshots than the corresponding current-main documents. Its four tracked files are README and the three governance documents; it contains no tracked source or test files. Do not merge its stale README or overwrite the evolved main documents.

## 3. Legacy test inventory

- No executable legacy test files were found in the baseline main tree, the planning branch tree, or the governance branch tree.
- The old README contains planned test-path names such as decision-trace and chart-layer tests. Those names are target-tree declarations, not tracked test implementations.
- The current target tree retains the corresponding planned production concepts `signals/decision_trace.py` and `chart/layers.py`, and planned test paths under `tests/signals` and `tests/chart`. They are not currently implemented or tracked.
- The 29 passing tests in the Stage 0 candidate are new governance/schema tests. They are not legacy regression tests and must not be reported as such.

**Regression result:** `NO_EXECUTABLE_LEGACY_TESTS_FOUND`. There is no old executable test suite to run; this is an inventory finding, not a PASS of legacy behavior.

## 4. Cleanup disposition

1. Do not delete either legacy branch during Stage 0 implementation.
2. The planning branch may be deleted only after final owner approval because it is exactly equal to main.
3. Keep the governance branch as archival evidence until the owner decides whether to retain it permanently or create a durable archival reference before deletion. Its unique commits must not be silently discarded.
4. Do not remove planned `decision_trace` or `chart/layers` concepts merely because they appeared in an older README; they remain in the current production target inventory.
5. No legacy tests are authorized for deletion because none were found as tracked executable files.
6. Re-run the branch/PR/tree inventory immediately before final cleanup. A later branch or PR can change this record.

No branch, commit, test, source file, or historical evidence was deleted or rewritten during this inventory.


## 5. Live reference refresh — 2026-12-09

**Snapshot commit:** `f4a4183fd36071dffe9e41406510f255962fda80`  
**Main baseline:** `7dbd78d19e6418d692f8de6bfbf290ed9de8138e`

The live GitHub inventory was refreshed. It supersedes the 2026-12-07 branch-count and PR-state observations above; it does not authorize cleanup.

### 5.1 Current branches

Exactly five branch refs were returned:

| Branch | Snapshot SHA | Compare to main | Disposition |
|---|---|---:|---|
| `main` | `7dbd78d19e6418d692f8de6bfbf290ed9de8138e` | baseline | Unchanged; unprotected |
| `planning/ten-file-implementation-roadmap` | same as main | 0 ahead / 0 behind | Exact duplicate of main; deletion still requires owner approval |
| `governance/modular-single-responsibility` | `70c2d869afa17010f635190d922e1af6823fc4f3` | 2 ahead / 28 behind | Divergent historical governance branch; preserve |
| `engineering/stage0-architecture-gates-20261207` | `72bef1e780eb94dcad26e43f8e8efb859ddd85dc` | 68 ahead / 0 behind | Historical Stage 0 branch; preserve |
| `engineering/stage0-review-candidate-20261207` | `f4a4183fd36071dffe9e41406510f255962fda80` | 116 ahead / 0 behind | Current PR #3 candidate |

The current review candidate and the historical architecture-gates branch are **diverged**, not a simple fast-forward relationship: comparing the review candidate against the architecture-gates branch reports 116 commits ahead and 68 behind. Do not delete, merge, or rewrite either branch as a cleanup shortcut.

### 5.2 Current pull requests

- PR #3 is Open, Draft, Unmerged, targets `main`, and has `mergeable=true`. No PR review is recorded.
- PR #2 is merged; PR #1 is merged.
- No other pull request was returned by the all-state PR listing.

### 5.3 Enforcement state

- GitHub reports `main.protected=false`.
- All five branch objects report `protected=false`.
- The repository rulesets endpoint returns an empty list.
- Therefore, the required review/check enforcement is still not active. The policy document is not a substitute for an effective ruleset.

### 5.4 Legacy regression and cleanup conclusion

- No executable legacy test suite was found in the baseline main, planning, or governance branch inventories. This remains `NO_EXECUTABLE_LEGACY_TESTS_FOUND`, not a passing regression suite.
- The planning branch is the only exact-main duplicate. It remains a deletion candidate only after explicit owner approval.
- The governance and architecture-gates branches contain unique/divergent history and remain preserved.
- No branch, PR, commit, test, source file, or historical artifact was deleted, force-pushed, merged, or rewritten during this refresh.

**Stop rule:** refresh this inventory again immediately before any eventual cleanup. Any new ref or PR invalidates the snapshot.
