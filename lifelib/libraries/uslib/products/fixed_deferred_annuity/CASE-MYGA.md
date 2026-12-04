# MYGA in force: the released model with table improvements only

`MYGA_US_SEC` is fast because it was rewritten for the compiler: every policy attribute is copied into a `Data`
vector read by row position, and every lookup table is rebuilt in `Data` as a padded NumPy array with its extents
and bounds. Its notes record why (`model-sec.md`, *What compiling changed, and why*): compiled before that rewrite,
the model ran no faster than its export, 314 ms a point against 341, because the typed cells still called pandas.
Those figures are the model runner's, `run_sec.py`, per point, building each point's frame of results; on that measure
the released model compiled takes 1.47 ms a point. The figures on this page count one cell, without the frame.

**The proposal:** a compiler that makes the pandas table reads fast, so that the tables need not be rebuilt as
arrays. The **tables-only compiler** (modelx-cython `bc55fdd`; the branch `pr/tables`, `f4b9416c`, carries its code on
the Collect commit) is the compiler with the fast-SEC change and the Collect pull request, with native table reads
added.

**The tables-only version**, `MYGA_US_SECH`, is the released `MYGA_US_SEC` text with **table improvements only**. Its
baseline is the released text. It changes only:
- the projection's key: `Projection[point_id]`, the policy's label, where the released model keys it by row position
  (0-based `idx`) and adds a `point_id()` cell;
- attribute reads: `model_point()["x"]` from the policy's row, where the released model reads a `Data` vector by
  position; the 14 text decodes, the `is_*` cells, compare the row's text once per policy, where the released model
  read 0/1 vectors that `Data` decoded;
- table reads: a table is read where it is used, with `.loc`, `in index` and `index.asof`, where the released model
  reads a padded array with its extents.

Everything else is the released text, line for line: its integer codes, its numbering of identifiers, its inlined
formulas, its spelling and its refusals (section 4). The rule and the other eighteen models are in
`sech/CASE-ALL.md`.

| | Released model | Tables-only version |
|---|---:|---:|
| `Data` | 706 code lines, 75 cells | **506 code lines, 27 cells** |
| `Projection` | 798 code lines, 160 cells | 802 code lines, 161 cells |
| Values | | identical to the released model's, bit for bit |
| Instructions per projection, released text on `eb7fcc4` | 2,340,005 | |
| Instructions per projection, on `bc55fdd` | 2,340,289 | 2,409,375 (**+3.0%**, ratio (b) 1.030) |

Measured on a cloud machine, on the model's 14 committed policies. The DV01 and CS01 model on this text is in
section 6.

## 1. Three cells side by side

### A policy attribute: `premium_pp`

In the released model every attribute has its own `Data` vector cell, built from `Data.model_point_numbers` (27 code
lines shared by 18 numeric attributes). In the tables-only version the attribute is read from the policy's row;
`model_point_numbers` is kept, as the check run when the inputs are loaded.

Released model, 5 code lines:

```python
# Projection.premium_pp
def premium_pp():
    return float(data.premium()[idx])                                # noqa: F821
# Data.premium
def premium():
    values = model_point_numbers()["premium"]
    return values.to_numpy(dtype="float64")
```

Tables-only version, 2 code lines. It reads the row through `Projection.model_point` (2 code lines,
`data.model_points().loc[point_id]`), which comes from `Data.model_points` (8 code lines, below); both are shared by
every cell that reads the row.

```python
# Projection.premium_pp
def premium_pp():
    return float(model_point()["premium"])
```

### A table read keyed by the programme's number: `wd_scheduled_pp` and its `Data` cells

The numbering cell `Data.wd_schedule_number` is the same in both versions. The tables-only version puts each
policy's number in a column of the model point table (`Data.model_points`, below) and keys the withdrawal table by the
same numbers.

Released model, 27 code lines:

```python
# Projection.wd_scheduled_pp
def wd_scheduled_pp(t):
    if not is_active(t):
        return 0.0
    m = duration_mth(t)
    if m > data.wd_last_mth():                                       # noqa: F821
        return 0.0
    return float(data.wd_amount_array()[wd_schedule_number(), m])    # noqa: F821
# Projection.wd_schedule_number
def wd_schedule_number():
    return int(data.wd_schedule_number()[idx])                       # noqa: F821
# Data.wd_schedule_count
def wd_schedule_count():
    return int(wd_schedules().index.get_level_values("wd_schedule_id").nunique())
# Data.wd_last_mth
def wd_last_mth():
    months = wd_schedules().index.get_level_values("t")
    return min(max(int(months.max()), 0), read_last_mth)             # noqa: F821
# Data.wd_amount_array
def wd_amount_array():
    last = wd_last_mth()
    out = np.zeros((wd_schedule_count() + 1, last + 1))              # noqa: F821
    out[0, :] = np.nan                                               # noqa: F821
    s = 0
    for _, rows in wd_schedules().groupby(level="wd_schedule_id"):
        s += 1
        months = rows.index.get_level_values("t").tolist()
        amounts = rows["wd_amount"].tolist()
        for j in range(len(months)):
            if 0 <= months[j] <= last:
                out[s, months[j]] = amounts[j]
    return out
```

Tables-only version, 16 code lines (15 below, and the line of `Data.model_points` that puts the policy's number in
its row):

```python
# Projection.wd_scheduled_pp
def wd_scheduled_pp(t):
    if not is_active(t):
        return 0.0
    key = (wd_schedule_number(), duration_mth(t))
    table = data.wd_schedules_by_number()                            # noqa: F821
    if key not in table.index:
        return 0.0
    return float(table.loc[key, "wd_amount"])
# Projection.wd_schedule_number
def wd_schedule_number():
    return int(model_point()["wd_schedule_number"])
# Data.wd_schedules_by_number
def wd_schedules_by_number():
    number = {}
    for key, _ in wd_schedules().groupby(level="wd_schedule_id"):
        number[key] = len(number) + 1
    return wd_schedules().rename(index=number, level="wd_schedule_id")
```

### A table read keyed by age: `mort_rate` and its `Data` cells

The numbering of the sexes, `Data.mort_schedule`, is the same in both versions, and so is `Projection.mort_rate(t)`
(4 code lines): 0.0 in a month the policy is not in force, otherwise `mort_rate_at(age(t))`, cached by age. In the
released model `mort_rate_at` refuses an age outside the table's ages for the policy's sex and reads a padded array.
In the tables-only version it makes the same refusal, with the released message, written as a membership test, and
reads the re-keyed table by key.

Released model, 32 code lines (36 with `mort_rate`):

```python
# Projection.mort_rate_at
def mort_rate_at(a):
    s = mort_schedule()
    if a < data.mort_age_firsts()[s] or a > data.mort_age_lasts()[s]:  # noqa: F821
        raise ValueError(f"point_id {point_id()}: the mortality table gives no rate at "
                         f"attained age {a}")
    return float(data.mort_table_array()[s, a])                      # noqa: F821
# Data.mort_schedule_count
def mort_schedule_count():
    return int(mort_rates().index.get_level_values("sex").nunique())
# Data.mort_age_firsts
def mort_age_firsts():
    out = np.zeros(mort_schedule_count() + 1, dtype="int64")         # noqa: F821
    s = 0
    for _, rows in mort_rates().groupby(level="sex"):
        s += 1
        out[s] = int(rows.index.get_level_values("age").min())
    return out
# Data.mort_age_lasts
def mort_age_lasts():
    out = np.zeros(mort_schedule_count() + 1, dtype="int64")         # noqa: F821
    s = 0
    for _, rows in mort_rates().groupby(level="sex"):
        s += 1
        out[s] = int(rows.index.get_level_values("age").max())
    return out
# Data.mort_table_array
def mort_table_array():
    rates = mort_rates()
    last = int(rates.index.get_level_values("age").max())
    out = np.full((mort_schedule_count() + 1, last + 1), np.nan)     # noqa: F821
    s = 0
    for _, rows in rates.groupby(level="sex"):
        s += 1
        ages = rows.index.get_level_values("age").to_numpy(dtype="int64")
        out[s, ages] = rows["mort_rate"].to_numpy(dtype="float64")
    return out
```

Tables-only version, 16 code lines with `mort_rate` (15 below, and the line of `Data.model_points` that puts the
policy's number in its row):

```python
# Projection.mort_rate
def mort_rate(t):
    if not is_active(t):
        return 0.0
    return mort_rate_at(age(t))
# Projection.mort_rate_at
def mort_rate_at(a):
    key = (a, mort_schedule())
    if key not in data.mort_rates_by_number().index:                 # noqa: F821
        raise ValueError(f"point_id {point_id}: the mortality table gives no rate at "  # noqa
                         f"attained age {a}")
    return float(data.mort_rates_by_number().loc[key, "mort_rate"])  # noqa: F821
# Data.mort_rates_by_number
def mort_rates_by_number():
    number = {}
    for key, _ in mort_rates().groupby(level="sex"):
        number[key] = len(number) + 1
    return mort_rates().rename(index=number, level="sex")
```

The model point table the tables-only version reads (one `Data` cell; the three numbering cells are the released
model's, unchanged):

```python
# Data.model_points
def model_points():
    model_point_numbers()
    point_id()
    table = model_point_table().copy()
    table["scenario_number"] = scenario_number()
    table["wd_schedule_number"] = wd_schedule_number()
    table["mort_schedule"] = mort_schedule()
    return table
```

The first two lines run the released model's own input checks when the table is loaded (every numeric column holds
numbers; every point label is a whole number); their results are not used here.

## 2. How much simpler

Code lines are lines that are not blank, not comments and not inside a docstring; a cell is a top-level function of a
space, and its lines include its `def`.

| | `Data` | `Projection` |
|---|---|---|
| released model | 706 code lines, 75 cells | 798 code lines, 160 cells |
| tables-only version | **506 code lines (−200), 27 cells**: 22 identical to the released model, 5 new, 53 removed | **802 code lines (+4), 161 cells**: 111 identical, 48 changed, 2 new, 1 removed |
| code lines changed | +25/−225 | +74/−70 |

`Projection` is the same size because the formulas are the same; the saving is in `Data`, which no longer holds a
second copy of the inputs. What changes in `Projection` is what a line says. 27 attribute cells and 14 decodes read
the policy's row by column name instead of a `Data` vector by position, and each table read names the table and the
key instead of an array and an offset. No cell reads a `Data` vector or array by position.

By bucket (`sech/harness/blocks.py`; every remaining difference from the released text is in one of these):

| bucket | `Data` | `Projection` |
|---|---|---|
| 1 row attribute read, keyed by `point_id` | 23 vector cells removed, `model_points` added: −64 lines, −22 cells | 27 cells and the Space formula read the row; the `point_id()` cell and the `idx` Reference give way to the `point_id` Reference: −2 lines, −1 cell |
| 2 text decode from the row | 14 decoded vectors removed: −42 lines, −14 cells | the 14 `is_*` cells compare the row's text: 0 lines |
| 3 keyed table read | 5 padded arrays removed, 4 re-keyed tables added: −28 lines, −1 cell | `wd_scheduled_pp`, `surr_charge_age_cap_at`, `surr_charge_rate`, `mva_duration_factor` and `mort_rate_at` read by key; `mva_factor_at` added: +5 lines, +1 cell |
| 4 membership | 9 count and extent cells and the `read_last_mth` Reference removed: −40 lines, −9 cells | `proj_len` checks that the last age is in the table: 0 lines |
| 5 step lookup | the two rate arrays removed: −26 lines, −2 cells | `scenario_rate` reads `scenario_table()` with `asof`; `scenario_table` added: +1 line, +1 cell |
| 6 sub-table | none | none |
| 7–9, B, C, E (anything else) | none | none |

The released model replaces each text identifier (scenario, withdrawal programme, sex, surrender charge schedule) by a
number. The tables-only version keeps that numbering and applies it in the same two places, the lookup table and the
model point, with tables in place of arrays:

| identifier | tables-only version | released model cells it replaces |
|---|---|---|
| scenario | `rate_scenario_by_number`, 5 lines | `scenario_count`, `scenario_first_mths`, `scenario_last_mth`, `mva_ref_yield_array`, `market_rate_array`, 38 lines |
| withdrawal programme | `wd_schedules_by_number`, 5 lines | `wd_schedule_count`, `wd_last_mth`, `wd_amount_array`, 18 lines |
| sex | `mort_rates_by_number`, 5 lines | `mort_schedule_count`, `mort_age_firsts`, `mort_age_lasts`, `mort_table_array`, 26 lines |
| surrender charge schedule | `surr_charge_scales_by_number`, 2 lines | `surr_charge_last_years`, `surr_charge_array`, 15 lines |
| none (read by age or year) | – | `surr_charge_age_cap_array`, 6 lines; `mva_factor_array`, 7 lines |
| per-policy numbers | 3 lines in `model_points` | (part of the 23 vector cells) |

Each re-keyed table is the released model's numbering lines followed by one line,
`return table.rename(index=number, level="...")`; the surrender charge schedules use the released model's own codes,
`rename(index={"initial": 1, "renewal": 2}, level="schedule")`.

The sample run that types each cell for the compiler, `sample_sech.py`, has 27 code lines against the released
model's 54: the same calls on the 14 committed policies, keyed by `point_id`. The cache-size specification is
unchanged.

## 3. Performance

| text | compiler | instructions per projection | ratio |
|---|---|---:|---:|
| released model | compiler with the fast-SEC change, `eb7fcc4` | 2,340,005 | 1 |
| released model | tables-only compiler, `bc55fdd` | 2,340,289 | 1.000 |
| tables-only version | tables-only compiler, `bc55fdd` | **2,409,375** | **1.030** |

Ratio (b), the tables-only version over the released model on the same compiler, is 1.030. These are single-machine
cloud diagnostics; pins and machine are in the appendix.

Method: the 14 committed policies of `model_point_table_sec.csv`, in table order, projected 15 times (210
projections), on the *per-policy route*: each projection creates the policy's item, reads one cell that sums
`net_cf(t)` over the policy's frame, and deletes the item. Instructions are counted with callgrind only inside that
loop, on a second pass after a warm one; each figure is the mean of two concurrent counts (`sech/harness/sech.py ir`).

Checks: the tables-only version gives the released model's values bit for bit in modelx (626,189 of 626,189 values:
every value the released model caches when its sample runs, on all 14 policies, against the tables-only version's
value for the same cell and arguments). Compiled, it gives the live text's values bit for bit, cell by cell (626,234
values compared by `sech/harness/cellwise.py`). The build has no translate warning, the strict table-read switch
passes, no pandas function runs during the measured loop, and no cell has a vector site or a lowered reduction (the
released build has none either).

Where the 3.0% comes from, in one callgrind dump of each build on `bc55fdd` (`sech/harness/cellcost.py`), +14.5
million instructions in all:
- the compiled table-read helper, +14.1M, and the class module, +10.5M (the prepared table's code lookups 10.1M,
  `asof_at` 9.0M, `position` 5.0M);
- `wd_scheduled_pp`, +2.6M (bucket 3), and `scenario_rate`, +1.4M (bucket 5, `asof`);
- `redeclare_month`, +3.8M: an unchanged cell that is no longer inlined;
- `mort_rate_at`, −0.6M: the mortality table read by key (bucket 3), once per age as the released cell reads its
  array; `mort_rate` is the released cell;
- less in the removed extents: `Data.scenario_last_mth` −4.5M and `Data.wd_last_mth` −2.5M; `pols_annuitization`
  −3.3M.

An earlier tables-only text read the table in `mort_rate(t)` itself, once a month, with no `mort_rate_at`: 1.049 on
the compiler `ea86cae`. Keeping the released per-age cell brought it to 1.030.

## 4. Kept exactly as in the released model

Everything that is not a table read:
- the integer constants that stand for labels (`BEF_NB`, `DEATH`, `ALL`, `MVA_REF_YIELD`, `INITIAL`, `NONE`, ...)
  and every cell that passes or compares them;
- the numbering of identifiers: `Data.scenario_number`, `Data.wd_schedule_number`, `Data.mort_schedule`, unchanged,
  and the per-policy number cells (now reading the policy's number from its row);
- the inlined formulas that replaced cells keyed by floating-point values: the geometric market value adjustment
  factor in `mva_rate`, and the capped adjustment written out in `mva_pp` and `wd_mva_pp`;
- the released spelling: operands bound to names before `min` and `max`, the helper cell `mva_term_years`, and the
  released line breaks;
- the actuarial logic, and every refusal about the inputs or the contract, with the released model's messages: the
  issue-age bounds and the check that the mortality table reaches age 99 (`proj_len`); an attained age the
  mortality table lacks (`mort_rate_at`); a month before the later of the scenario's first and 0 (`scenario_rate`); the
  checks of every input table, including the bounds of 2**53 and the refusal of a negative age; the check that every
  numeric model point column holds numbers and that every point label is a whole number (both run when the model
  point table is loaded, in `Data.model_points`); the guards against division by zero (`mgsv_rate_statutory`,
  `mva_rate`, `lapse_dyn_rate`).

## 5. Guards that existed only for the arrays, and what happens instead

| released model | tables-only version |
|---|---|
| `Projection[i]` is the row position (0-based `idx`); an `idx` past the table raises `IndexError` at its first read | `Projection[point_id]`, the policy's label, the `point_id()` cell removed; a label the table lacks raises `KeyError` at the first read of the row |
| `scenario_rate` raises a `ValueError` naming the policy and the month when `t` is before the later of the scenario's first month and 0 | kept, with the released message, written as `t < max(sub.index[0], 0)` |
| `scenario_rate` clamps `t` to the last month the arrays hold, `read_last_mth`, 1,321 | not emulated: past month 1,321 the text reads the scenario's row for the month; `read_last_mth` removed (an array accident, below) |
| `wd_scheduled_pp` returns 0 past the array's last month | `key not in table.index` returns 0.0 |
| `surr_charge_rate` returns 0 outside the schedule's years | `key not in table.index` returns 0.0 |
| `mort_rate_at` raises a `ValueError` naming the policy and the age outside the table's ages for the sex | kept, with the released message, written as `key not in data.mort_rates_by_number().index` |
| `proj_len` refuses a policy whose mortality table stops before age 99, reading the table's last age from an extent array | kept, written as `(maturity_age - 1, mort_schedule()) not in data.mort_rates_by_number().index` |

The committed policies reach none of these error paths. The domain grid (`sech/harness/domaingrid.py`) calls every
`Projection` cell that reads a table, in both texts, directly, on the committed tables and doctored copies of each (a
key below the first, one past the last, a gap, the rows in reverse order): 116 cells and 972,237 calls with no
difference. Every call where both texts raise raises the same exception type in both. Its far variant adds a month-keyed row 1,500 months past each group's last and
raises its rates by 0.01. It finds no difference beyond the clamp: 60 calls of `scenario_rate`, `market_rate` and
`mva_ref_yield` at `t > 1321`, where the released model returns the rate at month 1,321 and the text the table's
row. They are listed in `sech/harness/grid_accidents/MYGA_US_SEC.json`. No projection of a valid point reaches them:
month 1,321 is the last month a projection of a valid point reads, so a later month is only a direct call.

The floor at 0 in `max(first, 0)` is kept from the released text. The rate scenario table is built in `Data` sorted
by scenario and month (`.sort_index()` after the released numbering), as the released text sorts what it reads, so
that `asof` and `sub.index[0]` do not depend on the order of the rows in the file.

## 6. DV01 and CS01 on the tables-only version

`dv01_sech` is `dv01_sec` (`dv01-sec.md`) on `MYGA_US_SECH` in place of
`MYGA_US_SEC`, run by `run_dv01_sech.py`. It values the shipped book on ESG path 1 at the closes before years 0, 1 and
2, on the base curve and on twelve key-rate curves, and reports DV01 and CS01 by tenor.

**Equality with `dv01_sec`.** On the shipped book of 14 policies, on the tables-only compiler `bc55fdd`
(`sech/harness/runs/dv01_equal.sh`):
- live modelx: every DV01 and CS01 entry and both totals bit-identical to `dv01_sec`'s;
- compiled, one worker, Direct and through Collect: bit-identical to `dv01_sec`'s and to live;
- compiled, four workers, Direct: bit-identical;
- compiled, four workers, Collect: worker subtotals change the order of the sums, as `dv01-sec.md` describes. Against
  live, the largest difference of an entry is 4.7e-10 (relative 1.6e-9); the DV01 total differs by 1.4e-9 and the
  CS01 total by 2.3e-9. Every entry is within `dv01-sec.md`'s tolerance (relative 1e-10 or absolute 1e-7). At 1,050
  policies, four workers through Collect differ from one worker by up to about 9e-8 an entry, in `dv01_sec`'s builds
  as in `dv01_sech`'s.

Compiled, the model gives live modelx's values, with no read warning, and passes the strict table-read switch.

**What differs from `dv01_sec`.** Lines and cells per file (code lines, as above; a cell is a top-level function):

| file | code lines `dv01_sec` → `dv01_sech` | functions | lines changed |
|---|---:|---:|---:|
| `actual.py` | 42 → 42 | 18 → 18 | +2/−2 |
| `compiled.py` | 116 → 116 | 6 → 6 | +1/−1 |
| `contract.py` | 31 → 31 | 4 → 4 | 0 |
| `market.py` | 54 → 54 | 6 → 6 | 0 |
| `model.py` | 152 → 153 | 13 → 13 | +15/−14 |
| `outer.py` | 55 → 55 | 9 → 9 | +3/−3 |
| `report.py` | 106 → 106 | 5 → 5 | +2/−2 |
| `sample.py` | 26 → 26 | 0 → 0 | +1/−1 |
| `valuation.py` | 50 → 50 | 23 → 23 | 0 |
| `run_dv01_sech.py` | 122 → 122 | 7 → 7 | +3/−3 |

Every changed line is one of three things:
- **keying by `point_id`** in place of the row position `idx`: `point_indices()`, `tuple(range(len(data.point_id())))`,
  becomes `point_ids()`, the book's labels; `Actual` and `Valuation` items, `Actual.collect(...).individual[...]`
  and the two Collect calls (`over={'point_id': ...}`) are keyed by it; the References copied from the model leave out
  `point_id` where they left out `idx`;
- **a vector read made a row read**: `_book_projection_end` reads `age_at_entry` and `duration_mth` from
  `model_points()` in place of the two `Data` vectors, which the tables-only text no longer has; and `scenario_table`,
  the tables-only text's per-policy scenario sub-table, is dropped with the three scenario cells `dv01_sec` already
  drops;
- **names**: `MYGA_US_SEC` → `MYGA_US_SECH`, `dv01_sec` → `dv01_sech`, the model name `MYGASECHDV01`.

`tests/test_fixed_deferred_annuity_us_sech_dv01.py` is `dv01_sec`'s test module ported the same way (the item of the
policy at position 7 is the item of `point_id` 8).

**Wall time.** Not given: two measurements of the Direct route at one worker on 1,050 policies disagree (1.26 and 1.04
times `dv01_sec`'s), and the cause is not found.

## 7. Limits

- **Row selection by position.** The compiler reads `model_point()["x"]` natively when the row is selected with
  `.loc[point_id]`, not with `.iloc[idx]`. The tables-only version keys the projection by `point_id`, default 1, where
  the released model keys it by `idx`, default 0.
- **Re-keying spelling.** Keying a lookup table by the numbers uses one `.rename(index=number, level=...)` line per
  table.
- **The sample that types the cells.** The build is typed from `sample_sech.py` on the committed policies. With a
  second, doctored instance added to the model point table (a numeric or blank label), the committed build's label
  accessors raise `TypeError` where live modelx returns a value; no value is wrong. Built from a sample that includes
  that instance, the build takes 3,128,080 instructions per projection, 1.337 times the released build's, and 750
  pandas calls run in the measured loop (on the compiler `ea86cae`).
- **Accepted limits of the compiler** (`sech/CASE-ALL.md`, section 5): 64-bit integers, tables fixed for the run,
  and a raise where live modelx returns NaN after a failed typed fallback.
- **Scope.** One model, instructions on the 14 committed policies, on the per-policy route.

## Appendix: reproduction

Released model: lifelib-products main `4de4d352`, whose `MYGA_US_SEC` is the text of the compile-step commit
`d9788b0c5b92bf7859bcd610518b3a34cd143120`. Tables-only version: this branch, folder
`lifelib/libraries/uslib/products/fixed_deferred_annuity/MYGA_US_SECH`, with `dv01_sech` and `run_dv01_sech.py`. The
code blocks in section 1 are the committed text with docstrings left out; the `# Space.cell` line above each cell is
added. Harness: `sech/harness/` (`sech.py count`, `values`, `build`, `check`, `ir`; `cellwise.py`; `blocks.py`;
`cellcost.py`; `domaingrid.py`).

Compilers: the tables-only compiler, modelx-cython fork `alexeybaran/modelx-cython` commit
`bc55fdd56ad992984c1b45dca4c5b7f7d89c3d26` (its code is on the branch `pr/tables`, commit
`f4b9416c31578c34e8d03eada71d16fb347da8e0`, with comments, documentation and test names changed), with modelx fork
commit `f83a55a0ca3b7f15896184234f2b8fd06a1da215`; the compiler with the fast-SEC change
`eb7fcc41fcf07e94938d06e9433dc0bc42b3e4df` with modelx `fec516d7e9b5813e7d40819a72731bd35fc2972f`; for `dv01_sec`'s
own figures, the Collect compiler `0cb1cb7f9dfeac4bff45df4ff0b96780f2cd725f`. Machine: a 4-core Intel Xeon at 2.30 GHz cloud container, free-threaded
CPython 3.14.6 with the GIL off, Cython 3.3.1, pandas 3.1.1, numpy 2.5.4, every C file compiled at `-O3`.

