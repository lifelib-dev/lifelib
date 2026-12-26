"""The model registry, and the locator that resolves it against this library.

Models are located relative to **this library directory**, so the suite runs from a clean
clone with no installation step, and keeps running from a copy made by
``lifelib.create()`` — where it tests *that copy's* models, which is the whole point of
shipping the tests inside the library.

That is why the path here is relative and not :data:`lifelib._dirs.TEMPLATES`: the
canonical locator resolves to the *installed* library, so a copy would silently test
lifelib's pristine models instead of the user's edited ones, and pass while proving
nothing.

:data:`MODELS` is the registry ``test_model_conventions_kr.py`` is parametrized over, so
registering a model here subjects it to the whole house style: it then either conforms or
fails.  The metadata records the projection basis, which is now **monthly on all ten**, the
age basis, which is *not* uniform and in Korea cannot be left implicit (see below), and that
none of them discount.  That last entry is a property of the library, not an omission:
every ``technical-notes.md`` specifies *gross liability cash flows* and leaves discounting,
the ``책임준비금``, the IFRS 17 CSM and the K-ICS 요구자본 to a separate layer that
consumes them.

**The SEC keys.**  KRLIB-SEC-PLAN.md puts a ``_SEC`` model beside each ``_S`` one, as
USLIB-SEC-PLAN.md did for uslib, UKLIB-SEC-PLAN.md for uklib and JPLIB-SEC-PLAN.md for
jplib, and the metadata keys that describe one are uslib's, with the meanings
``us_registry`` gives them (KRLIB-SEC-PLAN.md KR5).  ``"twin"`` names the S model an SEC
model is derived from; its presence is what makes an entry SEC (:func:`is_sec`).
``"stage"`` is ``"E"`` while an SEC model runs in force at ``t = 0`` but does not yet
compile, and ``"EC"`` once it does; the name does not change with it.  ``"param"`` names
the ``Projection`` parameter: ``"point_id"``, the default, or ``"idx"``, the position of a
model point in the ``Data`` vectors, which a compiled model takes as
``basiclife/BasicTerm_SC`` does.  ``"closing_pols_if"`` would mark a model whose
``pols_if`` is a closing count, as ``SPIA_US_SEC``'s and ``PA_UK_SEC``'s are, not the count
that weights row ``t``; the plan's §6 finds no krlib product that needs one.  A key of
krlib's own, ``"obligation_pols_if"``, marks ``Immediate_KR_SEC`` alone, whose ``pols_if``
is ``Immediate_KR_S``'s, the contracts on the books times the probability that a payment
obligation remains at the start of the month, which is neither the count that weights row
``t`` nor a closing count (KRLIB-SEC-PLAN.md §6.10 and §9, item 15); the conventions
confine it to that model, as uslib's confine ``"closing_pols_if"`` to ``SPIA_US_SEC``.  At
stage ``"EC"``, ``"reporting"`` names the model's label accessors, the S cells
that return a model point's text, which no other cell calls and which stay Python when the
model compiles; ``"reporting_columns"`` says what a label returns where that is not its
point's column of the label's own name; ``"python_calls"`` maps a ``Projection`` cell to the
Python builtins its formula may still call, or to a module's functions by their dotted
names, ``"math.exp"`` in jplib's ``LTC_JP_SEC``'s ``prev_rate``; and ``"engine"`` names S's
cells kept for a reader and for the twin identity that no compiled cell calls.
``us_registry``'s docstring gives each in full.  Read them through :func:`meta`, which hands
out a copy.

**Why :func:`point_keys` exists.**  An ``idx``-parameterized ``Projection`` is indexed by
position, not by table label.  The tables number their points from 1, so a test that indexes
such a model by label is off by one -- ``Projection[1]`` is the second point, and the first
is never projected -- and then fails at the last label, which lies past the end of every
vector, far from the line that caused it.  So no test indexes ``Projection`` by hand:
:func:`point_keys` gives the keys in table order, for whichever parameter the model takes,
and :func:`projection` turns a key into its ItemSpace.

**Why this is not in `conftest.py`.**  Six libraries now ship in-library suites, and
``conftest.py`` is a name pytest fixes.  Collecting them in one run puts several files
called ``conftest`` on ``sys.path``, one wins ``sys.modules``, and every ``from conftest
import LIB`` in *any* of the suites silently resolves to another library — a green run
against the wrong models, or the ``FileNotFoundError`` that revealed it in frlib.  The
registry therefore lives under a library-unique module name and ``conftest.py`` re-exports
it for its fixtures.

**Why the short names are English.**  Everywhere else in this library the English name
leads and the Korean name follows, which is the arrangement jplib, frlib and delib settled
on.  A model name cannot carry the Korean at all: it is a Python identifier and the name of
a directory on disk.  Nor is there much of a market short form to borrow — Korea says
"CI보험" and writes ``CI``, and after that the abbreviations run out — so the short names
are chosen rather than found, and the pairing to the Korean product is written down in the
library index rather than inferred.

Four of them are worth naming explicitly.  ``Medical_KR_S`` is 실손의료보험, the
**indemnity** reimbursement contract that sits on top of 국민건강보험 — it is not a daily
hospitalization benefit, and it is the only indemnity product anywhere in this repository;
the fixed-benefit third-sector chassis is ``Cancer_KR_S``.  ``LTC_KR_S`` is 간병보험,
private cover written on top of the public 노인장기요양보험 scheme, not that scheme itself,
and its trigger is the state's own 장기요양등급.  ``Pension_KR_S`` is 연금저축보험, the
tax-qualified *deferred* contract, and not the payout one, which is ``Immediate_KR_S``.
And ``Child_KR_S`` is 어린이보험, a bundled child health policy commonly written **in
utero**, which has no counterpart in any sister library.
"""
import operator
import pathlib

LIB = pathlib.Path(__file__).resolve().parents[1]

# ``ANNUAL`` is retained although no model currently carries it: the grid is a property a
# model declares rather than a property of the library, ``test_model_conventions_kr.py``
# resolves the name suffix from it, and a model added on an annual step would register here
# without a change to the suite.
ANNUAL = {"grid": "annual", "discounted": False}
MONTHLY = {"grid": "monthly", "discounted": False}

# The age basis is NOT uniform here, and leaving it implicit would be a modelling error
# rather than an omission.  Korea uses two age conventions and this library uses both,
# because its sources do.
#
# 보험나이 (*boheom nai*, insurance age) is the contractual age: months of age are rounded
# by the six-month rule, so a life 40 years and 7 months old is 41.  It is what every
# 보험료 산출 basis is graduated on, what a carrier's rate card is indexed by, and what the
# 경험생명표 — the industry table this library must proxy rather than ship — is built on.
#
# 만나이 (*man nai*, age last birthday) is what the **public statistical series** are
# published on: 통계청 완전생명표, 국가암등록통계 연령별 발생률, 국민건강보험공단
# 노인장기요양보험 통계연보 연령별 인정률.  Those series are the only citable basis for the
# three products whose decrements are morbidity rather than mortality, so those models are
# 만나이 models and say so.
#
# The mismatch is a modelled quantity and not a footnote: a 만나이 model point read against
# a 보험나이 rate table understates the rate by roughly half a year of ageing, and the
# models that straddle the two carry an explicit shift for it.  Recording the basis per
# model is what keeps them apart, and ``test_model_conventions_kr.py`` asserts that each
# model's ``Projection`` docstring names the basis registered here.
BOHEOM = {"age_basis": "보험나이"}   # insurance age, six-month rounding rule
MAN = {"age_basis": "만나이"}        # age last birthday, the public-statistics basis

# name -> (path relative to the library root, metadata)
#
# The name is <short name>_<country>_<grid>: a short English descriptor of the product,
# then KR, then _A for an annual step or _S for a monthly one.  The grid letters follow
# lifelib, where annuallife/TradLife_A is the annual-step model and basiclife/BasicTerm_S
# and savings/CashValue_SE are the monthly ones.  Every model in this library is monthly, so
# every name here carries `_S`; the `_A` half of the convention is still enforced by
# test_model_conventions_kr.py against the registry metadata, so a model added on an annual
# step would have to be named for it.  `S` carries a second sense in lifelib — scalar, one
# model point at a time, as against the vectorized `_M` models — and that is true of all ten
# here.
#
# This pairing is not derivable from the folder slug — "indemnity_medical" spelled out is
# unusable in a model name — so it lives here, and test_model_conventions_kr.py asserts
# that the name, the folder and the model's own _name all agree.
#
# An SEC model takes its twin's name with "EC" after the grid letter, and lives in its
# twin's product directory (KRLIB-SEC-PLAN.md KR1): E for running in force at t = 0, as
# basiclife/BasicTerm_SE does, C for compiling, as basiclife/BasicTerm_SC does.  The name is
# the family's from the model's first commit, at stage "E" as at "EC", so it never moves
# when the stage does.  Its entry is the twin's metadata plus the SEC keys:
#
#     "Term_KR_SEC": ("products/term_life/Term_KR_SEC",
#                     MONTHLY | BOHEOM | {"twin": "Term_KR_S", "stage": "E"}),
#
# with "param": "idx" and the "reporting" label accessors added at stage "EC", and there
# "reporting_columns" where a label returns another column, "python_calls" where a cell
# keeps a Python builtin or a module's function and "engine" where it keeps S's cells a
# compiled cell does not call; and "obligation_pols_if": True on Immediate_KR_SEC alone.
# Each is entered directly after its twin, with its INPUT_FILES set below.  Term_KR_SEC is
# the first, entered at M1 at stage "E" and moved to "EC" at M2, Immediate_KR_SEC the
# second, at M15, moved to "EC" at M16, Medical_KR_SEC the third, at M9, moved to "EC" at
# M10, WholeLife_KR_SEC the fourth, at M3, moved to "EC" at M4, VA_KR_SEC the fifth, at
# M17, moved to "EC" at M18, Cancer_KR_SEC the sixth, at M11, moved to "EC" at M12,
# LTC_KR_SEC the seventh, at M13, moved to "EC" at M14, Pension_KR_SEC the eighth, at
# M19, moved to "EC" at M20, CI_KR_SEC the ninth, at M5, moved to "EC" at M6, and
# Child_KR_SEC the tenth, at M7, moved to "EC" at M8.
MODELS = {
    # 보장성 — protection
    "WholeLife_KR_S": ("products/whole_life/WholeLife_KR_S", MONTHLY | BOHEOM),
    "WholeLife_KR_SEC": ("products/whole_life/WholeLife_KR_SEC",
                         MONTHLY | BOHEOM | {"twin": "WholeLife_KR_S", "stage": "EC",
                                             "param": "idx",
                                             "reporting": ("sex", "int_basis",
                                                           "lapse_basis")}),
    "Term_KR_S": ("products/term_life/Term_KR_S", MONTHLY | BOHEOM),
    "Term_KR_SEC": ("products/term_life/Term_KR_SEC",
                    MONTHLY | BOHEOM | {"twin": "Term_KR_S", "stage": "EC", "param": "idx",
                                        "reporting": ("sex", "renewal_type", "rate_class",
                                                      "maturity_form", "premium_mode",
                                                      "contract_boundary")}),
    "CI_KR_S": ("products/ci_insurance/CI_KR_S", MONTHLY | BOHEOM),
    "CI_KR_SEC": ("products/ci_insurance/CI_KR_SEC",
                  MONTHLY | BOHEOM | {"twin": "CI_KR_S", "stage": "EC", "param": "idx",
                                      "reporting": ("sex", "first_year_scope",
                                                    "lapse_basis"),
                                      "python_calls": {
                                          "lapse_rate": ("math.log", "math.exp")}}),
    # 제3보험 — third insurance (보험업법 제4조제1항제3호)
    "Medical_KR_S": ("products/indemnity_medical/Medical_KR_S", MONTHLY | MAN),
    "Medical_KR_SEC": ("products/indemnity_medical/Medical_KR_SEC",
                       MONTHLY | MAN | {"twin": "Medical_KR_S", "stage": "EC",
                                        "param": "idx", "reporting": ("sex",)}),
    "Cancer_KR_S": ("products/cancer/Cancer_KR_S", MONTHLY | MAN),
    "Cancer_KR_SEC": ("products/cancer/Cancer_KR_SEC",
                      MONTHLY | MAN | {"twin": "Cancer_KR_S", "stage": "EC", "param": "idx",
                                       "reporting": ("policy_id", "sex", "chassis",
                                                     "waiver_trigger", "cv_form")}),
    "LTC_KR_S": ("products/long_term_care/LTC_KR_S", MONTHLY | MAN),
    "LTC_KR_SEC": ("products/long_term_care/LTC_KR_SEC",
                   MONTHLY | MAN | {"twin": "LTC_KR_S", "stage": "EC", "param": "idx",
                                    "reporting": ("policy_id", "sex", "benefit_grade",
                                                  "prem_mode", "cv_form", "lapse_form"),
                                    "python_calls": {
                                        "prev_rate_at": ("math.exp",),
                                        "dem_prev_at": ("math.exp",),
                                        "sub65_factor_at": ("math.exp",),
                                        "disclosed_inc_at": ("math.log", "math.exp"),
                                        "mort_force_at": ("math.log",),
                                        "mort_force_light_at": ("math.log",),
                                        "mort_force_care_at": ("math.log",),
                                        "dem_inc_rate_at": ("math.log",)},
                                    "engine": ("prev_param", "lapse_param", "dem_param",
                                               "share_ge_at", "share_slope_at",
                                               "av_ratio_at")}),
    "Child_KR_S": ("products/child/Child_KR_S", MONTHLY | BOHEOM),
    "Child_KR_SEC": ("products/child/Child_KR_SEC",
                     MONTHLY | BOHEOM | {"twin": "Child_KR_S", "stage": "EC", "param": "idx",
                                         "reporting": ("policy_id", "sex", "payer_sex",
                                                       "cv_form", "lapse_basis"),
                                         "engine": ("basis_param", "mort_series",
                                                    "lapse_param", "inc_pivots",
                                                    "inc_rate_at", "refund_build",
                                                    "refund_taper")}),
    # 저축·연금 — savings and annuity
    "Pension_KR_S": ("products/pension_savings/Pension_KR_S", MONTHLY | BOHEOM),
    "Pension_KR_SEC": ("products/pension_savings/Pension_KR_SEC",
                       MONTHLY | BOHEOM | {"twin": "Pension_KR_S", "stage": "EC",
                                           "param": "idx",
                                           "reporting": ("sex", "payout_form",
                                                         "mort_vintage", "lapse_basis",
                                                         "decl_path_id", "guar_ladder",
                                                         "mort_table_issue",
                                                         "mort_table_struck"),
                                           "engine": ("pricing_basis", "expense_basis",
                                                      "tax_basis", "mort_anchor"),
                                           "python_calls": {
                                               "mort_rate_law": ("math.exp", "round")}}),
    "VA_KR_S": ("products/variable_annuity/VA_KR_S", MONTHLY | BOHEOM),
    "VA_KR_SEC": ("products/variable_annuity/VA_KR_SEC",
                  MONTHLY | BOHEOM | {"twin": "VA_KR_S", "stage": "EC", "param": "idx",
                                      "reporting": ("policy_id", "sex", "fund_set",
                                                    "scenario_id", "crediting_basis"),
                                      "engine": ("fund_ids", "charge_rate")}),
    "Immediate_KR_S": ("products/immediate_annuity/Immediate_KR_S", MONTHLY | BOHEOM),
    "Immediate_KR_SEC": ("products/immediate_annuity/Immediate_KR_SEC",
                         MONTHLY | BOHEOM | {"twin": "Immediate_KR_S", "stage": "EC",
                                             "param": "idx",
                                             "reporting": ("shape", "sex", "retention_basis",
                                                           "crediting_basis"),
                                             "engine": ("annuity_factor_certain",
                                                        "accum_factor"),
                                             "obligation_pols_if": True}),
}


# name -> the exact set of input files a full sweep of the shipped model point table reads.
#
# ``test_model_conventions_kr.py`` asserts this set, not merely that whatever was read was
# read once.  Counting only the files that happen to be read makes the check self-
# fulfilling: a file that stops being read drops out of the counter, and the read-once
# assertion then passes over less coverage rather than failing.  Registering the set is
# what turns "each file is read once per model" into a statement about *which* files.
#
# It also fixes how far the sweep has to run: a model that first reads some table at model
# point 7 of 9 would drop out of a check over a truncated table.
#
# Regenerate with ``python tools/gen_input_files.py lifelib/libraries/krlib`` rather than
# editing by hand — a load-bearing map that is hand-transcribed is how it goes stale.
INPUT_FILES = {
    "CI_KR_S": {
        "ci_incidence_table.csv", "lapse_table.csv", "model_point_table.csv",
        "mort_table.csv"},
    "CI_KR_SEC": {
        "ci_cohort_sec.csv", "ci_incidence_table.csv", "lapse_table.csv",
        "model_point_table_sec.csv", "mort_table.csv"},
    "Cancer_KR_S": {
        "care_table.csv", "incidence_table.csv", "lapse_table.csv",
        "model_point_table.csv", "mort_table.csv", "survival_table.csv",
        "tier_share_table.csv", "tier_table.csv"},
    "Cancer_KR_SEC": {
        "care_table.csv", "diag_cohorts_sec.csv", "incidence_table.csv",
        "lapse_table.csv", "model_point_table_sec.csv", "mort_table.csv",
        "survival_table.csv", "tier_share_table.csv", "tier_table.csv"},
    "Child_KR_S": {
        "av_table.csv", "basis_table.csv", "incidence_table.csv", "lapse_table.csv",
        "model_point_table.csv", "mort_table.csv", "neonatal_table.csv"},
    "Child_KR_SEC": {
        "av_table.csv", "basis_table.csv", "incidence_table.csv", "lapse_table.csv",
        "model_point_table_sec.csv", "mort_table.csv", "neonatal_table.csv"},
    "Immediate_KR_S": {
        "charge_table.csv", "crediting_table.csv", "model_point_table.csv",
        "mort_table.csv"},
    "Immediate_KR_SEC": {
        "charge_table.csv", "crediting_table.csv", "model_point_table_sec.csv",
        "mort_table.csv"},
    "LTC_KR_S": {
        "av_table.csv", "dementia_table.csv", "grade_share_table.csv",
        "incidence_table.csv", "lapse_table.csv", "model_point_table.csv",
        "mort_table.csv", "prevalence_table.csv"},
    "LTC_KR_SEC": {
        "ann_cohorts_sec.csv", "av_table.csv", "dementia_table.csv",
        "grade_share_table.csv", "incidence_table.csv", "lapse_table.csv",
        "model_point_table_sec.csv", "mort_table.csv", "prevalence_table.csv"},
    "Medical_KR_S": {
        "claim_shape_table.csv", "lapse_table.csv", "model_point_table.csv",
        "mort_table.csv", "oop_ceiling_table.csv", "severity_table.csv",
        "utilisation_table.csv"},
    "Medical_KR_SEC": {
        "claim_shape_table.csv", "lapse_table.csv", "model_point_table_sec.csv",
        "mort_table.csv", "oop_ceiling_table.csv", "severity_table.csv",
        "utilisation_table.csv"},
    "Pension_KR_S": {
        "decl_rate_table.csv", "expense_table.csv", "guar_rate_table.csv",
        "lapse_table.csv", "model_point_table.csv", "mort_anchor_table.csv",
        "mort_table.csv", "pricing_table.csv", "tax_table.csv"},
    "Pension_KR_SEC": {
        "decl_rate_table_sec.csv", "expense_table.csv", "guar_rate_table_sec.csv",
        "lapse_table.csv", "model_point_table_sec.csv", "mort_anchor_table.csv",
        "mort_table.csv", "pricing_table.csv", "tax_table.csv"},
    "Term_KR_S": {
        "lapse_table.csv", "model_point_table.csv", "mort_table.csv",
        "prem_rate_table.csv", "rate_class_table.csv"},
    "Term_KR_SEC": {
        "lapse_pool_sec.csv", "lapse_table.csv", "model_point_table_sec.csv",
        "mort_table.csv", "prem_rate_table.csv", "rate_class_table.csv"},
    "VA_KR_S": {
        "charge_table.csv", "crediting_table.csv", "fund_table.csv", "lapse_table.csv",
        "model_point_table.csv", "mort_table.csv", "return_scenario.csv",
        "risk_prem_table.csv"},
    "VA_KR_SEC": {
        "charge_table.csv", "crediting_table.csv", "fund_table.csv", "lapse_table.csv",
        "model_point_table_sec.csv", "mort_table.csv", "return_scenario.csv",
        "risk_prem_table.csv"},
    "WholeLife_KR_S": {"lapse_table.csv", "model_point_table.csv", "mort_table.csv"},
    "WholeLife_KR_SEC": {
        "lapse_table.csv", "model_point_table_sec.csv", "mort_table.csv",
        "reinstate_pipeline_sec.csv"},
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
