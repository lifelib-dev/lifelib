# Runs: the commands behind the tables-only figures

The scripts that produce the figures in `sech/CASE-ALL.md`, `sech/BLOCKS.md` and `CASE-MYGA.md`. They call the
harness one level up (`sech.py`, `cellwise.py`, `blocks*.py`, `cellcost.py`, `domaingrid.py`, `signatures.py`) and
read and write a work directory, `$SECH_WORK`. Raw logs and builds stay there; none is kept in the repository.

## Environment

`$SECH_WORK/env.sh` sets the variables; `env.example.sh` here is the template.

| variable | what |
|---|---|
| `SECH_REPO` | this repository's checkout |
| `SECH_PRODUCTS` | lifelib-products main `4de4d352`, its `lifelib/libraries` (the released `X_SEC` models, their inputs, `sample_sec.py` and `spec_sec.py`) |
| `SECH_BRANCH` | `$SECH_REPO/lifelib/libraries` (the `X_SECH` texts, `sample_sech.py`, `values_map.json`) |
| `SECH_PY` | free-threaded CPython 3.14 with Cython 3.3, pandas, numpy, valgrind on the path |
| `SECH_PROBE` | a scratch directory for the probe library `sech.py` builds |
| `SECH_SE` | the SE texts, only for `sech.py count`'s SE columns |
| `SECH_TREES` | compiler trees, each a directory with `modelx-cython/` and `modelx/` |
| `MODELX_CYTHON_GIT` | a clone of modelx-cython, for `pass_all.sh` |
| `COMPILER` | tree: modelx-cython `bc55fdd56ad9`, modelx `f83a55a0` (the figures of the pages) |
| `REFERENCE` | tree: modelx-cython `eb7fcc4`, modelx `fec516d` (the released text's reference compiler) |
| `PROPOSED` | the tree whose modelx `domaingrid.py` loads, `$COMPILER` |
| `DV01_SEC_SRC` | a checkout of this repository's `dv01_sec` base (the branch with `run_dv01_sec.py`) |
| `H` | `$SECH_REPO/sech/harness/sech.py` |

The released models are staged from `SECH_PRODUCTS`: `sech.py` copies a released product folder (inputs,
`sample_sec.py`, `spec_sec.py`) and adds `X_SECH`, `sample_sech.py` and `values_map.json` from `SECH_BRANCH`.

## Scripts

- `pass_all.sh HASH`: every model on one modelx-cython commit; `accept_one.sh MODEL` is one model of it (values,
  build, check, compiled = live, instructions of both texts, sites).
- `grid_all.sh`: the domain grid of every model, and MYGA's far grid; `grid_figures.py` summarises the grids.
- `sizes.py MODEL ...`: code lines and cells of both texts per Space.
- `final_figures.py PASS_DIR OUT.json OUT.md`: the model table of `sech/CASE-ALL.md` from a pass, the sizes and the
  grid summary.
- `blocks_md.py` one level up gives the bucket tables and the override list of `sech/BLOCKS.md`; `signatures.py
  sech/SIGNATURES.md` writes that page.
- `cellcost.py BUILD DUMP` one level up gives each cell's own instructions in a callgrind dump of a pass
  (`w/MODEL/ir_a.cg.1`, `rel/MODEL/ir_a.cg.1`), for section 4 of `sech/CASE-ALL.md`.
- `dv01_equal.sh`, with `dv01_compare.py`: `dv01_sech` against `dv01_sec` on the shipped book, live and compiled.
- `celldiff.py MODEL NAME ...`: one cell's released and tables-only text side by side; `edges.py MODEL ...`: released
  call edges the tables-only text no longer has; `restore.py MODEL SPACE NAME ...`: takes named items from the
  released text into `X_SECH`.
