# Where the released constructs went: SEC → SECH by bucket

Every difference between each released `X_SEC` (lifelib-products main `4de4d352`) and its tables-only `X_SECH`
(this branch), cell by cell, in exactly one bucket. The baseline is the released SEC text. Section 1 is the totals
per bucket, section 2 the per-model tables, section 3 the override list.

## Method

`sech/harness/blocks.py` lists every item of `Data` and `Projection` in both texts: each cell, and each module-level
Reference by name. A released item is identical, changed or removed; a tables-only item is in the released text or
new. Lines are counted as in `sech/CASE-ALL.md`: code lines, without docstrings, comments or blank lines
(`cells_lib.py`). Each changed, removed or new item gets one bucket, and its line delta (tables-only minus released)
and cell delta (−1 removed, +1 new) go to that bucket, so the buckets sum exactly to each Space's change; the script
checks the sum for every model and Space.

The bucket comes from rules in `classify` or, where a rule cannot class an item or classes it wrongly, from the
model's override file `sech/harness/blocks_overrides/<MODEL>.json`, each entry with a one-line note (237
entries, section 3). Two conventions decide the hard cases:
- **Dominance.** An item touched by two things goes to the one that accounts for most of its line change; the note
  names the other. No item is split.
- **Moves.** Where logic moves from one item to another (a refusal out of a removed helper into its caller, a count
  cell's check into the table that replaces it), both items go to the same bucket.

Buckets 1 to 6 are the table improvements the texts make:
- **1** row attribute read: `model_point()["x"]` in place of a `Data` vector read at `[idx]`, the projection keyed by
  `point_id`, the `model_points` table, and per-policy numbers as model-point columns.
- **2** text decode from the row: a released code or flag accessor that decodes the row's text once per policy, in
  place of a decoded `Data` vector.
- **3** keyed table read `.loc[key, col]`, in place of a padded value array.
- **4** membership `key in index`, in place of count, extent, first/last and bound cells and range guards.
- **5** step lookup `index.asof`, in place of a step array expanded per month.
- **6** per-policy sub-table `.loc[group]` and loops over its index.

Buckets 7 (list-valued cells), 8 (generator reductions), 9 (tuple cells), B (spelling), C (items only for the domain
rule) and E (anything else) would hold any other change. They are empty in every model.

Reproduce: `sech/harness/blocks.py MODEL [--items | --dump]` (the reconciliation, every item with its bucket and note,
or every diff) and `blocks_md.py OUT MODEL ...` (the tables of this page).

## 1. Totals per bucket

Over the nineteen models, on the texts of this branch:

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

Totals: `Data` 12,016 → 8,381 code lines and 1,072 → 414 cells; `Projection` 15,802 → 16,020 lines and 2,579 →
2,570 cells.

## 2. Model × bucket

Line deltas, `Data`:

| model | 1 | 2 | 3 | 4 | 5 | 6 | total | released → higher |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Term_US | +3 |  | -2 | -32 |  |  | -31 | 242 → 211 |
| ULB_UK | -43 | -6 | -17 |  |  |  | -66 | 297 → 231 |
| CI_UK | -51 | -18 | -6 |  |  |  | -75 | 407 → 332 |
| WholeLife_US | -1 | -11 | -51 | -86 |  |  | -149 | 545 → 396 |
| Term_UK | -65 | -36 | -29 | -3 |  |  | -133 | 543 → 410 |
| SPIA_US | -333 | -28 | -11 | -40 |  |  | -412 | 674 → 262 |
| WOL_UK | -32 | -12 | -12 |  |  |  | -56 | 435 → 379 |
| UL_US | -69 | -12 | -35 | -9 |  |  | -125 | 609 → 484 |
| IP_UK | -31 | -12 | -72 | -3 |  | -11 | -129 | 562 → 433 |
| PA_UK | -267 | -27 | -15 |  |  |  | -309 | 604 → 295 |
| ULSG_US | -80 | -20 | -49 | -30 |  |  | -179 | 600 → 421 |
| WP_UK | -45 |  | -14 |  |  |  | -59 | 399 → 340 |
| VUL_US | -80 | -10 | -30 | -41 |  |  | -161 | 787 → 626 |
| DIA_US | -331 | -41 | -21 | -48 |  | -30 | -471 | 1,093 → 622 |
| IUL_US | -87 | -16 | -78 | -12 |  |  | -193 | 740 → 547 |
| FIA_US | -78 | -21 | -44 | -41 |  | -34 | -218 | 820 → 602 |
| VA_US | -67 | -30 | -67 | -34 |  | -122 | -320 | 1,076 → 756 |
| RILA_US | -83 | -20 | -72 | -69 | -105 |  | -349 | 877 → 528 |
| MYGA_US | -64 | -42 | -28 | -40 | -26 |  | -200 | 706 → 506 |
| **all** | **-1,804** | **-362** | **-653** | **-488** | **-131** | **-197** | **-3,635** | **12,016 → 8,381** |

Cell deltas, `Data`:

| model | 1 | 2 | 3 | 4 | 5 | 6 | total | released → higher |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Term_US | -3 |  | -1 | -4 |  |  | -8 | 29 → 21 |
| ULB_UK | -14 | -1 | -1 |  |  |  | -16 | 28 → 12 |
| CI_UK | -14 | -3 | -1 |  |  |  | -18 | 31 → 13 |
| WholeLife_US | -8 | -3 | -2 | -8 |  |  | -21 | 49 → 28 |
| Term_UK | -18 | -6 | -3 | -1 |  |  | -28 | 45 → 17 |
| SPIA_US | -40 | -11 | -1 | -6 |  |  | -58 | 70 → 12 |
| WOL_UK | -12 | -2 | +0 |  |  |  | -14 | 30 → 16 |
| UL_US | -17 | -6 | -2 | -1 |  |  | -26 | 53 → 27 |
| IP_UK | -11 | -2 | -5 | -1 |  | -1 | -20 | 41 → 21 |
| PA_UK | -36 | -11 | -1 |  |  |  | -48 | 59 → 11 |
| ULSG_US | -20 | -4 | -5 | -4 |  |  | -33 | 56 → 23 |
| WP_UK | -16 |  | +0 |  |  |  | -16 | 33 → 17 |
| VUL_US | -19 | -5 | +0 | -4 |  |  | -28 | 65 → 37 |
| DIA_US | -43 | -17 | -6 | -7 |  | -2 | -75 | 93 → 18 |
| IUL_US | -24 | -8 | -6 | -2 |  |  | -40 | 68 → 28 |
| FIA_US | -25 | -7 | -3 | -13 |  | -1 | -49 | 76 → 27 |
| VA_US | -24 | -10 | -4 | -9 |  | -7 | -54 | 90 → 36 |
| RILA_US | -29 | -10 | -5 | -9 | -5 |  | -58 | 81 → 23 |
| MYGA_US | -22 | -14 | -1 | -9 | -2 |  | -48 | 75 → 27 |
| **all** | **-395** | **-120** | **-47** | **-78** | **-7** | **-11** | **-658** | **1,072 → 414** |

Line deltas, `Projection`:

| model | 1 | 2 | 3 | 4 | 5 | 6 | total | released → higher |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Term_US | -1 | +0 | +2 |  |  |  | +1 | 268 → 269 |
| ULB_UK | -2 | +5 | +0 |  |  |  | +3 | 546 → 549 |
| CI_UK | -2 | +0 | +0 | +0 |  |  | -2 | 648 → 646 |
| WholeLife_US | -2 | +16 | +7 |  |  |  | +21 | 550 → 571 |
| Term_UK | -2 | +0 | +0 | +1 |  |  | -1 | 531 → 530 |
| SPIA_US | +0 | +17 | +2 |  |  |  | +19 | 590 → 609 |
| WOL_UK | -2 |  | +0 |  |  |  | -2 | 693 → 691 |
| UL_US | +2 | +0 | +6 | +4 |  |  | +12 | 567 → 579 |
| IP_UK | +4 | +2 | +12 |  |  | +5 | +23 | 772 → 795 |
| PA_UK | +4 | +13 | +1 |  |  |  | +18 | 798 → 816 |
| ULSG_US | -1 | +8 | +11 | -4 |  |  | +14 | 794 → 808 |
| WP_UK | -2 |  | +0 |  |  |  | -2 | 1,134 → 1,132 |
| VUL_US | +2 | +0 | +11 | +5 |  |  | +18 | 897 → 915 |
| DIA_US | +4 | +20 | +0 |  |  | +4 | +28 | 1,110 → 1,138 |
| IUL_US | +2 | +0 | +8 | +7 |  |  | +17 | 1,070 → 1,087 |
| FIA_US | -1 | +0 | +2 | +0 |  | +10 | +11 | 1,215 → 1,226 |
| VA_US | -2 | +0 | +5 |  |  | +22 | +25 | 1,385 → 1,410 |
| RILA_US | -2 | +0 | +7 | +3 | +3 |  | +11 | 1,436 → 1,447 |
| MYGA_US | -2 | +0 | +5 | +0 | +1 |  | +4 | 798 → 802 |
| **all** | **-3** | **+81** | **+79** | **+16** | **+4** | **+41** | **+218** | **15,802 → 16,020** |

Cell deltas, `Projection`:

| model | 1 | 2 | 3 | 4 | 5 | 6 | total | released → higher |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Term_US | -1 | +0 | +0 |  |  |  | -1 | 64 → 63 |
| ULB_UK | -1 | +0 | +0 |  |  |  | -1 | 89 → 88 |
| CI_UK | -1 | +0 | +0 | +0 |  |  | -1 | 80 → 79 |
| WholeLife_US | -1 | +0 | +0 |  |  |  | -1 | 118 → 117 |
| Term_UK | -1 | +0 | +0 | +0 |  |  | -1 | 91 → 90 |
| SPIA_US | -1 | +0 | +0 |  |  |  | -1 | 98 → 97 |
| WOL_UK | -1 |  | +0 |  |  |  | -1 | 85 → 84 |
| UL_US | +1 | +0 | +0 | +0 |  |  | +1 | 136 → 137 |
| IP_UK | -1 | +0 | +0 |  |  | -1 | -2 | 89 → 87 |
| PA_UK | -1 | +0 | +0 |  |  |  | -1 | 100 → 99 |
| ULSG_US | -1 | +0 | +0 | -1 |  |  | -2 | 165 → 163 |
| WP_UK | -1 |  | +0 |  |  |  | -1 | 124 → 123 |
| VUL_US | +1 | +0 | +2 | +0 |  |  | +3 | 181 → 184 |
| DIA_US | -1 | +0 | +0 |  |  | +1 | +0 | 154 → 154 |
| IUL_US | +1 | +0 | +0 | +0 |  |  | +1 | 202 → 203 |
| FIA_US | -1 | +0 | +0 | +0 |  | +0 | -1 | 200 → 199 |
| VA_US | -1 | +0 | +0 |  |  | +0 | -1 | 241 → 240 |
| RILA_US | -1 | +0 | +0 | +0 | +1 |  | +0 | 202 → 202 |
| MYGA_US | -1 | +0 | +1 | +0 | +1 |  | +1 | 160 → 161 |
| **all** | **-13** | **+0** | **+3** | **-1** | **+2** | **+0** | **-9** | **2,579 → 2,570** |

## 3. Overrides

237 overrides in 19 files (`sech/harness/blocks_overrides/`). "Rule's class" is what the rules gave the
item before the override.

| model | item | bucket | rule's class | note |
|---|---|---|---|---|
| Term_US | Data.`premium_schedules` | 3 | unclassed | schedule count and checks of the padded premium array; checks moved into premium_rates_by_number, one move |
| Term_US | Data.`premium_first_year` | 4 | 3 | first year per premium schedule; premium_pp_ann_py now tests key membership |
| Term_US | Data.`premium_last_year` | 4 | 3 | last year per premium schedule; premium_pp_ann_py now tests key membership |
| Term_US | Projection.`band` | 1 | 1 | the row's band column (Data.model_points holds Data.band), in place of Data.band()[idx] |
| Term_US | Projection.`policy_term` | 2 | unclassed | decoded from the row's plan text, int(plan()[1:]), in place of Data.policy_term()[idx] |
| Term_US | Projection.`prem_cycle` | 2 | unclassed | decoded from the row's premium_mode text in place of Data.prem_cycle()[idx] |
| ULB_UK | Data.`wd_pattern_code` | 2 | 1 | integer code vector decoded from the wd_pattern text; Projection.wd_pattern_code decodes the row's text once per policy |
| ULB_UK | Data.`gmdb_flag` | 1 | 2 | a boolean column the released text parses through its text; the higher text reads the boolean from the row, as its Projection reader does |
| ULB_UK | Projection.`surr_rate` | 1 | B | point_id() read as the point_id Reference only |
| ULB_UK | Projection.`allowance_cum_pp` | 1 | B | point_id() read as the point_id Reference only |
| CI_UK | Data.`children_cover` | 1 | 2 | a boolean column the released text parses through its text; the higher text reads the boolean from the row, as its Projection reader does |
| CI_UK | Data.`indexation` | 1 | 2 | a boolean column the released text parses through its text; the higher text reads the boolean from the row, as its Projection reader does |
| CI_UK | Data.`i_ci_array` | 3 | unclassed | the released interpolation kept, its result a frame keyed by (rate_group, age) read by .loc in place of the padded [group, age] array |
| CI_UK | Data.`q_d_array` | 3 | unclassed | the released interpolation kept, its result a frame keyed by (rate_group, age) read by .loc in place of the padded [group, age] array |
| CI_UK | Projection.`is_accelerated` | 2 | unclassed | compares the row's contract_type text in place of Data.is_accelerated()[idx] |
| CI_UK | Projection.`is_joint` | 2 | unclassed | compares the row's life_basis text in place of Data.is_joint()[idx] |
| CI_UK | Projection.`sex` | 4 | B | refuses life 2 on a single-life point, whose second-life columns are blank, where the released model returns NaN from the blank column; listed in grid_accidents |
| CI_UK | Projection.`smoker` | 4 | B | refuses life 2 on a single-life point, as sex does; listed in grid_accidents |
| CI_UK | Projection.`is_reviewable` | 2 | unclassed | compares the row's premium_guarantee text in place of Data.is_reviewable()[idx] |
| CI_UK | Projection.`proj_len` | 1 | 1 | point_id() read as the point_id Reference only |
| CI_UK | Projection.`check_claim_split_resid` | 1 | B | point_id() read as the point_id Reference only |
| WholeLife_US | Data.`dividend_option_code` | 2 | 1 | code vector decoded from the dividend_option text; Projection.dividend_option_code decodes the row's text once per policy |
| WholeLife_US | Data.`has_premium_rate` | 4 | 3 | 0/1 presence vector; premium_rate tests key in table.index |
| WholeLife_US | Data.`has_np_guar` | 4 | 3 | 0/1 presence vector; np_guar tests key in table.index |
| WholeLife_US | Projection.`is_par` | 2 | unclassed | compares product() text with WL_PAR in place of the decoded vector |
| WholeLife_US | Projection.`prem_cycle` | 2 | unclassed | decodes premium_mode text in place of the Data code vector |
| Term_UK | Data.`wop_pipeline_count` | 1 | B | returns the Series keyed by point_id in place of a numpy vector read at [idx] |
| Term_UK | Data.`wop_pipeline_last` | 1 | B | returns the Series keyed by point_id in place of a numpy vector read at [idx] |
| Term_UK | Data.`indexation` | 1 | 2 | a boolean column the released text parses through its text; the higher text reads the boolean from the row, as its Projection reader does |
| Term_UK | Data.`wop` | 1 | 2 | a boolean column the released text parses through its text; the higher text reads the boolean from the row, as its Projection reader does |
| Term_UK | Projection.`sex` | 4 | B | refuses life 2 on a single-life point, whose second-life columns are blank, where the released model returns NaN from the blank column; listed in grid_accidents |
| Term_UK | Projection.`smoker` | 4 | B | refuses life 2 on a single-life point, as sex does; listed in grid_accidents |
| Term_UK | Projection.`wop_deferred_init` | 4 | 3 | lag range guard dropped for the KeyError of .loc, the pipeline read by (point_id, lag) (3) |
| SPIA_US | Data.`mort_sexes` | 3 | unclassed | removed; its table validation moved into mort_rates, which builds the keyed table, one move (refusals, C) |
| SPIA_US | Data.`improvement_sexes` | 3 | unclassed | removed; its table validation moved into improvement_rates, which builds the keyed table, one move (refusals, C) |
| SPIA_US | Data.`mort_rates` | 3 | unclassed | keyed mortality table by (age, sex) behind mort_rates_by_number; validation moved in from mort_sexes (C) |
| SPIA_US | Data.`improvement_rates` | 3 | unclassed | keyed improvement table by (age, sex) behind improvement_rates_by_number; validation moved in from improvement_sexes (C) |
| SPIA_US | Data.`np` | 1 | unclassed | numpy Module reference dropped; its users were the removed per-policy vectors (1) and padded arrays (3) |
| SPIA_US | Projection.`surr_charge_rate` | 3 | 3 | keyed .loc read of the scale replaces the padded array; its first and last years read from the scale's index replace the removed extent cells (4) |
| WOL_UK | Data.`lapse_last_year` | 3 | unclassed | the per-cell last-year array becomes a table keyed by cell, read by .loc in Projection.lapse_last_year, with the released table check |
| WOL_UK | Projection.`cover_pp` | 1 | B | point_id() read as point_id in the refusal message only |
| WOL_UK | Projection.`premium_pp` | 1 | B | point_id() read as point_id in the refusal message only |
| WOL_UK | Projection.`lapse_rate_base` | 3 | 3 | keyed .loc read of the lapse table by cell number and policy year, in place of the padded array |
| WOL_UK | Projection.`lapse_last_year` | 3 | 3 | the cell's last year read from Data.lapse_last_year by .loc at the cell code, in place of the array element |
| WOL_UK | Projection.`benefit_pp` | 1 | B | point_id() read as point_id in the refusal message only |
| WOL_UK | Projection.`premiums` | 1 | B | point_id() read as point_id in the refusal message only |
| WOL_UK | Projection.`claims` | 1 | B | point_id() read as point_id in the refusal message only |
| WOL_UK | Projection.`expenses` | 1 | B | point_id() read as point_id in the refusal message only |
| WOL_UK | Projection.`commissions` | 1 | B | point_id() read as point_id in the refusal message only |
| WOL_UK | Projection.`net_cf` | 1 | B | point_id() read as point_id in the refusal message only |
| UL_US | Data.`coi_schedules` | 3 | unclassed | schedule count sizing the padded coi_rate_array removed; its coi_rates refusals (C) moved into coi_rate_last_years, one move |
| UL_US | Data.`coi_schedule` | 3 | unclassed | checks the table through coi_rate_last_years in place of the removed coi_schedules, one move with it |
| UL_US | Data.`coi_rate_last_years` | 3 | B | per-policy last-year vector becomes a table keyed by sex, class and age; the coi_rates refusals (C) moved in from the removed coi_schedules |
| UL_US | Data.`has_surr_charge` | 1 | 2 | a boolean column the released text parses through its text; the higher text reads the boolean from the row, as its Projection reader does |
| UL_US | Data.`class_factor` | 1 | unclassed | per-policy factor vector removed; its rate_class refusal moved into class_number, one move; the factor is now read by .loc (3) |
| UL_US | Data.`surr_charge_rate_max` | 1 | 4 | per-policy charge vector removed; its schedule refusals moved into surr_charge_number, one move; the charge is now read by .loc (3) |
| UL_US | Data.`surr_charge_runoff_years` | 1 | 4 | per-policy run-off vector removed; its schedule refusals moved into surr_charge_number, one move; the years are now read by .loc (3) |
| UL_US | Data.`has_surr_charge_schedule` | 4 | 1 | per-policy 0/1 membership vector replaced by surr_charge_number() in the table's index |
| UL_US | Data.`class_number` | 1 | unclassed | numbers each policy's rate_class for its row; the refusal moved in from the removed class_factor |
| UL_US | Data.`surr_charge_number` | 1 | unclassed | numbers each policy's schedule for its row; the schedule refusals moved in from surr_charge_rate_max and surr_charge_runoff_years |
| UL_US | Projection.`is_db_option_a` | 2 | unclassed | compares the row's db_option text in place of a decoded Data vector |
| UL_US | Projection.`is_db_option_b` | 2 | unclassed | compares the row's db_option text in place of a decoded Data vector |
| UL_US | Projection.`is_gpt` | 2 | unclassed | compares the row's qual_test text in place of a decoded Data vector |
| UL_US | Projection.`is_level_premium` | 2 | unclassed | compares the row's premium_type text in place of a decoded Data vector |
| UL_US | Projection.`is_single_premium` | 2 | unclassed | compares the row's premium_type text in place of a decoded Data vector |
| UL_US | Projection.`is_target_premium` | 2 | unclassed | compares the row's premium_type text in place of a decoded Data vector |
| UL_US | Projection.`prem_persistency_py` | 4 | 3 | the y < 1 range guard and refusal dropped for the table's KeyError; padded array read becomes .loc (3) |
| UL_US | Projection.`coi_rate_guar_py` | 4 | 3 | the y < 1 range guard and refusal dropped for the table's KeyError; padded array read becomes .loc (3) |
| UL_US | Projection.`coi_rate_last_year` | 4 | 3 | the no-scale guard and refusal dropped for the table's KeyError; per-policy vector read becomes .loc (3) |
| UL_US | Projection.`lapse_rate_base_py` | 4 | 3 | the y < 1 range guard and refusal dropped for the table's KeyError; padded array read becomes .loc (3) |
| IP_UK | Data.`escalation_rpi` | 2 | 1 | 0/1 vector decoded from the escalation text; Projection.is_escalating decodes the row's text once per policy |
| IP_UK | Data.`recovery_code` | 2 | 1 | code vector decoded from the recovery_basis text; Projection.recovery_code decodes the row's text once per policy |
| IP_UK | Data.`cohort_z_max` | 6 | 4 | per-point largest-z vector removed; Projection.claim_dur_init loops over the point's sub-table of the cohorts (a move, as claim_dur_init) |
| IP_UK | Projection.`occ_class` | 1 | 1 | row read; the refusal of an unknown class (C) moved in from the removed Data.inception_schedule lookup |
| IP_UK | Projection.`deferred_weeks` | 1 | 1 | row read; the refusal of an unknown deferral (C) moved in from the removed Data.inception_schedule lookup |
| IP_UK | Projection.`inception_schedule` | 6 | unclassed | per-policy index into the padded inception array removed; inception_rate keys the sub-table by sex, class and weeks |
| IP_UK | Projection.`esc_lapse_factor` | 1 | B | the point_id Reference in the refusal message in place of point_id() |
| IP_UK | Projection.`inflation_factor` | 1 | B | keyed by point_id: the refusal names the Space's parameter point_id, not the removed point_id() cell |
| IP_UK | Projection.`premiums` | 1 | B | keyed by point_id: the refusal names the Space's parameter point_id, not the removed point_id() cell |
| IP_UK | Projection.`claims` | 1 | B | keyed by point_id: the refusal names the Space's parameter point_id, not the removed point_id() cell |
| IP_UK | Projection.`expenses` | 1 | B | keyed by point_id: the refusal names the Space's parameter point_id, not the removed point_id() cell |
| IP_UK | Projection.`net_cf` | 1 | B | keyed by point_id: the refusal names the Space's parameter point_id, not the removed point_id() cell |
| IP_UK | Projection.`disc_factor` | 1 | B | keyed by point_id: the refusal names the Space's parameter point_id, not the removed point_id() cell |
| IP_UK | Projection.`annuity_dis` | 1 | B | keyed by point_id: the refusal names the Space's parameter point_id, not the removed point_id() cell |
| PA_UK | Data.`model_point_table` | 1 | unclassed | reads the flag codes by column name for the row's columns, not a [row, i] array in loops |
| PA_UK | Data.`mort_sexes` | 3 | unclassed | sex count sizing the per-sex padded arrays removed; its table refusals (C) moved into mort_age_first, one move with it |
| PA_UK | Data.`mort_age_first` | 3 | C | per-sex padded first-age array becomes the table's one first age; the table refusals (C) moved in from the removed mort_sexes, one move with it |
| PA_UK | Data.`mort_age_last` | 3 | B | per-sex padded last-age array becomes the table's one last age |
| PA_UK | Data.`flag_codes` | 1 | unclassed | the 0/1/-1 flag codes as a frame keyed by column, carried to the row as *_code columns, not a 3 x n array |
| PA_UK | Data.`overlap` | 1 | 3 | per-policy overlap vector; Projection now reads the row's overlap_code column |
| PA_UK | Data.`proportion` | 1 | 3 | per-policy proportion vector; Projection now reads the row's proportion_code column |
| PA_UK | Data.`np` | 1 | unclassed | numpy Reference dropped with the per-policy vectors and padded arrays it built |
| PA_UK | Projection.`proj_len` | 3 | 4 | per-sex padded mort_age_last read at mort_schedule replaced by the table's one last age |
| PA_UK | Projection.`rpi_index` | 1 | B | point_id() read as the point_id Reference only |
| PA_UK | Projection.`improve_factor` | 1 | B | point_id() read as the point_id Reference only |
| PA_UK | Projection.`inflation_factor` | 1 | B | point_id() read as the point_id Reference only |
| PA_UK | Projection.`expenses` | 1 | B | point_id() read as the point_id Reference only |
| ULSG_US | Data.`coi_schedules` | 3 | unclassed | schedule count sizing the padded coi arrays removed; its coi_rates refusals (C) moved into coi_rate_last_ages, one move |
| ULSG_US | Data.`coi_schedule` | 3 | unclassed | checks the table through coi_rate_last_ages in place of the removed coi_schedules, one move with it |
| ULSG_US | Data.`coi_rate_last_ages` | 3 | C | padded per-schedule last-age array becomes a Series keyed by sex and class; the coi_rates refusals (C) moved in from the removed coi_schedules |
| ULSG_US | Data.`rop_last_anniv` | 4 | unclassed | extent of the padded rop arrays removed; is_rop_anniv tests y in the table's index |
| ULSG_US | Data.`rop_anniv_flags` | 4 | 3 | padded 0/1 anniversary flag array replaced by y in rop_table().index |
| ULSG_US | Data.`has_surr_charge` | 1 | 2 | a boolean column the released text parses through its text; the higher text reads the boolean from the row, as its Projection reader does |
| ULSG_US | Data.`rop_elected` | 1 | 2 | a boolean column the released text parses through its text; the higher text reads the boolean from the row, as its Projection reader does |
| ULSG_US | Data.`class_factor` | 1 | unclassed | per-policy factor vector removed; its rate_class refusal moved into model_points, one move; the factor is now read by .loc (3) |
| ULSG_US | Data.`surr_charge_rate_max` | 1 | 4 | per-policy charge vector removed; its schedule refusal moved into model_points, one move; the charge is now read by .loc (3) |
| ULSG_US | Data.`surr_charge_runoff_years` | 1 | 4 | per-policy run-off vector removed; its schedule refusal moved into model_points, one move; the years are now read by .loc (3) |
| ULSG_US | Data.`has_surr_charge_schedule` | 4 | 1 | per-policy 0/1 membership vector replaced by the row's surr_charge_id in the table's index |
| ULSG_US | Projection.`surr_charge_rate_max` | 3 | 1 | the schedule table read by .loc at the row's surr_charge_id, with membership (4), in place of a per-policy vector |
| ULSG_US | Projection.`surr_charge_runoff_years` | 3 | 1 | the schedule table read by .loc at the row's surr_charge_id, with membership (4), in place of a per-policy vector |
| ULSG_US | Projection.`class_factor` | 3 | 1 | the factor table read by .loc at the row's rate_class in place of a per-policy vector |
| WP_UK | Data.`lapse_last_year` | 3 | unclassed | the per-chassis last-year array becomes a table keyed by chassis, read by .loc in Projection.lapse_last_year, with the released table check |
| WP_UK | Data.`guarantee_flags` | 3 | unclassed | the padded policy x year flag array as a table keyed by (point_id, policy year), in place of a row by position |
| WP_UK | Projection.`is_guarantee_year` | 3 | 3 | keyed .loc read of Data.guarantee_flags at (point_id, y), in place of the [idx, y] array read |
| WP_UK | Projection.`premium_pp` | 1 | B | point_id() read as the point_id Reference only |
| WP_UK | Projection.`wd_as_pp` | 1 | B | point_id() read as the point_id Reference only |
| WP_UK | Projection.`guar_charge_cum_refusal` | 1 | B | point_id() read as the point_id Reference only |
| WP_UK | Projection.`misc_surplus_pp` | 1 | B | point_id() read as the point_id Reference only |
| WP_UK | Projection.`asset_share_refusal` | 1 | B | point_id() read as the point_id Reference only |
| WP_UK | Projection.`unit_price_refusal` | 1 | B | point_id() read as the point_id Reference only |
| WP_UK | Projection.`units_refusal` | 1 | B | point_id() read as the point_id Reference only |
| WP_UK | Projection.`guar_benefit_refusal` | 1 | B | point_id() read as the point_id Reference only |
| WP_UK | Projection.`guar_benefit_open` | 1 | B | point_id() read as the point_id Reference only |
| WP_UK | Projection.`bonus_supportable` | 1 | B | point_id() read as the point_id Reference only |
| WP_UK | Projection.`cost_of_bonus_pp` | 1 | B | point_id() read as the point_id Reference only |
| WP_UK | Projection.`shareholder_transfer_pp` | 1 | B | point_id() read as the point_id Reference only |
| WP_UK | Projection.`death_guar_pp` | 1 | B | point_id() read as the point_id Reference only |
| WP_UK | Projection.`claim_pp` | 1 | B | point_id() read as the point_id Reference only |
| WP_UK | Projection.`lapse_last_year` | 3 | 3 | the chassis's last year read from Data.lapse_last_year by .loc at the chassis code, in place of the array element |
| WP_UK | Projection.`inflation_factor` | 1 | B | point_id() read as the point_id Reference only |
| WP_UK | Projection.`premiums` | 1 | B | point_id() read as the point_id Reference only |
| WP_UK | Projection.`withdrawals` | 1 | B | point_id() read as the point_id Reference only |
| WP_UK | Projection.`expenses` | 1 | B | point_id() read as the point_id Reference only |
| WP_UK | Projection.`shareholder_transfers` | 1 | B | point_id() read as the point_id Reference only |
| WP_UK | Projection.`smoothing_cost` | 1 | B | point_id() read as the point_id Reference only |
| WP_UK | Projection.`smoothing_account_refusal` | 1 | B | point_id() read as the point_id Reference only |
| WP_UK | Projection.`net_cf` | 1 | B | point_id() read as the point_id Reference only |
| VUL_US | Data.`model_point_table` | 4 | B | loops over subaccounts().index in place of range(subaccount_count()) |
| VUL_US | Data.`subaccount_count` | 4 | 4 | count cell of the lineup; its validation moved into subaccounts, one move with it |
| VUL_US | Data.`subaccounts` | 4 | B | takes subaccount_count's validation and returns the lineup keyed by subaccount_id (3) in place of a count plus id vector |
| VUL_US | Data.`fund_expense_ann` | 3 | unclassed | fund expense vector; now read by subaccounts_by_number().loc[i, col] |
| VUL_US | Data.`scenario_count` | 4 | 4 | count cell of the scenarios; its validation moved into scenario_last_mths, one move with it |
| VUL_US | Data.`scenario_last_mths` | 4 | C | takes scenario_count's validation; returns a keyed Series (3) in place of the padded array |
| VUL_US | Data.`scenario_first_mths` | 3 | 4 | padded first-month array replaced by scenario_first_mths_by_number, read .loc |
| VUL_US | Data.`coi_schedules` | 4 | unclassed | count cell of the COI schedules; its validation moved into coi_rate_last_years, one move with it |
| VUL_US | Data.`coi_schedule` | 4 | unclassed | asks coi_rate_last_years in place of the removed coi_schedules count; part of that move |
| VUL_US | Data.`coi_rate_last_years` | 4 | B | takes coi_schedules' validation; returns the keyed Series of last years (3) in place of a padded array |
| VUL_US | Data.`alloc` | 1 | 3 | per-policy allocation matrix; Projection reads the alloc_<id> column of the row |
| VUL_US | Data.`sa_pp_init` | 1 | 3 | per-policy subaccount value matrix; Projection reads the sa_pp_init_<id> column of the row |
| VUL_US | Data.`has_surr_charge` | 1 | 2 | a boolean column the released text parses through its text; the higher text reads the boolean from the row, as its Projection reader does |
| VUL_US | Data.`class_factor` | 1 | unclassed | per-policy factor vector; its rate_class refusal moved into class_number, one move with it; factor read by .loc (3) |
| VUL_US | Data.`surr_charge_rate_max` | 1 | 4 | per-policy vector; its refusals moved into surr_charge_number, one move with it; value read by .loc (3) |
| VUL_US | Data.`surr_charge_runoff_years` | 1 | 4 | per-policy vector; its refusals moved into surr_charge_number, one move with it; value read by .loc (3) |
| VUL_US | Data.`has_surr_charge_schedule` | 4 | 1 | 0/1 vector of schedule presence; replaced by surr_charge_number() in tbl.index |
| VUL_US | Data.`scenario_index` | 1 | unclassed | the per-policy scenario number, built from the table and carried as a row column of model_points |
| VUL_US | Data.`class_number` | 1 | unclassed | numbers each policy's rate_class for its row; takes class_factor's refusal |
| VUL_US | Data.`surr_charge_number` | 1 | unclassed | numbers each policy's surrender schedule for its row; takes the refusals of the two removed vectors |
| VUL_US | Projection.`subaccount_count` | 4 | 4 | the released count, read as the length of Data.subaccounts_by_number in place of the removed Data.subaccount_count; that cell's move |
| VUL_US | Projection.`alloc` | 4 | unclassed | range guard on i dropped for the KeyError of subaccount_id(i); read is now a row column (1) |
| VUL_US | Projection.`fund_expense_ann` | 4 | 3 | range guard on i dropped for the KeyError of .loc; keyed read (3) |
| VUL_US | Projection.`sa_pp_init` | 4 | unclassed | range guard on i dropped for the KeyError of subaccount_id(i); read is now a row column (1) |
| VUL_US | Projection.`scenario_index` | 1 | 1 | accessor at [idx] replaced by the row's scenario_index column |
| VUL_US | Projection.`scenario_last_mth` | 4 | 3 | range guard on i dropped for the KeyError of .loc; keyed read (3) |
| VUL_US | Projection.`prem_persistency_py` | 4 | 3 | y < 1 guard dropped for the KeyError of .loc; keyed read (3) |
| VUL_US | Projection.`coi_rate_last_year` | 4 | 3 | no-scale guard dropped for the KeyError of .loc; keyed read (3) |
| VUL_US | Projection.`coi_rate_guar_at` | 4 | 3 | y < 1 guard dropped for the KeyError of .loc; keyed read (3) |
| VUL_US | Projection.`lapse_rate_base_py` | 4 | 3 | y < 1 guard dropped for the KeyError of .loc; keyed read (3) |
| VUL_US | Projection.`result_av` | 3 | unclassed | subaccount_id(i), a keyed read of subaccounts_by_number, in place of the released id vector data.subaccounts()[i] |
| DIA_US | Data.`mort_sexes` | 4 | unclassed | count of sexes that sized the padded mortality array and numbered the schedules |
| DIA_US | Data.`improvement_sexes` | 4 | unclassed | count of sexes that sized the padded improvement array and numbered the schedules |
| DIA_US | Data.`payout_income_start_age` | 3 | 1 | column vector of the payout factor table, now a key of payout_factors_by_number |
| DIA_US | Data.`payout_sex` | 3 | 1 | column vector of the payout factor table, now a key of payout_factors_by_number |
| DIA_US | Data.`payout_form_code` | 3 | 1 | column vector of the payout factor table, now a key of payout_factors_by_number |
| DIA_US | Data.`payout_factor_value` | 3 | 1 | column vector of the payout factor table, now read by .loc on payout_factors_by_number |
| DIA_US | Data.`rop_issue_age` | 3 | 1 | column vector of the ROP factor table, now a key of rop_factors_by_number |
| DIA_US | Data.`rop_sex` | 3 | 1 | column vector of the ROP factor table, now a key of rop_factors_by_number |
| DIA_US | Data.`rop_deferral_years` | 3 | 4 | column vector of the ROP factor table, now a key of rop_factors_by_number |
| DIA_US | Data.`rop_factor_value` | 3 | 1 | column vector of the ROP factor table, now read by .loc on rop_factors_by_number |
| DIA_US | Data.`premium_width` | 4 | 4 | width of the padded premium array; premium_pm now reads the table by membership |
| DIA_US | Data.`premium_rows` | 6 | 3 | rows per point and month; guarantee_mths_pricing now tests membership of (point_id, month) in premiums_by_mth (4), one move |
| DIA_US | Data.`premium_last` | 6 | 4 | last premium month per policy, read by vector position; now Projection.premium_last from the point's premiums_by_mth rows, one move |
| DIA_US | Data.`payout_factors_by_number` | 3 | 1 | payout factor table keyed by (income_start_age, sex number, form number), read by .loc |
| DIA_US | Data.`rop_factors_by_number` | 3 | 1 | ROP factor table keyed by (issue_age, sex number, deferral_years), read by .loc |
| DIA_US | Data.`premiums_by_mth` | 3 | 3 | the premium schedule keyed by (point_id, premium_mth), read by .loc in premium_pm; its point rows bound and test guarantee_mths_pricing's loops (4, 6) |
| DIA_US | Data.`premium_last_mth` | 4 | 4 | cap of the padded premium array's width, read only by premium_width |
| DIA_US | Data.`np` | 1 | unclassed | numpy import, used only by the removed per-policy vectors (1) and padded arrays (3) |
| DIA_US | Projection.`premium_schedule` | 1 | B | point_id() read as the point_id Reference only |
| DIA_US | Projection.`premium_pm` | 3 | 3 | padded premium_array read replaced by .loc on premiums_by_mth, a month with no row 0.0 by membership (4) |
| DIA_US | Projection.`guarantee_mths_pricing` | 6 | 4 | loops to Projection.premium_last over the premium months, testing membership of (point_id, month) in premiums_by_mth, in place of the padded premium_rows scan to the premium_last vector |
| DIA_US | Projection.`payout_factor` | 3 | 1 | scan over factor-table vectors replaced by .loc on payout_factors_by_number, with membership refusal |
| DIA_US | Projection.`rop_factor` | 3 | 1 | scan over factor-table vectors replaced by .loc on rop_factors_by_number, with membership refusal |
| DIA_US | Projection.`premium_last` | 6 | 6 | the point's last premium month from its premiums_by_mth rows, in place of the released Data.premium_last vector read |
| IUL_US | Data.`inforce_segment_count` | 1 | B | per-policy count as a Series keyed by point_id, read at [point_id], in place of a positional array |
| IUL_US | Data.`inforce_segment_last` | 1 | B | per-policy last slot as a Series keyed by point_id, read at [point_id], in place of a positional array |
| IUL_US | Data.`coi_schedules` | 3 | unclassed | removed count cell; its coi table validation moved into coi_rate_last_years, one move (refusals, C) |
| IUL_US | Data.`coi_schedule` | 3 | unclassed | calls the validation at its new home coi_rate_last_years; follows that move |
| IUL_US | Data.`coi_rate_last_years` | 3 | B | returns the last-year table keyed by sex, class and entry age; validation moved in from coi_schedules (C) |
| IUL_US | Data.`has_surr_charge` | 1 | 2 | a boolean column the released text parses through its text; the higher text reads the boolean from the row, as its Projection reader does |
| IUL_US | Data.`class_factor` | 1 | unclassed | per-policy factor vector removed; its refusal moved into class_number, one move; the factor is read by .loc (3) |
| IUL_US | Data.`surr_charge_rate_max` | 1 | 4 | per-policy value vector removed; its refusals moved into surr_charge_number, one move; value read by .loc (3) |
| IUL_US | Data.`surr_charge_runoff_years` | 1 | 4 | per-policy value vector removed; its refusals moved into surr_charge_number, one move; value read by .loc (3) |
| IUL_US | Data.`has_surr_charge_schedule` | 4 | 1 | 0/1 has-schedule vector replaced by surr_charge_number() in index in the Projection readers |
| IUL_US | Data.`class_number` | 1 | unclassed | numbers each policy's rate_class for its row; refusal moved in from class_factor |
| IUL_US | Data.`surr_charge_number` | 1 | unclassed | numbers each policy's surrender schedule for its row; refusals moved in from surr_charge_rate_max and surr_charge_runoff_years |
| IUL_US | Projection.`seg_bal_pp_init` | 4 | 3 | slot range guard dropped for KeyError on the keyed read; .loc[(point_id, k)] replaces the padded array (3) |
| IUL_US | Projection.`seg_ded_cum_pp_init` | 4 | 3 | slot range guard dropped for KeyError on the keyed read; .loc[(point_id, k)] replaces the padded array (3) |
| IUL_US | Projection.`seg_wd_cum_pp_init` | 4 | 3 | slot range guard dropped for KeyError on the keyed read; .loc[(point_id, k)] replaces the padded array (3) |
| IUL_US | Projection.`seg_index_start_init` | 4 | 3 | slot range guard dropped for KeyError on the keyed read; .loc[(point_id, k)] replaces the padded array (3) |
| IUL_US | Projection.`seg_index_cap_init` | 4 | 3 | slot range guard dropped for KeyError on the keyed read; .loc[(point_id, k)] replaces the padded array (3) |
| IUL_US | Projection.`proj_len` | 1 | 4 | segment count and last read at [point_id] in place of [idx], and the refusals name the point_id key in place of the removed point_id() cell; otherwise the released text |
| IUL_US | Projection.`coi_rate_guar_py` | 4 | 3 | y < 1 guard dropped for KeyError on the keyed read; .loc replaces the padded array (3) |
| IUL_US | Projection.`lapse_rate_base_py` | 4 | 3 | y < 1 guard dropped for KeyError on the keyed read; .loc replaces the padded array (3) |
| FIA_US | Data.`joint_age` | 1 | 3 | per-policy vector with the blank-means-issue-age fill; the fill moved into Projection.joint_age as a row read, one move |
| FIA_US | Data.`mort_age_base` | 4 | 3 | bound cell of the padded mortality array; the base age is computed inline only in the refusal message |
| FIA_US | Data.`mort_age_held` | 4 | 3 | bound cell aliasing read_last_age; the range guard now reads Data.read_last_age |
| FIA_US | Data.`rollup_last_year` | 4 | 6 | bound cell; rollup_rate_py now guards on read_last_mth // 12 + 1 itself |
| FIA_US | Data.`payout_rate_held_age` | 4 | 3 | bound cell aliasing read_last_age; payout_rate_at now reads Data.read_last_age |
| FIA_US | Data.`wd_last_year` | 4 | 3 | bound cell; wd_scheduled_at now guards on read_last_mth // 12 and reads by key in index |
| FIA_US | Projection.`joint_age` | 1 | 1 | row read of joint_age with the blank fill moved in from the removed Data.joint_age vector |
| FIA_US | Projection.`proj_len` | 4 | 4 | the released mort_age_lasts bound becomes key not in index, and the point named by the Space's point_id (1); the rest is the released text |
| VA_US | Data.`fund_sub_count` | 6 | 4 | subaccount count per fund set; Projection.subaccount_count reads the length of the fund set's sub-table instead |
| VA_US | Data.`fund_sub_ids` | 6 | 3 | padded subaccount ids per fund set; Projection.subaccount_id reads the fund set's sub-table index at the position instead |
| VA_US | Data.`fund_sub_id_last` | 6 | unclassed | kept for proj_len and subaccount_id, built from fund_sets_by_number's (set, id) keys in place of fund_sets() and the removed fund_set_count |
| VA_US | Data.`return_first_mths` | 6 | 4 | first return month per scenario and subaccount; inv_return_mth now searches the sub-table index |
| VA_US | Data.`rate_first_mths` | 6 | 4 | first rate month per scenario; scenario_rate now searches the sub-table index |
| VA_US | Data.`cdsc_last_years` | 6 | 4 | last year per CDSC scale; surr_charge_rate_at now takes it from the sub-table index |
| VA_US | Projection.`subaccount_count` | 6 | 6 | the released count, read by a loop over the fund set's sub-table index in place of the removed Data.fund_sub_count |
| VA_US | Projection.`subaccount_id` | 6 | 3 | the id at position j read from the fund set's sub-table index in place of the padded Data.fund_sub_ids; the point named by point_id (1) |
| VA_US | Projection.`proj_len` | 1 | 1 | the point named by the Space's point_id in its refusals, and gawa_pct_zero_by_point read from the point's row, a column model_points adds; the rest is the released text |
| RILA_US | Data.`guar_min_cap` | 3 | 1 | per-policy vector joined from guar_min_rate_table; guar_min_rate now reads the table .loc[term_years()] |
| RILA_US | Data.`guar_min_step` | 3 | 1 | per-policy vector joined from guar_min_rate_table; guar_min_rate now reads the table .loc[term_years()] |
| RILA_US | Data.`guar_min_edge` | 3 | 1 | per-policy vector joined from guar_min_rate_table; guar_min_rate now reads the table .loc[term_years()] |
| RILA_US | Data.`mort_sexes` | 4 | unclassed | count of sexes sizing the padded mortality arrays; the table's index takes its place |
| RILA_US | Data.`mort_age_held` | 4 | 3 | the read_last_age bound cell; callers read data.read_last_age directly |
| RILA_US | Data.`lapse_years` | 3 | 4 | year vector of the lapse table; lapse_rate_base_py loops over the table's index and reads .loc, one move with it |
| RILA_US | Data.`lapse_rates` | 3 | 6 | rate vector of the lapse table; lapse_rate_base_py reads .loc[year, col], one move with it |
| RILA_US | Projection.`lapse_rate_base_py` | 3 | 6 | lapse table read by contract_year key in place of the year/rate vectors; membership refusal kept (4) |
