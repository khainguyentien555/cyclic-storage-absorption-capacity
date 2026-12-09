# License notice

**Current status (v1.0.0): all rights reserved.** No open-source or open-data license has yet been granted for the material in this repository. Being able to view a repository on GitHub does not by itself grant permission to copy, modify or redistribute its contents.

Until a license is added:

* You may read and run the code to verify the results of the associated article.
* Please contact the authors before reusing or redistributing any part of this repository.
* Please cite the associated article and the package version when you refer to it.

## Third-party material

| Material | Origin | Terms |
|---|---|---|
| IEEE 33-bus feeder parameters (`workflow/code/ieee33_data.py`, `data/network/ieee33_*.csv`) | M. E. Baran and F. F. Wu, IEEE Trans. Power Delivery, 4(2), 1989 | published benchmark data, reproduced with attribution |
| IEEE 69-bus feeder parameters (`workflow/code/ieee69_data.py`, `data/network/ieee69_*.csv`) | MATPOWER `case69.m` (BSD 3-clause license), after Baran and Wu, IEEE Trans. Power Delivery, 4(1), 1989 | MATPOWER BSD 3-clause terms; attribution to the original publication |

No commercial software, solver binaries, license keys or publisher-owned files are included.

## Intended licensing (requires approval by all co-authors and institutions)

| Component | Proposed license |
|---|---|
| Source code (`workflow/`, `python/`, `tests/`) | MIT or BSD-3-Clause |
| Author-generated data and numerical results (`results/`, `data/published/`) | CC BY 4.0 |
| Documentation and author-created figures | CC BY 4.0, subject to the publisher's terms for figures that appear in the published article |

When approved, add a `LICENSE` file (and, if components are licensed differently, a per-directory note) and update this notice.
