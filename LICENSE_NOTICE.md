# License notice

This repository combines software, data and documentation. Each component is licensed as follows.

| Component | Paths | License |
|---|---|---|
| Source code written by the authors | `workflow/` (all `.py`), `python/`, `tests/`, `.github/workflows/` | **MIT** — see [LICENSE](LICENSE) |
| Author-generated data and numerical results | `results/`, `data/published/`, `data/profiles/`, `config/`, `checksums/`, `environment/` | **CC BY 4.0** — see [LICENSE-CC-BY-4.0.md](LICENSE-CC-BY-4.0.md) |
| Documentation | `README.md`, `docs/`, `CHANGELOG.md`, the per-directory `README.md` files, `CITATION.cff`, `citation.bib` | **CC BY 4.0** |
| Figures | `figures/` | **All rights reserved** until the associated article is published; the published figures may then be subject to the publisher's copyright and reuse terms. Every figure can be regenerated from the CC BY 4.0 data with the MIT-licensed scripts. |

## Third-party material

| Material | Origin | Terms |
|---|---|---|
| IEEE 33-bus feeder parameters (`workflow/code/ieee33_data.py`, `data/network/ieee33_*.csv`) | M. E. Baran and F. F. Wu, IEEE Trans. Power Delivery, 4(2), 1989 | published benchmark data, reproduced with attribution; not relicensed by the authors |
| IEEE 69-bus feeder parameters (`workflow/code/ieee69_data.py`, `data/network/ieee69_*.csv`) | MATPOWER `case69.m` (BSD 3-clause license), after Baran and Wu, IEEE Trans. Power Delivery, 4(1), 1989 | MATPOWER BSD 3-clause terms; attribution to the original publication |

The MIT license of `ieee33_data.py` and `ieee69_data.py` covers the authors' code (unit conversion, structure, comments), not the benchmark values themselves. No commercial software, solver binaries, license keys or publisher-owned files are included.

## How to attribute

Cite the associated article and the package version you used (see [CITATION.cff](CITATION.cff)).
