# Two bounded Explorer correctness fixes —17December2026

Both runtime files were clean when this audit began. Only `src/win95lx/explorer/file_operations.py`, `src/win95lx/explorer/tree_model.py` and new `tests/test_explorer_smallwins.py` were changed. No shared dirty controls, Trash/Recent Documents, VM or host-network paths were touched.

1. Directory copying checked whether the target parent was lexically below the source. A symlink alias of the source bypassed that check, allowing copytree to enter the newly created target inside its own source. The guard now compares resolved source/parent paths, rejecting before target creation. The regression uses a temporary real alias and replaces the recursive copier with a sentinel so the negative test cannot run away; source data and target absence are checked.
2. Refresh replacing an expanded tree node after its link/blocked identity changed created an unloaded node while retaining its expanded flag. Right-arrow then saw an already-expanded node without children and could never request loading. Replacement now clears that stale expanded flag. The regression verifies old descendants are removed, Right creates a fresh load, an obsolete result is ignored and new children load correctly.

`private/filesystem-smallwins-20261217/before.log` records both new tests failing against the original code. `after.log` records both passing after the two one-line fixes. Existing relevant suites pass:13tree-model,7Explorer operations and10Edit commands, plus2new regressions =32passing tests. Initial mistaken filename patterns ran zero tests and are preserved but explicitly not counted. Accepted suite logs use `*-accepted.log`.

`receipt.json` seals the three changed file hashes; `runtime.patch` records the two runtime changes. These are filesystem/model correctness fixes, with no new historical Windows behavior or pixel-perfect UI claim. Root owns consolidation and any installed-guest delivery.
