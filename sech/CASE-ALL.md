# Tables-only SEC texts: all nineteen models

Each released `X_SEC` model in lifelib-products (main, `4de4d352`) has a text `X_SECH` on this branch, in the product
folder that holds the released model (the seven UK released models are in lifelib-products only). The text is **the
released `X_SEC` text with table improvements only**: the released text is the baseline, and only the way a value is
read from a table or from the policy's row changes. The changes fall in six kinds, the buckets of `sech/BLOCKS.md`:
1. a policy attribute read from the policy's row, `model_point()["x"]`, with the projection keyed by `point_id`;
2. a released code or flag accessor that decodes the row's text once per policy;
3. a keyed table read, `.loc[key, col]`;
4. a membership test, `key in index`;
5. a step lookup, `index.asof`;
6. a per-policy sub-table, and a loop over its index.

Everything else is the released text: the cell names and signatures, the integer constants for labels and every
caller's comparison of them, the released helper cells (per-key readers such as `mort_rate_at(a)`, per-policy
accessors such as `recovery_code()`), the hand loops and adds, the year-step `*_py` chains, the split cells, the
refusals and their messages. Where a released cell mixes a table read with anything else, only the read changes.
MYGA is the worked example (`lifelib/libraries/uslib/products/fixed_deferred_annuity/CASE-MYGA.md`).

## Summary

- **Cost.** Instructions per projection of the tables-only text over the released text, both built on the same
  compiler, ratio (b): 0.948–1.115. ten models are within 2% either way, six are more than 2% below; above 2%:
  VA 1.115, RILA 1.065, MYGA 1.030 (section 4).
- **Equality.** In all nineteen models the tables-only text gives values bit-identical to the released model's, in
  modelx (13,451,333 values), and the compiled text gives the live text's values bit for bit, cell by cell
  (13,452,026 values compared by `sech/harness/cellwise.py`).
- **Checks.** The strict table-read switch passes in every build; no pandas call runs in the measured loop; the only
  translate warnings are the spec cache-size warnings the released builds share (VUL 2, RILA 4). No cell has more
  vector sites or lowered reductions than the released text on the same compiler.
- **Only table improvements.** Every remaining difference from the released text is in buckets 1 to 6; no cell is
  re-signatured, no released constant is left unused, and every released cell is present except `point_id()` (now
  the `point_id` Reference) and two declared removals (`sech/SIGNATURES.md`).
- **Domain.** A grid of 12,722,247 direct calls, on the committed tables and doctored copies of each (a key below,
  beyond, a gap, the rows in reverse order), finds no difference from the released models outside listed array
  accidents (section 3).
- **API change.** The projection is keyed by the policy's label, `Projection[point_id]` (the Space's parameter
  `point_id`, default 1), where the released model keys it by row position, `Projection[idx]` (default 0).
- **Size.** `Data`: released 12,016 code lines in 1,072 cells, tables-only 8,381 in 414. `Projection`: 15,802 in
  2,579, and 16,020 in 2,570.

## 1. The models

Built from the texts of this branch on the compiler modelx-cython `bc55fdd56ad992984c1b45dca4c5b7f7d89c3d26` with modelx
`f83a55a0ca3b7f15896184234f2b8fd06a1da215`; the released text built on the same compiler. The modelx-cython branch
`pr/tables` (`f4b9416c31578c34e8d03eada71d16fb347da8e0`) carries this compiler's code on the Collect commit `0cb1cb7`,
with comments, documentation and test names changed.

| model | Data lines/cells: released → tables-only | Projection lines/cells: released → tables-only | values bit-identical | compiled = live, values compared cell by cell | translate warnings | strict exit | released, instructions per projection | tables-only | ratio (b) | grid: calls, different | array accidents |
|---|---|---|---:|---:|---:|---:|---:|---:|---:|---|---|
| Term_US | 242/29 → 211/21 | 268/64 → 269/63 | 118,669 | 118,693 | 0 | 0 | 998,554 | 946,657 | **0.948** | 142,157, 0 | 0 |
| ULB_UK | 297/28 → 231/12 | 546/89 → 549/88 | 219,113 | 219,125 | 0 | 0 | 1,019,369 | 1,002,034 | **0.983** | 251,638, 0 | 0 |
| CI_UK | 407/31 → 332/13 | 648/80 → 646/79 | 176,517 | 176,573 | 0 | 0 | 933,592 | 934,966 | **1.001** | 295,595, 0 | 82 ³ |
| WholeLife_US | 545/49 → 396/28 | 550/118 → 571/117 | 751,367 | 751,477 | 0 | 0 | 1,925,520 | 1,886,952 | **0.980** | 626,591, 0 | 0 |
| Term_UK | 543/45 → 410/17 | 531/91 → 530/90 | 154,904 | 154,918 | 0 | 0 | 833,711 | 819,075 | **0.982** | 352,807, 0 | 94 ³ |
| SPIA_US | 674/70 → 262/12 | 590/98 → 609/97 | 545,020 | 545,042 | 0 | 0 | 2,434,058 | 2,400,064 | **0.986** | 396,205, 0 | 0 |
| WOL_UK | 435/30 → 379/16 | 693/85 → 691/84 | 440,192 | 440,209 | 0 | 0 | 1,818,844 | 1,774,660 | **0.976** | 236,567, 0 | 0 |
| UL_US | 609/53 → 484/27 | 567/136 → 579/137 | 575,911 | 575,965 | 0 | 0 | 2,659,121 | 2,594,236 | **0.976** | 453,827, 0 | 0 |
| IP_UK | 562/41 → 433/21 | 772/89 → 795/87 | 1,025,103 | 1,025,160 | 0 | 0 | 12,142,452 | 12,272,453 | **1.011** | 470,385, 0 | 0 |
| PA_UK | 604/59 → 295/11 | 798/100 → 816/99 | 494,934 | 494,957 | 0 | 0 | 1,680,437 | 1,645,527 | **0.979** | 308,649, 0 | 0 |
| ULSG_US | 600/56 → 421/23 | 794/165 → 808/163 | 538,547 | 538,556 | 0 | 0 | 3,022,709 | 2,985,078 | **0.988** | 600,040, 0 | 0 |
| WP_UK | 399/33 → 340/17 | 1,134/124 → 1,132/123 | 680,672 | 680,696 | 0 | 0 | 2,049,350 | 2,059,907 | **1.005** | 528,625, 0 | 0 |
| VUL_US | 787/65 → 626/37 | 897/181 → 915/184 | 821,281 | 821,344 | 2 ¹ | 0 | 5,882,792 | 5,717,794 | **0.972** | 1,006,490, 0 | 0 |
| DIA_US | 1,093/93 → 622/18 | 1,110/154 → 1,138/154 | 846,033 | 846,071 | 0 | 0 | 2,357,791 | 2,314,032 | **0.981** | 810,957, 0 | 54 ⁴ |
| IUL_US | 740/68 → 547/28 | 1,070/202 → 1,087/203 | 1,708,114 | 1,708,150 | 0 | 0 | 9,323,111 | 9,204,420 | **0.987** | 762,500, 0 | 0 |
| FIA_US | 820/76 → 602/27 | 1,215/200 → 1,226/199 | 1,258,792 | 1,258,810 | 0 | 0 | 2,855,138 | 2,846,573 | **0.997** | 1,084,981, 0 | 0 |
| VA_US | 1,076/90 → 756/36 | 1,385/241 → 1,410/240 | 1,863,496 | 1,863,519 | 0 | 0 | 4,013,349 | 4,473,930 | **1.115** | 1,768,362, 0 | 0 |
| RILA_US | 877/81 → 528/23 | 1,436/202 → 1,447/202 | 606,479 | 606,527 | 4 ¹ | 0 | 3,485,693 | 3,712,075 | **1.065** | 1,653,634, 0 | 0 |
| MYGA_US | 706/75 → 506/27 | 798/160 → 802/161 | 626,189 | 626,234 | 0 | 0 | 2,340,289 | 2,409,375 | **1.030** | 972,237, 0 | 0 ⁵ |
| **all 19** | | | 13,451,333 | 13,452,026 | | | | | 0.948–1.115 | 12,722,247, 0 | |

How each figure was taken:
- **Lines and cells.** Code lines: docstrings, comments and blank lines are left out, and a cell's lines include its
  `def`.
- **Values** (`sech.py values`). Every value the released model caches when it projects each committed point
  (`net_cf` over the frame and every `result_*` and `check_*` cell) is compared with the tables-only text's value of
  the same cell at the same arguments, both live in modelx, bit for bit. A released cell the text does not have fails
  the comparison unless it is a parameterless cell that became a Reference (`point_id`, compared by value) or is
  listed as removed, with the reason, in the product's `values_map.json` (IP `inception_schedule`, ULSG
  `coi_rate_first_age`, each covered through its callers).
- **Compiled = live** (`cellwise.py`). Every value the live tables-only text caches on the committed points is
  compared with the compiled build's value of the same cell at the same arguments, bit for bit (both NaN equal).
- **Instructions** (`sech.py ir`). Per projection, under callgrind, 15 passes of the committed points, two concurrent
  counts, mean of the two. Ratio (b) is the tables-only text over the released text on the same compiler.
- **Grid** (`domaingrid.py`), section 3.

¹ Spec cache-size warnings, identical in the released build: the unchanged `spec_sec.py` gives VUL's
`sa_pricing_pp_at` (1465 × 9 × 9) and RILA's `opt_component_at` and `opt_component_pp` (1203 × 7 × 9) a window above
the dense limit, so their values are kept in the hash store.

³ ⁴ ⁵ Section 3.

## 2. What changed, by bucket

`sech/harness/blocks.py` classes every cell and Reference that differs from the released text; the per-model tables
and the override list are in `sech/BLOCKS.md`.

Lines and cells are the change from the released text, summed over the nineteen models.

| bucket | Data lines | Data cells | Projection lines | Projection cells | items | models |
|---|---:|---:|---:|---:|---:|---|
| 1 row attribute read | -1,804 | -395 | -3 | -13 | 1041 | 19 |
| 2 text decode from the row | -362 | -120 | +81 | +0 | 226 | 18 |
| 3 keyed table read | -653 | -47 | +79 | +3 | 260 | 19 |
| 4 membership | -488 | -78 | +16 | -1 | 116 | 15 |
| 5 step lookup (asof) | -131 | -7 | +4 | +2 | 11 | 2: RILA_US, MYGA_US |
| 6 per-policy sub-table / prefix view | -197 | -11 | +41 | +0 | 37 | 4: IP_UK, DIA_US, FIA_US, VA_US |
| 7 vectors (list cells) | | | | | 0 | none |
| 8 generators and reductions | | | | | 0 | none |
| 9 tuple / multi-value cells | | | | | 0 | none |
| B SE spelling | | | | | 0 | none |
| C domain rule | | | | | 0 | none |
| E other | | | | | 0 | none |

Totals: `Data` 12,016 → 8,381 code lines and 1,072 → 414 cells; `Projection` 15,802 → 16,020 lines and 2,579 → 2,570 cells. Each model's buckets sum to its change exactly. 237 items carry an override of the rules' class, each with a one-line note (`sech/harness/blocks_overrides/`).

Most of the change is in `Data`: the per-policy attribute vectors (bucket 1), the decoded vectors (2), the padded
lookup arrays with their extents and bounds (3), the counts and extents that guarded them (4), and the stepped
arrays (5, 6) are gone. `Projection` changes by about as many lines as it loses: a cell that read a vector by
position reads the row or the table instead.

**Released helpers kept.** Where the released text has a cached helper cell, the tables-only text keeps it, with its
name, signature and callers, and only its read changed: MYGA `mort_rate_at(a)` reads the mortality table by key once
per age; IP `is_escalating()` and `recovery_code()`, WholeLife `dividend_option_code()`, `premium_period_code()`,
`annual_premium()` and `pua_rider_premium()`, ULB `wd_pattern_code()` and WP `chassis_code()` decode or read the
policy's row once per policy, and their callers compare the released integer codes. VA's `scenario_rate(t, code)` and
FIA's `scenario_value(y, code)` take the released integer codes, one branch per code reading that column of the
point's scenario sub-table, and refuse any other code with the released message.

**Tables read by position are built sorted.** A table read by `index[0]`, `asof`, `searchsorted` or a running search
is built in `Data` sorted by its key (`.sort_index()` after the released numbering), as the released text sorts what
it reads, so that the text does not depend on the order of the rows in the input file. MYGA's rate scenario table is
sorted so; every other such read was audited and reads a sorted table or is order-free (section 3, the permuted
variant).

**DIA's pricing bound.** `guarantee_mths_pricing` keeps the released range loop over the premium months and its
membership test of `(point_id, month)`; its bound is the cell `premium_last()`, read from the point's rows of
`Data.premiums_by_mth`, in place of the released `Data.premium_last()[idx]`.

## 3. Domain

**The rule.**
- Every released refusal stays, with its message.
- Every call a projection of a valid point can make, and every in-range direct call, returns the released value.
- An out-of-range direct call whose released result exists only because of an array (a negative-index wraparound, a
  padding value, the array's width, a clamp to the last month an array holds) is not emulated: the text refuses, or
  reads the table as it is. Each is listed in `sech/harness/grid_accidents/MODEL.json`.

**The grid.** `sech/harness/domaingrid.py` calls every Projection cell that reads a table, in both texts, directly,
outside any projection, over a grid of keys (the committed range, the released extents and their neighbours, and an
in-force point's past), and compares the outcomes: the same value, both raise, or different. Each model is run on its
committed tables and on doctored copies of each table it reads: a key below the first, one past the last, a gap, and
the rows in reverse order. Series and DataFrame results are compared both ways (the same labels and columns, equal
values). Every model gives 0 differences.

Listed array accidents:

| model | cell | when | released | tables-only text |
|---|---|---|---|---|
| CI_UK ³, Term_UK ³ | `sex`, `smoker` | `life == 2` | NaN, from the blank second-life column of a single-life point | refuses |
| DIA_US ⁴ | `premium_pm` | `k < 0` | wraps to the end of the padded premium array; below −width, IndexError | 0.0, the table's value for a month with no row |
| MYGA_US ⁵ | `scenario_rate`, `market_rate`, `mva_ref_yield` | `t > 1321` | the rate at month 1,321, the last month the released arrays hold | the table's row for the month |

No projection of a valid point reaches any of them. MYGA's entries show only in the far grid (`--far`: a month-keyed
row 1,500 months past each group's last), 60 calls; the standard grid gives none.

**Declared results.** Each model's `model_point()` row is the released row with the per-policy numbers as further
columns (bucket 1); the grid counts it as declared only when every released label is in the text's row with an equal
value and the extra labels are exactly the listed ones.

**Refusals with a different exception type.** Where both texts refuse, the grid records the pair of exception types.
Every both-raise pair in every model is the same type on both sides, except:

- VA_US `inv_return_mth(t, i)`, and `unit_growth(t, i)`, which calls it: for a subaccount id `i` from 1 to 9 that the point's return scenario has no row for, the released text raises `ValueError` (the scenario sets no return for subaccount `i` by month `t`), the tables-only text `KeyError` from the sub-table read `.loc[(scenario, i)]`. 71,593 grid calls, all direct; no projection of a valid point reaches it, since `Data` refuses a point whose scenario sets no return for a subaccount of its fund set.

**Released refusals kept verbatim.** UL, IUL and VUL keep the released `y < 1` guards of their per-year cells, IUL its
five `seg_*_init` slot guards, VUL its four subaccount-position guards (`alloc`, `fund_expense_ann`, `sa_pp_init`,
`scenario_last_mth`), and Term_UK its `wop_deferred_init` lag guard, with the released conditions and messages. UL's
and VUL's `coi_rate_last_year` keep the released message; the condition is a membership test of the point's schedule
in the last-year table, true exactly where the released last year is below 1.

## 4. Cost above 2% on the same compiler

Where ratio (b) is above 1.02, `sech/harness/cellcost.py` gives each cell's own instructions in one callgrind dump of each build, both on the compiler of section 1. The texts were not changed to avoid these costs.

| model | (b) | extra per dump | where |
|---|---:|---:|---|
| VA_US | 1.115 | +158.9M | The table-read helper +44.2M and the class module +64.3M; the interpreter +38.6M. `inv_return_mth` +35.9M: bucket 6, a loop over the index of the point's scenario and subaccount sub-table in place of the padded return array with its first months. `db_pp` +9.6M, `free_wd_avail` +8.6M and `net_cf` +7.8M are unchanged cells whose cost moved with inlining; `expenses` −13.8M, `free_wd_allow` −13.1M, `charge_pp_due` −10.1M and `premium_pp` −8.0M moved the other way. |
| RILA_US | 1.065 | +81.5M | The table-read helper +32.9M and the class module +34.0M. The C library's `memset` +21.4M. `opt_portfolio_abs_at` +10.1M, an unchanged cell no longer inlined, and `trading_cost_factor` −8.2M. The count cell `market_scenario_count` +8.1M against the removed extent `scenario_last_mth` −8.1M (bucket 4). |
| MYGA_US | 1.030 | +14.5M | The table-read helper +14.1M and the class module +10.5M (the prepared table's code lookups 10.1M, `asof_at` 9.0M, `position` 5.0M). `wd_scheduled_pp` +2.6M (bucket 3, keyed read) and `scenario_rate` +1.4M (bucket 5, `asof`). `redeclare_month` +3.8M, an unchanged cell no longer inlined. Less in the removed extents: `Data.scenario_last_mth` −4.5M, `Data.wd_last_mth` −2.5M; `pols_annuitization` −3.3M. |

## 5. Accepted limits

- **Integers.** An integer the compiled model holds in C is a 64-bit integer: a value beyond its range wraps where
  Python's would grow. No committed input comes near.
- **Tables.** A table a `Data` cell returns is read as fixed for the model's run: a formula that edits a table in
  place after another formula has read it is not seen by the compiled reads.
- **Typed fallback.** Where a lowered read cannot take the input it is given and falls back to pandas with a typed
  result, a value pandas returns as NaN raises in the compiled model where live modelx returns NaN.

## 6. Not done

- Wall time per projection for the nineteen models (instructions only); the DV01 model's wall time is in
  `CASE-MYGA.md`.
- A larger book than the committed points, or inputs expanded per month.
- The sample with a second, doctored instance (blank or numeric labels) is measured for MYGA only (`CASE-MYGA.md`).
- VUL's eight pricing cells are not in its domain grid (about a minute per 400 calls each); its values and compiled
  values cover them on the committed points.
- Cold-stack depth was measured on the compiler `ea86cae`, not on the compiler above: on WP, WOL, ULB and PA no head
  needed more C stack than the released build (96 KiB against 96 to 128 KiB).

## Reproduction

- **Released models:** lifelib-products main `4de4d352`.
- **Tables-only texts:** this branch.
- **Compiler:** modelx-cython `bc55fdd56ad992984c1b45dca4c5b7f7d89c3d26` with modelx `f83a55a0ca3b7f15896184234f2b8fd06a1da215`.
- **Harness:** `sech/harness/` (`sech.py` values, build, check, ir; `cellwise.py`; `blocks.py`, `blocks_md.py`,
  `blocks_sites.py`; `domaingrid.py` with `grid_accidents/`; `signatures.py`; `cellcost.py`), with the environment and
  run scripts in `sech/harness/runs/` (`README.md`).
- **Machine:** a 4-core 2.30 GHz cloud container, free-threaded CPython 3.14 with the GIL off.
