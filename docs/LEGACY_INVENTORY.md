# Legacy Branch and Regression Inventory

**Repository:** Mohammad8917/MetaTrader-5.1  
**Inventory purpose:** Preserve legacy refs and regression evidence before cleanup. This is an inventory, not authorization to delete, merge, or rewrite anything.

## 1. Reference baseline

- `main` SHA: `7dbd78d19e6418d692f8de6bfbf290ed9de8138e`.
- Baseline `main` contains the eight documentation files identified in the project baseline; it has no tracked production source, executable test suite, or CI workflow.
- PR #1 is merged at `b43bb9912a23ee93ca3d756bbf705032236b09ca`.
- PR #2 is merged at `7dbd78d19e6418d692f8de6bfbf290ed9de8138e`.

## 2. Live reference refresh — 2026-12-09

**Snapshot commit:** `${parent}`  
**Main baseline:** `7dbd78d19e6418d692f8de6bfbf290ed9de8138e`  
**Current candidate exact-head CI:** Push run [48250828515](https://github.com/Mohammad8917/MetaTrader-5.1/actions/runs/48250828515) and PR run [48250837894](https://github.com/Mohammad8917/MetaTrader-5.1/actions/runs/48250837894), both SUCCESS on the snapshot SHA; 66 pytest tests passed on the Ubuntu quality job.

### 2.1 Current branches

Exactly five branch refs were returned by GitHub:

| Branch | Snapshot SHA | Compare to main | Protection |
|---|---|---:|---|
| `main` | `7dbd78d19e6418d692f8de6bfbf290ed9de8138e` | baseline | false |
| `planning/ten-file-implementation-roadmap` | same as main | 0 ahead / 0 behind | false |
| `governance/modular-single-responsibility` | `70c2d869afa17010f635190d922e1af6823fc4f3` | 2 ahead / 28 behind | false |
| `engineering/stage0-architecture-gates-20261207` | `72bef1e780eb94dcad26e43f8e8efb859ddd85dc` | 68 ahead / 0 behind | false |
| `engineering/stage0-review-candidate-20261207` | `${parent}` | 122 ahead / 0 behind | false |

The review candidate is not a fast-forward continuation of the historical architecture-gates branch: candidate-versus-architecture-gates comparison reports 122 commits ahead and 68 behind. Candidate-versus-governance comparison reports 150 ahead and 2 behind. Preserve both historical branches; do not merge, delete, or rewrite them as cleanup shortcuts.

The planning branch is an exact-main duplicate. Its deletion remains subject to explicit owner approval.

### 2.2 Current pull requests

- PR #3 is Open, Draft, Unmerged, targets `main`, and GitHub reports `mergeable=true`. It contains 31 changed files. No independent review or review thread is recorded.
- PR #2 is merged.
- PR #1 is merged.
- The all-state PR listing returned exactly these three PRs; no other open PR was present.

### 2.3 Enforcement state

- GitHub reports `main.protected=false`.
- All five branch objects report `protected=false`.
- The live repository rulesets endpoint returns an empty array.
- Therefore, the required review/check enforcement is not active. Documentation and CI execution on the review branch do not prevent a direct push or unreviewed merge to `main`.

### 2.4 Legacy regression and cleanup conclusion

- No executable legacy test suite was found in the baseline main, planning branch, or governance branch inventories. This is `NO_EXECUTABLE_LEGACY_TESTS_FOUND`, not a passing regression suite.
- The planning branch is the only exact-main duplicate; it remains a deletion candidate only after explicit owner approval.
- The governance branch has two unique documentation commits and is 28 commits behind main; preserve it.
- The architecture-gates branch has unique/divergent history and remains preserved.
- No branch, PR, commit, test, source file, or historical artifact was deleted, force-pushed, merged, or rewritten during this refresh.

**Stop rule:** refresh this inventory immediately before any eventual cleanup. Any new ref or PR invalidates this snapshot. No cleanup is authorized by this inventory.
