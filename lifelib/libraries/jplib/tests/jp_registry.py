"""The model registry, and the locator that resolves it against this library.

Models are located relative to **this library directory**, so the suite runs from a clean
clone with no installation step, and keeps running from a copy made by
``lifelib.create()`` — where it tests *that copy's* models, which is the whole point of
shipping the tests inside the library.

That is why the path here is relative and not :data:`lifelib._dirs.TEMPLATES`: the
canonical locator resolves to the *installed* library, so a copy would silently test
lifelib's pristine models instead of the user's edited ones, and pass while proving
nothing.

:data:`MODELS` is the registry ``test_model_conventions_jp.py`` is parametrized over, so
registering a model here subjects it to the whole house style: it then either conforms or
fails.  The metadata records the projection basis and that none of the models discount.

**Every model in this library now runs on a monthly grid**, so :data:`ANNUAL` is unused by
:data:`MODELS` and is kept only so that a model added on an annual step can still be
registered.  It was not always so: 定期保険, 終身保険, 養老保険 and 個人年金保険 were annual-step
models, and the conversion is what gives the library one grid.  What it did **not** change
is the contractual constructions underneath — the 解約返戻金, the 保険料積立金, the 責任準備金
and every schedule quoted by policy year are still defined at the 年単位の契約応当日 in the
four converted models, with the monthly projection reading them between anniversaries.

The "discounted" entry is a property of the library, not an omission: every
``technical-notes.md`` specifies *gross liability cash flows* and leaves discounting and
reserves to a separate layer that consumes them.

**The SEC keys.**  JPLIB-SEC-PLAN.md puts a ``_SEC`` model beside each ``_S`` one, as
USLIB-SEC-PLAN.md did for uslib and UKLIB-SEC-PLAN.md for uklib, and the metadata keys that
describe one are uslib's, with the meanings ``us_registry`` gives them (JPLIB-SEC-PLAN.md
J5).  ``"twin"`` names the S model an SEC model is derived from; its presence is what makes
an entry SEC (:func:`is_sec`).  ``"stage"`` is ``"E"`` while an SEC model runs in force at
``t = 0`` but does not yet compile, and ``"EC"`` once it does; the name does not change with
it.  ``"param"`` names the ``Projection`` parameter: ``"point_id"``, the default, or
``"idx"``, the position of a model point in the ``Data`` vectors, which a compiled model
takes as ``basiclife/BasicTerm_SC`` does.  ``"closing_pols_if"`` would mark a model whose
``pols_if`` is a closing count, as ``SPIA_US_SEC``'s and ``PA_UK_SEC``'s are, not the count
that weights row ``t``; the plan's §6 finds no jplib product that needs one.  At stage
``"EC"``, ``"reporting"`` names the model's label accessors, the S cells that return a
model point's text, which no other cell calls and which stay Python when the model
compiles; ``"reporting_columns"`` says what a label returns where that is not
its point's column of the label's own name; ``"python_calls"`` maps a ``Projection`` cell
to the Python builtins its formula may still call, or to a module's functions by their
dotted names, ``"math.exp"`` in ``LTC_JP_SEC``'s ``prev_rate``; and ``"engine"`` names S's
cells kept for a reader and for the twin identity that no compiled cell calls.
``us_registry``'s docstring gives each in full.  Read them through :func:`meta`, which
hands out a copy.

**Why :func:`point_keys` exists.**  An ``idx``-parameterized ``Projection`` is indexed by
position, not by table label.  The tables number their points from 1, so a test that indexes
such a model by label is off by one -- ``Projection[1]`` is the second point, and the first
is never projected -- and then fails at the last label, which lies past the end of every
vector, far from the line that caused it.  So no test indexes ``Projection`` by hand:
:func:`point_keys` gives the keys in table order, for whichever parameter the model takes,
and :func:`projection` turns a key into its ItemSpace.

**Why this is not in `conftest.py`.**  Three libraries now ship in-library suites, and
``conftest.py`` is a name pytest fixes.  Collecting them in one run puts several files
called ``conftest`` on ``sys.path``, one wins ``sys.modules``, and every ``from conftest
import LIB`` in *any* of the suites silently resolves to another library — a green run
against the wrong models, or the ``FileNotFoundError`` that revealed it.  The registry
therefore lives under a library-unique module name and ``conftest.py`` re-exports it for
its fixtures.

**Why the short names are English.**  Everywhere else in this library the Japanese name
leads, because it is what the product is called.  A model name cannot follow: it is a
Python identifier and the name of a directory on disk.  Japanese products also have no
settled Latin abbreviation the way a RILA or a SPIA does, so there is nothing to borrow —
uslib and uklib take the market's own short name, and here there is none to take.  The
names below are therefore short English descriptors, and the pairing to the Japanese
product is written down in the library index rather than inferred.

Two of them are worth naming explicitly.  ``IncomeTerm_JP_S`` is 収入保障保険, whose
benefit is a **death** benefit paid as a monthly income to the end of the term — the UK
family income benefit shape, sold in Japan as a product in its own right.  It is not
income protection in uklib's sense, where ``IP_UK_S`` insures disability.  And ``LTC_JP_S``
is 介護保険, private nursing-care cover written on top of the public 公的介護保険 scheme,
not that scheme itself.
"""
import operator
import pathlib

LIB = pathlib.Path(__file__).resolve().parents[1]

ANNUAL = {"grid": "annual", "discounted": False}
MONTHLY = {"grid": "monthly", "discounted": False}

# The age basis is NOT uniform here, and it is not ``ANB`` — the value uslib and uklib
# carry.  Japan uses two age conventions and this library uses both, because the products
# do: 満年齢 (*man nenrei*, age last birthday) is what most 契約年齢 tables and model points
# are stated on, while 保険年齢 (*hoken nenrei*, insurance age, nearest birthday) is what
# 個人年金保険 quotes and, more importantly, what 標準生命表2018 itself is graduated on.
#
# That mismatch is a modelled quantity rather than a footnote: a model whose points are
# 満年齢 reading a 保険年齢 table understates the rate, and the models that care carry an
# explicit shift for it.  Recording the basis per model is what keeps the two apart.
MAN = {"age_basis": "満年齢"}       # age last birthday
HOKEN = {"age_basis": "保険年齢"}   # insurance age, nearest birthday

# name -> (path relative to the library root, metadata)
#
# The name is <short name>_<country>_<grid>: a short English descriptor of the product,
# then JP, then _A for an annual step or _S for a monthly one.  The grid letters follow
# lifelib, where annuallife/TradLife_A is the annual-step model and basiclife/BasicTerm_S
# and savings/CashValue_SE are the monthly ones.  All nine here are _S, and the letter
# carries lifelib's second sense as well: scalar, one model point at a time, as against
# the vectorized _M models.
#
# This pairing is not derivable from the folder slug — "individual_annuity" spelled out is
# unusable in a model name — so it lives here, and test_model_conventions_jp.py asserts
# that the name, the folder and the model's own _name all agree.
#
# An SEC model takes its twin's name with "EC" after the grid letter, and lives in its
# twin's product directory (JPLIB-SEC-PLAN.md J1): E for running in force at t = 0, as
# basiclife/BasicTerm_SE does, C for compiling, as basiclife/BasicTerm_SC does.  The name is
# the family's from the model's first commit, at stage "E" as at "EC", so it never moves
# when the stage does.  Its entry is the twin's metadata plus the SEC keys:
#
#     "Term_JP_SEC": ("products/term_life/Term_JP_SEC",
#                     MONTHLY | MAN | {"twin": "Term_JP_S", "stage": "E"}),
#
# with "param": "idx" and the "reporting" label accessors added at stage "EC", and there
# "reporting_columns" where a label returns another column, "python_calls" where a cell
# keeps a Python builtin or a module's function and "engine" where it keeps S's cells a
# compiled cell does not call.  Each is entered directly after its twin, with its
# INPUT_FILES set below.
MODELS = {
    # Protection
    "Term_JP_S": ("products/term_life/Term_JP_S", MONTHLY | MAN),
    "Term_JP_SEC": ("products/term_life/Term_JP_SEC",
                    MONTHLY | MAN | {"twin": "Term_JP_S", "stage": "EC", "param": "idx",
                                     "reporting": ("sex", "term_type", "premium_mode",
                                                   "contract_boundary")}),
    "IncomeTerm_JP_S": ("products/income_guarantee/IncomeTerm_JP_S", MONTHLY | MAN),
    "IncomeTerm_JP_SEC": ("products/income_guarantee/IncomeTerm_JP_SEC",
                          MONTHLY | MAN | {"twin": "IncomeTerm_JP_S", "stage": "EC",
                                           "param": "idx",
                                           "reporting": ("sex", "rate_class",
                                                         "premium_mode")}),
    # Savings
    "WholeLife_JP_S": ("products/whole_life/WholeLife_JP_S", MONTHLY | MAN),
    "WholeLife_JP_SEC": ("products/whole_life/WholeLife_JP_SEC",
                         MONTHLY | MAN | {"twin": "WholeLife_JP_S", "stage": "EC",
                                          "param": "idx",
                                          "reporting": ("sex", "dividend_type")}),
    "Endowment_JP_S": ("products/endowment/Endowment_JP_S", MONTHLY | MAN),
    "Endowment_JP_SEC": ("products/endowment/Endowment_JP_SEC",
                         MONTHLY | MAN | {"twin": "Endowment_JP_S", "stage": "EC",
                                          "param": "idx",
                                          "reporting": ("policy_id", "cell", "sex",
                                                        "ph_sex", "schedule_id",
                                                        "dividend_type")}),
    "FXWholeLife_JP_S": ("products/fx_whole_life/FXWholeLife_JP_S", MONTHLY | MAN),
    "FXWholeLife_JP_SEC": ("products/fx_whole_life/FXWholeLife_JP_SEC",
                           MONTHLY | MAN | {"twin": "FXWholeLife_JP_S", "stage": "EC",
                                            "param": "idx",
                                            "reporting": ("shape", "sex", "currency",
                                                          "idb_basis", "target_action"),
                                            "engine": ("charge_param",)}),
    # Third sector (第三分野)
    "Medical_JP_S": ("products/medical/Medical_JP_S", MONTHLY | MAN),
    "Medical_JP_SEC": ("products/medical/Medical_JP_SEC",
                       MONTHLY | MAN | {"twin": "Medical_JP_S", "stage": "EC",
                                        "param": "idx",
                                        "reporting": ("chassis", "sex", "prem_period_type",
                                                      "prem_mode"),
                                        "reporting_columns": {
                                            "prem_period_type": "prem_period"}}),
    "Cancer_JP_S": ("products/cancer/Cancer_JP_S", MONTHLY | MAN),
    "Cancer_JP_SEC": ("products/cancer/Cancer_JP_SEC",
                      MONTHLY | MAN | {"twin": "Cancer_JP_S", "stage": "EC",
                                       "param": "idx",
                                       "reporting": ("policy_id", "chassis", "sex",
                                                     "prem_period_type", "prem_mode",
                                                     "waiver_trigger"),
                                       "reporting_columns": {
                                           "prem_period_type": "prem_period"},
                                       "engine": ("mort_rate_at_age", "sex_factor")}),
    "LTC_JP_S": ("products/nursing_care/LTC_JP_S", MONTHLY | MAN),
    "LTC_JP_SEC": ("products/nursing_care/LTC_JP_SEC",
                   MONTHLY | MAN | {"twin": "LTC_JP_S", "stage": "EC",
                                    "param": "idx",
                                    "reporting": ("policy_id", "sex", "grade_lump",
                                                  "grade_annuity", "grade_waiver",
                                                  "annuity_test", "prem_mode",
                                                  "prem_period_type"),
                                    "reporting_columns": {
                                        "prem_period_type": "prem_period"},
                                    "python_calls": {"prev_rate": ("math.exp",)},
                                    "engine": ("prev_param", "grade_share", "prev_grade",
                                               "inc_rate", "inc_rate_mth")}),
    # Annuity — the one product quoted on 保険年齢 rather than 満年齢
    "Annuity_JP_S": ("products/individual_annuity/Annuity_JP_S", MONTHLY | HOKEN),
    "Annuity_JP_SEC": ("products/individual_annuity/Annuity_JP_SEC",
                       MONTHLY | HOKEN | {"twin": "Annuity_JP_S", "stage": "EC",
                                          "param": "idx",
                                          "reporting": ("sex", "payout_form"),
                                          "python_calls": {
                                              "makeham_coeff": ("math.log",),
                                              "mort_rate_graduated": ("math.exp",
                                                                      "math.log",
                                                                      "round")},
                                          "engine": ("pricing_basis", "expense_basis",
                                                     "mort_anchor_ages",
                                                     "lapse_rate_mean")}),
}


# name -> the exact set of input files a full sweep of the shipped model point table reads.
#
# ``test_model_conventions_jp.py`` asserts this set, not merely that whatever was read was
# read once.  Counting only the files that happen to be read makes the check self-
# fulfilling: a file that stops being read drops out of the counter, and the read-once
# assertion then passes over less coverage rather than failing.  Registering the set is
# what turns "each file is read once per model" into a statement about *which* files.
#
# It also fixes how far the sweep has to run.  Eight of the nine models read every file
# they need on the very first model point, but ``FXWholeLife_JP_S`` does not:
# ``fx_path_table.csv`` is first read at model point 7 of 8, because the 為替 path only
# differs from the flat TTM there.  A check over a truncated table would drop it silently.
INPUT_FILES = {
    "Annuity_JP_S": {
        "commute_factor_table.csv", "expense_table.csv", "lapse_table.csv",
        "model_point_table.csv", "mort_anchor_table.csv", "mort_table.csv",
        "pricing_table.csv"},
    "Annuity_JP_SEC": {
        "commute_factor_table.csv", "expense_table.csv", "lapse_table.csv",
        "model_point_table_sec.csv", "mort_anchor_table.csv", "mort_table.csv",
        "pricing_table.csv"},
    "Cancer_JP_S": {
        "hosp_stay_table.csv", "incidence_table.csv", "lapse_table.csv",
        "model_point_table.csv", "mort_table.csv", "sex_factor_table.csv",
        "survival_table.csv"},
    "Cancer_JP_SEC": {
        "hosp_stay_table.csv", "incidence_table.csv", "lapse_table.csv",
        "locked_pipeline_sec.csv", "model_point_table_sec.csv", "mort_table.csv",
        "sex_factor_table.csv", "survival_table.csv"},
    "Endowment_JP_S": {
        "benefit_schedule_table.csv", "lapse_table.csv", "model_point_table.csv",
        "mort_table.csv"},
    "Endowment_JP_SEC": {
        "benefit_schedule_table.csv", "lapse_table.csv", "model_point_table_sec.csv",
        "mort_table.csv"},
    "FXWholeLife_JP_S": {
        "charge_table.csv", "fx_path_table.csv", "lapse_table.csv",
        "model_point_table.csv", "mort_table.csv"},
    "FXWholeLife_JP_SEC": {
        "charge_table.csv", "fx_path_sec.csv", "lapse_table.csv",
        "model_point_table_sec.csv", "mort_table.csv"},
    "IncomeTerm_JP_S": {
        "lapse_table.csv", "model_point_table.csv", "mort_table.csv",
        "rate_class_table.csv"},
    "IncomeTerm_JP_SEC": {
        "annuities_guar_sec.csv", "lapse_table.csv", "model_point_table_sec.csv",
        "mort_table.csv", "rate_class_table.csv", "reinst_pipeline_sec.csv"},
    "LTC_JP_S": {
        "grade_share_table.csv", "lapse_table.csv", "model_point_table.csv",
        "mort_table.csv", "prevalence_table.csv"},
    "LTC_JP_SEC": {
        "ann_cohorts_sec.csv", "grade_share_table.csv", "lapse_table.csv",
        "model_point_table_sec.csv", "mort_table.csv", "prevalence_table.csv"},
    "Medical_JP_S": {
        "incidence_table.csv", "lapse_table.csv", "los_table.csv",
        "model_point_table.csv", "mort_table.csv"},
    "Medical_JP_SEC": {
        "incidence_table.csv", "lapse_table.csv", "los_table.csv",
        "model_point_table_sec.csv", "mort_table.csv"},
    "Term_JP_S": {
        "lapse_table.csv", "model_point_table.csv", "mort_table.csv",
        "prem_rate_table.csv"},
    "Term_JP_SEC": {
        "lapse_pool_sec.csv", "lapse_table.csv", "model_point_table_sec.csv",
        "mort_table.csv", "prem_rate_table.csv"},
    "WholeLife_JP_S": {
        "lapse_table.csv", "model_point_table.csv", "mort_table.csv"},
    "WholeLife_JP_SEC": {
        "apl_cohort_sec.csv", "lapse_table.csv", "model_point_table_sec.csv",
        "mort_table.csv"},
}


def model_path(name):
    """Absolute path to a model folder, from its entry in :data:`MODELS`."""
    return LIB / MODELS[name][0]


def meta(name):
    """The metadata registered for ``name``, as a dict of its own.

    A copy, so that a test that sets a key on it sets it for no other entry, and no other
    test.  Keys an entry does not carry are absent rather than defaulted, so a caller states
    its default where it reads one: ``meta(n).get("param", "point_id")``.
    """
    return dict(MODELS[name][1])


def is_sec(name):
    """Whether ``name`` is SEC, i.e. registered with the ``"twin"`` it is derived from."""
    return "twin" in MODELS[name][1]


def _parameter(model):
    """The name of the ``Projection`` parameter, which must be one the helpers here know."""
    parameters = tuple(model.Projection.parameters or ())
    if parameters in (("point_id",), ("idx",)):
        return parameters[0]
    raise ValueError(
        f"{model.name}: Projection is parameterized by {parameters!r}; the registry "
        "helpers know ('point_id',), the table label, and ('idx',), its position")


def point_keys(model):
    """The key of each model point's ``Projection`` ItemSpace, in table order.

    The table labels when ``Projection`` is parameterized by ``point_id``; the positions
    ``0 .. n-1`` when it is parameterized by ``idx``, where position ``i`` is row ``i`` of
    ``model.Data.model_point_table()`` -- the row the ``Data`` vectors hold at ``i``.  Any
    other parameter raises ``ValueError``: a key of an unknown kind is exactly the error
    this helper exists to prevent, so it is not guessed at.
    """
    table = model.Data.model_point_table()
    if _parameter(model) == "idx":
        return list(range(len(table)))
    return list(table.index)


def projection(model, key):
    """The ``Projection`` ItemSpace for ``key``, one of :func:`point_keys`.

    modelx builds an ItemSpace for any argument at all, so a key the table does not have --
    position 0 on a ``point_id`` model, the last label on an ``idx`` one, a label of the
    wrong type -- would otherwise surface later, as whatever error the first lookup inside
    the projection raises.  It raises ``KeyError`` here instead.  What it cannot catch is a
    valid key of the wrong kind, such as label 1 on an ``idx`` model, which is also
    position 1; that is why the keys come from :func:`point_keys` and not from the table.
    A position is passed on as a Python ``int``, whatever integer type it arrived as.
    """
    table = model.Data.model_point_table()
    if _parameter(model) == "idx":
        try:
            position = operator.index(key)
        except TypeError:
            position = None
        if position is None or not 0 <= position < len(table):
            raise KeyError(
                f"{model.name}: {key!r} is not a position 0 .. {len(table) - 1}; an idx "
                "Projection is indexed by position, as point_keys() gives")
        return model.Projection[position]
    if key not in table.index:
        raise KeyError(f"{model.name}: no model point labelled {key!r}")
    return model.Projection[key]
