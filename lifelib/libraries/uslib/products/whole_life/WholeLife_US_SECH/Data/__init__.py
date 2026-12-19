# modelx: pseudo-python
# This file is part of a modelx model.
# It can be imported as a Python module, but functions defined herein
# are model formulas and may not be executable as standard Python.

"""Input data shared by every by-policy projection.

The six input CSVs are read here, **once per model**, and referenced from
:mod:`~.WholeLife_US_SEC.Projection` as ``data``. :mod:`~.WholeLife_US_SEC.Projection` is
parameterized by ``point_id``, so each ``Projection[N]`` is a separate ItemSpace with
its own cells cache; if the readers lived there, every model point would re-read every
file. Holding them in an unparameterized Space reads each file once no matter how many
policies are projected.

Inputs are **external files**: plain CSVs in the model folder's parent directory,
``products/whole_life/``, rather than data stored inside the model. The model folder
therefore holds nothing but formulas — no ``_data/``, no IOSpec, no embedded values —
so a diff of the model shows logic changes only. This follows
``annuallife.TradLife_A``; contrast ``basiclife.BasicTerm_S``, which keeps its inputs
*inside* the model through modelx's IOSpec machinery.

The consequence worth knowing: **the model is not portable on its own.** Copying the
``WholeLife_US_SEC`` folder without its parent's CSVs produces a model that reads and
then fails on first evaluation.

**Five of the tables are WholeLife_US_S's.** The guaranteed cash value schedule, the net
single premiums, the nonforfeiture net level premiums, the guaranteed mortality and the
final-expense premium rates are the files :mod:`~.WholeLife_US_S` reads, read here in
place: one copy of each table serves both models, so an edit to one reaches both. The
model point table is this model's own, ``model_point_table_sec.csv``; it sits beside
``WholeLife_US_S``'s ``model_point_table.csv``, which this model never opens.

:func:`input_dir` resolves the directory from ``_model.path.parent`` at run time, so
the model works wherever the repository is checked out. Each table has a filename
Reference and a reader Cells:

======================  ==========================  ==============================
Reference               Cells                       File
======================  ==========================  ==============================
model_point_file        model_point_table()         model_point_table_sec.csv
cv_file                 cv_table()                  cv_table.csv
nsp_file                nsp_table()                 nsp_table.csv
np_guar_file            np_guar_table()             np_guar_table.csv
mort_table_file         mort_table()                mort_table.csv
premium_rates_file      premium_rates()             premium_rates.csv
======================  ==========================  ==============================

**The model point table is checked as it is read.** Nine of its columns are the
in-force interface: ``policy_count`` and ``duration_mth``, as in
``basiclife.BasicTerm_SE``, and the seven columns of an in-force policy's opening
state. :func:`model_point_table` refuses a table that lacks any of them, repeats a
``point_id``, holds a count or a duration no policy can have, or holds an opening state
no policy can be in. The checks run in turn, and the first that fails raises, naming the
missing column or every point that fails it. It also refuses a policy to be issued more
than ``future_horizon_mth`` months after the valuation date, 120 months as shipped:
future new business is written over a stated horizon, so that no frame runs longer than
cover from issue plus that horizon. Set to 0, the Reference refuses future new business
altogether. Whether a point is still in cover at the valuation date is a rule of the
product rather than of the table, and ``Projection.proj_len`` checks it.

**What the projection reads.** ``Projection.model_point`` reads a point's row of
:func:`model_points`, the table as read with three numbers beside each point: its cash
value schedule, ``cv_schedule``, and the numbers of its sex in the mortality and net
single premium tables, ``mort_schedule`` and ``nsp_schedule``. Those three tables are
read keyed by the numbers, :func:`cv_table_by_number`, :func:`mort_table_by_number` and
:func:`nsp_table_by_number`; the final-expense rates and the net level premiums are read
as the files key them. Loading :func:`model_points` also runs the checks of the model
point columns and of every table (:func:`point_id` to :func:`nsp_schedules`), so a value
a cap, a ``min`` or a ``max`` reads that is not a number in its range, or a key that is
not whole or appears twice, is refused before any projection, naming the file, the
column and every point, key or line at fault.

The four guarantee-basis tables belong together. ``mort_table.csv`` holds the
guaranteed mortality ``q^g``, ``nsp_table.csv`` the endowment-at-100 net single
premiums that price paid-up additions, ``np_guar_table.csv`` the nonforfeiture net
level premium that the dividend's interest margin is credited on, and ``cv_table.csv``
the guaranteed cash value schedule. The technical notes' first "known modeling
pitfall" is exactly a mismatch between them, and it prescribes regenerating all four
from one 2017 CSO / 4% source.

**The shipped four are not one construction, and no set carrying the worked example's
anchors could be.** On a single mortality basis at 4% the notes' own definition
collapses to ``NNLP = 1000 d NSP_45 / (1 - NSP_45)``, so the worked example's
``NNLP = 13.00`` forces ``NSP_45 = 0.252616`` and hence ``NSP_55 <= 0.252616 x 1.04^10
= 0.373933`` — short of the worked example's ``NSP_55 = 0.42``, whatever mortality is
assumed. Each shipped table is therefore pinned to its own worked-example anchor
independently: ``q^g_54 = 0.00320``, ``NSP_55 = 0.42``, ``NP_g = 13.00``, and 95.00 and
112.00 per $1,000 on the policy-year 9 and 10 rows of the cash value schedule — the
worked example's ``CV_107`` and ``CV_119``. The anchor cell, in force 108 months at the
valuation date, reaches them as ``cv_pp_anniv(9)``, the value entering its ``t = 0``,
which ``WholeLife_US_S`` reads as ``cv_pp(107)``, and as ``cv_pp(11)``, its tenth
anniversary, ``WholeLife_US_S``'s month 119. Reconciling ``nsp_table.csv`` with
``mort_table.csv`` would need a guarantee interest rate falling from 5.99% at age 45
to 0.02% at age 99. ``model.md`` and the ``Projection`` docstring carry the
arithmetic; a test pins the mismatch by age so it cannot quietly close.

What *is* guaranteed, because the two consequences the pitfall names would otherwise
bite, is the pair of endpoints: ``nsp = 1.000000`` at attained age 100, so the
paid-up-additions cash value reaches paid-up-additions face at maturity, and
``cv_per_1000 = 1000.00`` on the last policy year of each cell — the schedule's
``policy_year = 100 - issue_age`` row, read by the model at ``t = proj_len() - 1`` — so
the base block endows at face.
Both are asserted by the tests. Every rate is also **sex-distinct**, as the notes
require — including the pay-to-100 cash value schedule.

To swap in a licensed mortality basis, replace ``mort_table.csv`` with a same-schema
file, or point ``mort_table_file`` at a different name, then clear the cache. No
formula changes — but regenerate ``nsp_table.csv``, ``np_guar_table.csv`` and
``cv_table.csv`` from the same basis, or the pitfall above is exactly what happens.
Doing so is the only way to satisfy the notes' one-basis instruction, and it will stop
the worked example reproducing. Replacing the files changes :mod:`~.WholeLife_US_S`
too, which reads the same ones.
"""

from modelx.serialize.jsonvalues import *

_formula = None

_bases = []

_allow_none = None

_spaces = []

# ---------------------------------------------------------------------------
# Cells

def input_dir():
    """The directory holding the input CSVs: the model folder's parent.

    Inputs are *external* files, not data stored inside the model, so the model
    folder is pure formulas.  The path is resolved at run time from where the model
    was read, following ``annuallife.TradLife_A``.
    """
    return _model.path.parent                                        # noqa: F821


def model_point_table():
    """The model point table, read from *model_point_table_sec.csv* and checked.

    Indexed by ``point_id``. Nine columns are the in-force interface: ``policy_count``
    and ``duration_mth``, the completed policy months at the valuation date, as in
    ``basiclife.BasicTerm_SE``, and the seven columns of the opening state, per policy,
    as the policy stands at the start of month 0, before any month-0 event:

    * ``pua_face_init``, ``loan_bal_init`` and ``div_accum_init``: the paid-up-additions
      face, the loan and the accumulation balance entering month 0;
    * ``pua_face_prev_anniv_init`` and ``loan_bal_prev_anniv_init``: the same face and
      loan at the anniversary that opened the policy year under way, the one on or
      before the valuation date, and ``div_prev_anniv_init``, the dividend credited
      there;
    * ``prem_cum_init``: the gross premium paid before the valuation date.

    The rest are ``WholeLife_US_S``'s, except ``row_kind``, ``source_policy_id`` and
    ``source_mth``, which record where the generator took each shipped row from and which
    no formula reads.

    The checks run over the whole table at once, and the first that fails raises
    ``ValueError``, naming the missing column or every point it fails on:

    * the nine in-force columns are present;
    * no ``point_id`` appears twice;
    * ``policy_count`` is a number, zero or more;
    * ``duration_mth`` is a whole number of months: positive for a policy in force, 0
      for one issued at the valuation date, negative for one issued later;
    * ``duration_mth`` is below ``2**53`` months, which the projection's ``int`` would
      not read exactly;
    * no policy is issued more than ``future_horizon_mth`` months after the valuation
      date, so ``duration_mth`` is ``-future_horizon_mth`` or more. At 0 the model takes
      no future new business, and the message says so; a negative horizon is itself
      refused;
    * each opening-state column is a number, zero or more;
    * a policy not yet in force, ``duration_mth`` 0 or less, has no opening state: it is
      issued with none;
    * the non-participating final-expense design has no paid-up additions and no
      dividend;
    * only the ACCUM option has an accumulation balance, which on any other the
      projection would drop from every benefit;
    * on a point valued on a policy anniversary, ``duration_mth`` a multiple of 12, the
      two anniversary columns equal the two entering month 0, which are the same
      instant;
    * in the first policy year, ``duration_mth`` 1 to 11, the year opened at issue and
      has credited no dividend yet, so the three anniversary columns hold their issue
      values, 0, and so does ``div_accum_init``.

    A point whose paid-up additions at the anniversary exceed those entering month 0 is
    accepted. The model never shrinks the block, so such a row records a partial
    surrender of additions, which the model does not implement, and it is projected
    from the values it gives.
    """
    name = model_point_file                                          # noqa: F821
    table = pd.read_csv(input_dir() / name, index_col="point_id")    # noqa: F821
    state = ("pua_face_init", "pua_face_prev_anniv_init", "loan_bal_init",
             "loan_bal_prev_anniv_init", "div_accum_init", "div_prev_anniv_init",
             "prem_cum_init")
    for column in ("policy_count", "duration_mth", *state):
        if column not in table.columns:
            raise ValueError(f"{name} has no {column} column")
    repeated = table.index[table.index.duplicated()].unique().tolist()
    if repeated:
        raise ValueError(f"{name}: point_id {repeated} appears more than once")
    count = pd.to_numeric(table["policy_count"], errors="coerce")    # noqa: F821
    bad = table.index[~((count >= 0) & (count < float("inf")))].tolist()
    if bad:
        raise ValueError(f"{name}: policy_count must be a number, zero or more; it is "
                         f"not at point_id {bad}")
    months = pd.to_numeric(table["duration_mth"], errors="coerce")   # noqa: F821
    bad = table.index[~(months % 1 == 0)].tolist()
    if bad:
        raise ValueError(f"{name}: duration_mth must be a whole number of months; it "
                         f"is not at point_id {bad}")
    bad = table.index[months >= 2.0 ** 53].tolist()
    if bad:
        raise ValueError(f"{name}: duration_mth must be below 2**53 months; it is not at "
                         f"point_id {bad}")
    horizon = future_horizon_mth                                     # noqa: F821
    if horizon < 0:
        raise ValueError(f"future_horizon_mth must be 0 months or more, not {horizon}")
    bad = table.index[months < -horizon].tolist()
    if bad and horizon == 0:
        raise ValueError(f"{name}: duration_mth must be 0 or more: this model takes no "
                         f"future new business; it is not at point_id {bad}")
    if bad:
        raise ValueError(f"{name}: duration_mth must be -{horizon} or more, a policy "
                         f"issued at most {horizon} months after the valuation date; it "
                         f"is not at point_id {bad}")
    values = {c: pd.to_numeric(table[c], errors="coerce") for c in state}  # noqa: F821
    for column, v in values.items():
        bad = table.index[~((v >= 0) & (v < float("inf")))].tolist()
        if bad:
            raise ValueError(f"{name}: {column} must be a number, zero or more; it is "
                             f"not at point_id {bad}")
    for column, v in values.items():
        bad = table.index[(months <= 0) & (v != 0)].tolist()
        if bad:
            raise ValueError(f"{name}: {column} must be 0 on a policy not yet in force, "
                             f"duration_mth 0 or less; it is not at point_id {bad}")
    non_par = table["product"] != "WL_PAR"
    for column in ("pua_face_init", "pua_face_prev_anniv_init", "div_prev_anniv_init"):
        bad = table.index[non_par & (values[column] != 0)].tolist()
        if bad:
            raise ValueError(f"{name}: {column} must be 0 on a non-participating "
                             f"product, which pays no dividend; it is not at point_id "
                             f"{bad}")
    bad = table.index[(table["dividend_option"] != "ACCUM")
                      & (values["div_accum_init"] != 0)].tolist()
    if bad:
        raise ValueError(f"{name}: div_accum_init must be 0 unless dividend_option is "
                         f"ACCUM; it is not at point_id {bad}")
    on_anniv = (months > 0) & (months % 12 == 0)
    for anniv, now in (("pua_face_prev_anniv_init", "pua_face_init"),
                       ("loan_bal_prev_anniv_init", "loan_bal_init")):
        bad = table.index[on_anniv & (values[anniv] != values[now])].tolist()
        if bad:
            raise ValueError(f"{name}: on a point valued on a policy anniversary, "
                             f"duration_mth a multiple of 12, {anniv} must equal {now}; "
                             f"it does not at point_id {bad}")
    first_year = (months > 0) & (months < 12)
    for column in ("pua_face_prev_anniv_init", "loan_bal_prev_anniv_init",
                   "div_accum_init", "div_prev_anniv_init"):
        bad = table.index[first_year & (values[column] != 0)].tolist()
        if bad:
            raise ValueError(f"{name}: {column} must be 0 in the first policy year, "
                             f"duration_mth 1 to 11, which opened at issue and has "
                             f"credited no dividend yet; it is not at point_id {bad}")
    return table


def cv_table():
    """The guaranteed cash value schedule per $1,000 of face, from *cv_table.csv*."""
    return pd.read_csv(                                              # noqa: F821
        input_dir() / cv_file,                                       # noqa: F821
        index_col=["premium_period", "sex", "issue_age", "policy_year"])


def nsp_table():
    """The endowment-at-100 net single premiums by attained age, from *nsp_table.csv*."""
    return pd.read_csv(                                              # noqa: F821
        input_dir() / nsp_file, index_col=["sex", "age"])            # noqa: F821


def np_guar_table():
    """The nonforfeiture net level premiums per $1,000, from *np_guar_table.csv*."""
    return pd.read_csv(                                              # noqa: F821
        input_dir() / np_guar_file,                                  # noqa: F821
        index_col=["premium_period", "sex", "issue_age"])


def mort_table():
    """The guaranteed mortality table by sex and age, read from *mort_table.csv*."""
    return pd.read_csv(                                              # noqa: F821
        input_dir() / mort_table_file, index_col=["sex", "age"])     # noqa: F821


def premium_rates():
    """The final-expense premium rates per $1,000, read from *premium_rates.csv*."""
    return pd.read_csv(                                              # noqa: F821
        input_dir() / premium_rates_file,                            # noqa: F821
        index_col=["product", "sex", "risk_class", "issue_age"])




def model_points():
    """The model point table the projection reads: :func:`model_point_table` with each
    point's three schedule numbers as columns.

    ``Projection.model_point`` selects a point's row here by its ``point_id``, and every
    attribute a ``Projection`` cell uses is read from that row by column name. Three
    columns are added to the file's: ``cv_schedule``, ``mort_schedule`` and
    ``nsp_schedule``, the numbers :func:`cv_schedule`, :func:`mort_schedule` and
    :func:`nsp_schedule` give the point, which key the re-keyed tables
    :func:`cv_table_by_number`, :func:`mort_table_by_number` and
    :func:`nsp_table_by_number`.

    The first lines run the checks of the model point columns and of the two tables read
    one key a point, :func:`point_id` to :func:`np_guar_rows`, when the table is loaded,
    so that a point or a table they refuse is refused before any projection; their
    results are not used here.
    """
    point_id()
    issue_age()
    face_amount()
    annual_premium()
    pua_rider_premium()
    term_blend_target()
    loan_utilization()
    premium_period_code()
    prem_cycle()
    premium_rate_rows()
    np_guar_rows()
    table = model_point_table().copy()
    table["cv_schedule"] = cv_schedule()
    table["mort_schedule"] = mort_schedule()
    table["nsp_schedule"] = nsp_schedule()
    return table


def cv_table_by_number():
    """The guaranteed cash values per $1,000, keyed by schedule number and policy year.

    *cv_table.csv*, checked by :func:`cv_schedules`, with its premium period, sex and
    issue age replaced by the number :func:`cv_schedule` gives that key, numbered the
    same way, and the policy year and the value read by their value as numbers.
    ``Projection.cv_pp_anniv`` reads it at ``(cv_schedule(), y)``.
    """
    cv_schedules()
    cv = cv_table().reset_index()
    cv = cv.assign(**{"issue_age": pd.to_numeric(cv["issue_age"])})  # noqa: F821
    number = {}
    for key, _ in cv.groupby(["premium_period", "sex", "issue_age"], dropna=False):
        number[(key[0], key[1], int(key[2]))] = len(number) + 1
    keys = zip(cv["premium_period"].tolist(), cv["sex"].tolist(), cv["issue_age"].tolist())
    schedules = [number[(period, sex, int(age))] for period, sex, age in keys]
    years = pd.to_numeric(cv["policy_year"]).to_numpy(dtype="int64")  # noqa: F821
    values = pd.to_numeric(cv["cv_per_1000"]).to_numpy(dtype="float64")  # noqa: F821
    index = pd.MultiIndex.from_arrays([schedules, years],            # noqa: F821
                                      names=["cv_schedule", "policy_year"])
    return pd.DataFrame({"cv_per_1000": values}, index=index)        # noqa: F821


def mort_table_by_number():
    """*mort_table.csv*, checked by :func:`mort_schedules`, keyed by the number
    :func:`mort_schedule` gives each sex in place of the sex, and the age.
    """
    mort_schedules()
    number = {}
    for key, _ in mort_table().reset_index().groupby(["sex"], dropna=False):
        number[key[0]] = len(number) + 1
    return mort_table().rename(index=number, level="sex")


def nsp_table_by_number():
    """*nsp_table.csv*, checked by :func:`nsp_schedules`, keyed by the number
    :func:`nsp_schedule` gives each sex in place of the sex, and the age.
    """
    nsp_schedules()
    number = {}
    for key, _ in nsp_table().reset_index().groupby(["sex"], dropna=False):
        number[key[0]] = len(number) + 1
    return nsp_table().rename(index=number, level="sex")


def point_id():
    """The ``point_id`` of every model point, in table order: int64 [point].

    ``Projection`` is keyed by the label, so every label must be a whole number; one that
    is not is refused, naming every such label. :func:`model_points` runs this check when
    the table is loaded; the vector itself is not read.
    """
    table = model_point_table()
    labels = pd.to_numeric(pd.Series(table.index), errors="coerce")  # noqa: F821
    bad = table.index[~(labels % 1 == 0).to_numpy()].tolist()
    if bad:
        raise ValueError(f"{model_point_file}: point_id must be a whole number; "
                         f"{bad} is not")
    return labels.to_numpy(dtype="int64")


def issue_age():
    """The issue age (ANB) of every model point: int64 [point].

    The attained age it opens indexes *mort_table.csv*, whose rate
    ``Projection.mort_rate`` caps, and keys the cash value schedule, the net level premium
    and the final-expense rate, so an age that is not a finite number, blank, text or
    infinite, is refused, naming every point that carries one: numpy would read a blank or
    infinite age as the least int64, without a word. So is one of ``2**53`` or more in
    size, which numpy would read as the least int64 once past int64, before the cast.
    Otherwise the age is read as ``WholeLife_US_S`` reads it, ``int`` of the number: a
    fraction truncates toward zero, so 45.5 projects as 45, and -0.5 as 0, which
    ``proj_len`` then issues, as ``WholeLife_US_S`` does.
    """
    table = model_point_table()
    ages = pd.to_numeric(table["issue_age"], errors="coerce")       # noqa: F821
    bad = table.index[~((ages > -float("inf")) & (ages < float("inf")))].tolist()
    if bad:
        raise ValueError(f"{model_point_file}: issue_age must be a finite number; it is "
                         f"not at point_id {bad}")
    bad = table.index[~(ages.abs() < 2.0 ** 53)].tolist()
    if bad:
        raise ValueError(f"{model_point_file}: issue_age must be below 2**53 in size; it "
                         f"is not at point_id {bad}")
    return ages.to_numpy(dtype="int64")


def face_amount():
    """The base face amount F of every model point: float64 [point].

    A number, zero or more: the face reaches the dividend's floor, the term-blend gap and
    the cap on the layer through the net amount at risk, so a blank, text, infinite or
    negative face is refused, naming every point that carries one.
    """
    table = model_point_table()
    faces = pd.to_numeric(table["face_amount"], errors="coerce")    # noqa: F821
    bad = table.index[~((faces >= 0) & (faces < float("inf")))].tolist()
    if bad:
        raise ValueError(f"{model_point_file}: face_amount must be a number, zero or "
                         f"more; it is not at point_id {bad}")
    return faces.to_numpy(dtype="float64")


def annual_premium():
    """The participating design's gross annual premium G, its model point's: float64
    [point].

    ``Projection.premium_pp_ann`` reads it on the participating design alone, where it is
    a number, zero or more, or the point is refused: the premium reaches the
    REDUCE_PREM offset's ``max``. Final expense prices its premium from
    *premium_rates.csv* and leaves the column blank, NaN here, which no formula reads; a
    number there is held to the same rule, and anything else is refused. Each refusal
    names every point that carries one.
    """
    table = model_point_table()
    column = table["annual_premium"]
    premiums = pd.to_numeric(column, errors="coerce")               # noqa: F821
    par = table["product"] == "WL_PAR"
    number = (premiums >= 0) & (premiums < float("inf"))
    bad = table.index[~(number | (~par & column.isna()))].tolist()
    if bad:
        raise ValueError(f"{model_point_file}: annual_premium must be a number, zero or "
                         f"more, or blank off the participating design; it is not at "
                         f"point_id {bad}")
    return premiums.to_numpy(dtype="float64")


def pua_rider_premium():
    """The annual paid-up-additions rider premium of every model point: float64 [point].

    A number, zero or more, or it is refused, naming every point that carries one: the
    rider's additions reach the dividend's floor and the term-blend gap.
    """
    table = model_point_table()
    premiums = pd.to_numeric(table["pua_rider_premium"], errors="coerce")  # noqa: F821
    bad = table.index[~((premiums >= 0) & (premiums < float("inf")))].tolist()
    if bad:
        raise ValueError(f"{model_point_file}: pua_rider_premium must be a number, zero "
                         f"or more; it is not at point_id {bad}")
    return premiums.to_numpy(dtype="float64")


def term_blend_target():
    """TF, the term-blend rider's target face, of every model point: float64 [point].

    A number, zero or more, or it is refused, naming every point that carries one: the
    term-blend gap's ``max`` and the layer's ``min`` read it.
    """
    table = model_point_table()
    targets = pd.to_numeric(table["term_blend_target"], errors="coerce")  # noqa: F821
    bad = table.index[~((targets >= 0) & (targets < float("inf")))].tolist()
    if bad:
        raise ValueError(f"{model_point_file}: term_blend_target must be a number, zero "
                         f"or more; it is not at point_id {bad}")
    return targets.to_numpy(dtype="float64")


def loan_utilization():
    """The share of the cash value held as a loan, of every model point: float64 [point].

    A share, so a number from 0 to 1, or it is refused, naming every point that carries
    one: the loan reaches the dividend's floor through the interest margin.
    """
    table = model_point_table()
    shares = pd.to_numeric(table["loan_utilization"], errors="coerce")  # noqa: F821
    bad = table.index[~((shares >= 0) & (shares <= 1))].tolist()
    if bad:
        raise ValueError(f"{model_point_file}: loan_utilization must be a number from 0 "
                         f"to 1; it is not at point_id {bad}")
    return shares.to_numpy(dtype="float64")


def premium_period_code():
    """The premium period of every model point, as its code: int64 [point].

    TO_100 0, PAY_10 1, PAY_20 2, TO_65 3, in the order ``product-spec.md`` lists them.
    ``Projection`` compares the text itself; this decode is kept for its check, which
    :func:`model_points` runs when the table is loaded: any other period is refused,
    naming every point that carries it, where ``Projection.policy_term`` would raise
    ``invalid premium_period`` once a projection reached it.
    """
    table = model_point_table()
    codes = {"TO_100": 0, "PAY_10": 1, "PAY_20": 2, "TO_65": 3}
    period = table["premium_period"]
    bad = table.index[~period.isin(list(codes))].tolist()
    if bad:
        raise ValueError(f"{model_point_file}: premium_period must be TO_100, PAY_10, "
                         f"PAY_20 or TO_65; it is not at point_id {bad}")
    return period.map(codes).to_numpy(dtype="int64")


def prem_cycle():
    """Months between premium instalments, decoded from ``premium_mode``: int64 [point].

    A 12, SA 6, Q 3, M 1, the arithmetic of the mode, as ``Projection.prem_cycle`` has
    it. Kept for its check, which :func:`model_points` runs when the table is loaded: any
    other mode is refused, naming every point that carries it, where
    ``Projection.modal_factor`` would raise once a projection reached it.
    """
    table = model_point_table()
    cycles = {"A": 12, "SA": 6, "Q": 3, "M": 1}
    mode = table["premium_mode"]
    bad = table.index[~mode.isin(list(cycles))].tolist()
    if bad:
        raise ValueError(f"{model_point_file}: premium_mode must be A, SA, Q or M; it is "
                         f"not at point_id {bad}")
    return mode.map(cycles).to_numpy(dtype="int64")


def premium_rate_rows():
    """The number of rates in *premium_rates.csv*, each checked: an int.

    A rate is keyed by product, sex, risk class and issue age, the key
    ``WholeLife_US_S``'s ``premium_rate`` looks it up by. The issue age is read by its
    value, as that lookup matches it, so one written ``65.0`` is 65; one that is not a
    whole number, text among them, is refused, naming every such age. A key that
    appears twice is refused, naming every such key: the lookup would return two rates.
    And every ``rate_per_1000`` must be a number, zero or more, whether or not a point
    carries its key, since the final-expense premium it prices reaches the REDUCE_PREM
    offset's ``max`` and the acquisition charge; the refusal names every key at fault.
    :func:`model_points` runs it when the model point table is loaded, before
    ``Projection.premium_rate`` reads the table by key.
    """
    rates = premium_rates().reset_index()
    ages = pd.to_numeric(rates["issue_age"], errors="coerce")       # noqa: F821
    bad = rates["issue_age"][~(ages % 1 == 0)].tolist()
    if bad:
        raise ValueError(f"{premium_rates_file}: issue_age must be a whole number; {bad} "
                         f"is not")
    keys = list(zip(rates["product"].tolist(), rates["sex"].tolist(),
                    rates["risk_class"].tolist(), ages.to_numpy(dtype="int64").tolist()))
    seen, repeated = set(), []
    for key in keys:
        if key in seen and key not in repeated:
            repeated.append(key)
        seen.add(key)
    if repeated:
        raise ValueError(f"{premium_rates_file}: a rate appears more than once for the "
                         f"product, sex, risk_class and issue_age {repeated}")
    values = pd.to_numeric(rates["rate_per_1000"], errors="coerce")  # noqa: F821
    ok = ((values >= 0) & (values < float("inf"))).tolist()
    bad = [keys[i] for i in range(len(keys)) if not ok[i]]
    if bad:
        raise ValueError(f"{premium_rates_file}: rate_per_1000 must be a number, zero or "
                         f"more; it is not at the product, sex, risk_class and issue_age "
                         f"{bad}")
    return len(keys)


def np_guar_rows():
    """The number of net level premiums in *np_guar_table.csv*, each checked: an int.

    A premium is keyed by premium period, sex and issue age, the key
    ``WholeLife_US_S``'s ``np_guar`` looks it up by, the issue age read by its value. As
    :func:`premium_rate_rows` checks its table: an issue age that is not a whole number,
    text among them, and a key that appears twice are refused, naming every one, and
    every ``np_guar_per_1000`` must be a number, zero or more, whether or not a point
    carries its key, since the interest margin it enters reaches the dividend's floor.
    :func:`model_points` runs it when the model point table is loaded.
    """
    premiums = np_guar_table().reset_index()
    ages = pd.to_numeric(premiums["issue_age"], errors="coerce")    # noqa: F821
    bad = premiums["issue_age"][~(ages % 1 == 0)].tolist()
    if bad:
        raise ValueError(f"{np_guar_file}: issue_age must be a whole number; {bad} is "
                         f"not")
    keys = list(zip(premiums["premium_period"].tolist(), premiums["sex"].tolist(),
                    ages.to_numpy(dtype="int64").tolist()))
    seen, repeated = set(), []
    for key in keys:
        if key in seen and key not in repeated:
            repeated.append(key)
        seen.add(key)
    if repeated:
        raise ValueError(f"{np_guar_file}: a net level premium appears more than once for "
                         f"the premium_period, sex and issue_age {repeated}")
    values = pd.to_numeric(premiums["np_guar_per_1000"], errors="coerce")  # noqa: F821
    ok = ((values >= 0) & (values < float("inf"))).tolist()
    bad = [keys[i] for i in range(len(keys)) if not ok[i]]
    if bad:
        raise ValueError(f"{np_guar_file}: np_guar_per_1000 must be a number, zero or "
                         f"more; it is not at the premium_period, sex and issue_age {bad}")
    return len(keys)


def cv_schedules():
    """The number of cash value schedules in *cv_table.csv*, each checked: an int.

    A schedule is the table's rows for one premium period, sex and issue age, numbered
    from 1 in the order of those keys, as :func:`cv_schedule` numbers them. The issue
    age and the policy years are read by their value, as ``WholeLife_US_S``'s lookup
    matches them, so a year written ``9.0`` is year 9. An issue age that is not a whole
    number, text among them, is refused, naming every such age; then a schedule whose
    policy years are not whole numbers, text among them, leave a gap, repeat or start
    below 1 is refused, naming it. Once every schedule's years are checked, a cash value
    that is not a number, zero or more, is refused, naming every schedule that holds
    one, whether or not a point carries it, and every such policy year in it: the cash
    value reaches the dividend's floor and the surrender value. :func:`cv_schedule` and
    :func:`cv_table_by_number` run it first.
    """
    cv = cv_table().reset_index()
    ages = pd.to_numeric(cv["issue_age"], errors="coerce")          # noqa: F821
    bad = cv["issue_age"][~(ages % 1 == 0)].unique().tolist()
    if bad:
        raise ValueError(f"{cv_file}: issue_age must be a whole number; {bad} is not")
    # The columns go to assign as a dict: the export rewrites a keyword argument named as
    # a cell of this Space, issue_age, into self.issue_age=, which does not compile, in a
    # formula that names that cell.  A keyword named as no Data cell, the age=, mort_rate=
    # and nsp= of the mortality and net single premium tables below, Projection cells all,
    # is kept as written.
    years = pd.to_numeric(cv["policy_year"], errors="coerce")       # noqa: F821
    values = pd.to_numeric(cv["cv_per_1000"], errors="coerce")      # noqa: F821
    cv = cv.assign(**{"issue_age": ages, "policy_year": years, "cv_per_1000": values})
    groups = cv.groupby(["premium_period", "sex", "issue_age"], dropna=False)
    found = []
    for key, rows in groups:
        name = (f"the schedule of premium_period {key[0]}, sex {key[1]}, issue_age "
                f"{int(key[2])}")
        y = rows["policy_year"]
        whole = bool((y % 1 == 0).all())
        if (not whole or y.min() < 1
                or sorted(y.tolist()) != list(range(int(y.min()), int(y.max()) + 1))):
            raise ValueError(f"{cv_file}: {name} must run in whole policy years from 1 or "
                             f"more, without a gap or a repeat")
        v = rows["cv_per_1000"]
        bad = y[~((v >= 0) & (v < float("inf")))].to_numpy(dtype="int64").tolist()
        if bad:
            found.append(f"{name}, at policy year {bad}")
    if found:
        where = ", nor in ".join(found)
        raise ValueError(f"{cv_file}: cv_per_1000 must be a number, zero or more; it is "
                         f"not in {where}")
    return groups.ngroups


def cv_schedule():
    """Each model point's cash value schedule, its number in :func:`cv_table_by_number`:
    int64 [point].

    The schedule of the point's premium period, sex and issue age, the key
    ``WholeLife_US_S`` looks the cash value up by, matched by value. A point whose key has
    no schedule has 0, a number the re-keyed table does not hold, so that
    ``Projection.cv_pp_anniv`` refuses every year of it, naming the point, where
    ``WholeLife_US_S``'s lookup raised ``KeyError``. :func:`cv_schedules` has checked the
    table.
    """
    cv_schedules()
    cv = cv_table().reset_index()
    cv = cv.assign(**{"issue_age": pd.to_numeric(cv["issue_age"])})  # noqa: F821
    number = {}
    for key, _ in cv.groupby(["premium_period", "sex", "issue_age"], dropna=False):
        number[(key[0], key[1], int(key[2]))] = len(number) + 1
    table = model_point_table()
    periods, sexes = table["premium_period"].tolist(), table["sex"].tolist()
    out = np.zeros(len(periods), dtype="int64")                      # noqa: F821
    for i in range(len(periods)):
        out[i] = number.get((periods[i], sexes[i], int(issue_age()[i])), 0)
    return out


def mort_schedules():
    """The number of guaranteed mortality schedules in *mort_table.csv*, one a sex, each
    checked: an int.

    A schedule is the table's rows for one sex, numbered from 1 in the order of the sexes,
    as :func:`mort_schedule` numbers them. An age is read by its value, as
    ``WholeLife_US_S``'s lookup matches it, so one written ``54.0`` is 54; one that is
    not a whole number, text among them, is refused, naming every such age. A schedule
    whose ages leave a gap, repeat or start below 0 is refused, naming its sex. Then
    every ``mort_rate`` must be a number from 0 to 1, a probability, whether or not a
    point carries its sex: ``Projection.mort_rate`` caps the best-estimate rate built on
    it, and the term-blend layer divides by the scale rate. The refusal names every sex
    and age at fault. :func:`mort_table_by_number` and :func:`mort_schedule` run it
    first.
    """
    mort = mort_table().reset_index()
    ages = pd.to_numeric(mort["age"], errors="coerce")              # noqa: F821
    bad = mort["age"][~(ages % 1 == 0)].tolist()
    if bad:
        raise ValueError(f"{mort_table_file}: an age must be a whole number; {bad} is not")
    rates = pd.to_numeric(mort["mort_rate"], errors="coerce")       # noqa: F821
    mort = mort.assign(age=ages, mort_rate=rates)
    groups = mort.groupby(["sex"], dropna=False)
    found = []
    for key, rows in groups:
        a = rows["age"].to_numpy(dtype="int64").tolist()
        first, last = min(a), max(a)
        if first < 0 or sorted(a) != list(range(first, last + 1)):
            raise ValueError(f"{mort_table_file}: the ages of sex {key[0]} must run from "
                             f"{first} to {last} without a gap or a repeat, none negative")
        q = rows["mort_rate"]
        bad = rows["age"][~((q >= 0) & (q <= 1))].to_numpy(dtype="int64").tolist()
        if bad:
            found.append(f"sex {key[0]}, age {bad}")
    if found:
        where = ", nor at ".join(found)
        raise ValueError(f"{mort_table_file}: mort_rate must be a number from 0 to 1; it "
                         f"is not at {where}")
    return groups.ngroups


def mort_schedule():
    """Each model point's guaranteed mortality schedule, its number in
    :func:`mort_table_by_number`: int64 [point].

    The schedule of the point's sex, the key ``WholeLife_US_S`` looks the rate up by
    beside the age. A sex the table lacks is 0, a number the re-keyed table does not hold, so
    that ``Projection.mort_rate_guar_at`` refuses every age of it, naming the point, where
    ``WholeLife_US_S``'s lookup raised ``KeyError``.
    """
    mort_schedules()
    number = {}
    for key, _ in mort_table().reset_index().groupby(["sex"], dropna=False):
        number[key[0]] = len(number) + 1
    sexes = model_point_table()["sex"].tolist()
    out = np.zeros(len(sexes), dtype="int64")                        # noqa: F821
    for i in range(len(sexes)):
        out[i] = number.get(sexes[i], 0)
    return out


def nsp_schedules():
    """The number of net single premium schedules in *nsp_table.csv*, one a sex, each
    checked: an int.

    Numbered and checked as :func:`mort_schedules` numbers and checks the mortality
    schedules, but for the value: every ``nsp`` must be a number above 0, whether or not
    a point carries its sex, since the paid-up additions are bought by dividing by it and
    their value reaches the dividend's floor. A price per unit of face is no probability,
    and a negative interest rate would take it past 1, so no upper bound is set. The
    refusal names every sex and age at fault. :func:`nsp_table_by_number` and
    :func:`nsp_schedule` run it first.
    """
    nsps = nsp_table().reset_index()
    ages = pd.to_numeric(nsps["age"], errors="coerce")              # noqa: F821
    bad = nsps["age"][~(ages % 1 == 0)].tolist()
    if bad:
        raise ValueError(f"{nsp_file}: an age must be a whole number; {bad} is not")
    values = pd.to_numeric(nsps["nsp"], errors="coerce")            # noqa: F821
    nsps = nsps.assign(age=ages, nsp=values)
    groups = nsps.groupby(["sex"], dropna=False)
    found = []
    for key, rows in groups:
        a = rows["age"].to_numpy(dtype="int64").tolist()
        first, last = min(a), max(a)
        if first < 0 or sorted(a) != list(range(first, last + 1)):
            raise ValueError(f"{nsp_file}: the ages of sex {key[0]} must run from "
                             f"{first} to {last} without a gap or a repeat, none negative")
        v = rows["nsp"]
        bad = rows["age"][~((v > 0) & (v < float("inf")))].to_numpy(dtype="int64").tolist()
        if bad:
            found.append(f"sex {key[0]}, age {bad}")
    if found:
        where = ", nor at ".join(found)
        raise ValueError(f"{nsp_file}: nsp must be a number above 0; it is not at {where}")
    return groups.ngroups


def nsp_schedule():
    """Each model point's net single premium schedule, its number in
    :func:`nsp_table_by_number`: int64 [point].

    The schedule of the point's sex, 0 for a sex the table lacks, which
    ``Projection.nsp`` refuses at every age, naming the point, as :func:`mort_schedule`.
    """
    nsp_schedules()
    number = {}
    for key, _ in nsp_table().reset_index().groupby(["sex"], dropna=False):
        number[key[0]] = len(number) + 1
    sexes = model_point_table()["sex"].tolist()
    out = np.zeros(len(sexes), dtype="int64")                        # noqa: F821
    for i in range(len(sexes)):
        out[i] = number.get(sexes[i], 0)
    return out


# ---------------------------------------------------------------------------
# References

model_point_file = "model_point_table_sec.csv"

cv_file = "cv_table.csv"

nsp_file = "nsp_table.csv"

np_guar_file = "np_guar_table.csv"

mort_table_file = "mort_table.csv"

premium_rates_file = "premium_rates.csv"

future_horizon_mth = 120

pd = ("Module", "pandas")

np = ("Module", "numpy")
