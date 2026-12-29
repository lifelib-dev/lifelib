"""The model registry, and the locator that resolves it against this library.

Models are located relative to **this library directory**, so the suite runs from a clean
clone with no installation step, and keeps running from a copy made by
``lifelib.create()`` — where it tests *that copy's* models, which is the whole point of
shipping the tests inside the library.

That is why the path here is relative and not :data:`lifelib._dirs.TEMPLATES`: the
canonical locator resolves to the *installed* library, so a copy would silently test
lifelib's pristine models instead of the user's edited ones, and pass while proving
nothing.

:data:`MODELS` is the registry ``test_model_conventions_de.py`` is parametrized over, so
registering a model here subjects it to the whole house style: it then either conforms or
fails.  The metadata records the projection basis — every model in this library now runs
on a monthly grid — and records that none of them discount.  That last entry is a property
of the library, not an omission:
every ``technical-notes.md`` specifies *gross liability cash flows* and leaves discounting,
the ``Deckungsrückstellung`` and Solvency II technical provisions to a separate layer that
consumes them.

**The SEC keys.**  DELIB-SEC-PLAN.md puts a ``_SEC`` model beside each ``_S`` one, as
USLIB-SEC-PLAN.md did for uslib, UKLIB-SEC-PLAN.md for uklib and JPLIB-SEC-PLAN.md for
jplib, and the metadata keys that describe one are uslib's, with the meanings
``us_registry`` gives them (DELIB-SEC-PLAN.md G5).  ``"twin"`` names the S model an SEC
model is derived from; its presence is what makes an entry SEC (:func:`is_sec`).
``"stage"`` is ``"E"`` while an SEC model runs in force at ``t = 0`` but does not yet
compile, and ``"EC"`` once it does; the name does not change with it.  ``"param"`` names the
``Projection`` parameter: ``"point_id"``, the default, or ``"idx"``, the position of a model
point in the ``Data`` vectors, which a compiled model takes as ``basiclife/BasicTerm_SC``
does.  ``"closing_pols_if"`` marks a model whose ``pols_if`` is a closing count, as
``SPIA_US_SEC``'s and ``PA_UK_SEC``'s are, not the count that weights row ``t``; delib's one
is ``Sofort_DE_SEC``.  At stage ``"EC"``, ``"reporting"`` names the model's label accessors,
the S cells that return a model point's text, which no other cell calls and which stay
Python when the model compiles; ``"reporting_columns"`` says what a label returns where that
is not its point's column of the label's own name; ``"python_calls"`` maps a ``Projection``
cell to the Python builtins its formula may still call, or to a module's functions by their
dotted names, such as ``"math.exp"``; and ``"engine"`` names S's cells kept for a reader and
for the twin identity that no compiled cell calls.  Read them through :func:`meta`, which
hands out a copy.

**Why :func:`point_keys` exists.**  An ``idx``-parameterized ``Projection`` is indexed by
position, not by table label.  The tables number their points from 1, so a test that indexes
such a model by label is off by one -- ``Projection[1]`` is the second point, and the first
is never projected -- and then fails at the last label, which lies past the end of every
vector, far from the line that caused it.  So no test indexes an SEC model's ``Projection``
by hand: :func:`point_keys` gives the keys in table order, for whichever parameter the model
takes, and :func:`projection` turns a key into its ItemSpace.

**Why this is not in `conftest.py`.**  Five libraries now ship in-library suites, and
``conftest.py`` is a name pytest fixes.  Collecting them in one run puts several files
called ``conftest`` on ``sys.path``, one wins ``sys.modules``, and every ``from conftest
import LIB`` in *any* of the suites silently resolves to another library — a green run
against the wrong models, or the ``FileNotFoundError`` that revealed it in frlib.  The
registry therefore lives under a library-unique module name and ``conftest.py`` re-exports
it for its fixtures.

**Why the short names are what they are.**  Everywhere else in this library the German
name leads, because it is what the product is called.  A model name cannot follow: it is a
Python identifier and the name of a directory on disk, and *fondsgebundene
Rentenversicherung* has no spelling that survives that.  Where the German market itself
uses a short form the model takes it — ``KLV``, ``RLV``, ``BU`` — and where it does not,
the name is a short descriptor.  The pairing to the German product is written down in the
library index rather than inferred.

Four of them are worth naming explicitly.  ``RV_DE_S`` is the *klassische aufgeschobene
private Rentenversicherung*, the deferred annuity written on the general account with a
guaranteed *Rentenfaktor*; it is not the payout contract, which is ``Sofort_DE_S``.
``Index_DE_S`` is the *indexgebundene Rentenversicherung* — the German "Indexpolice", whose
capital sits in the *Sicherungsvermögen* and whose upside is an annual index participation
bought out of the *Überschuss* — and not a unit-linked contract, which is ``FRV_DE_S``.
``Basis_DE_S`` is the *Basisrente* of Schicht 1 (Rürup), whose defining facts are what it
may **not** do: no surrender, no capital option, no assignment.  And ``Riester_DE_S`` is
the Schicht 2 contract, whose defining facts are a state *Zulage* that is a cash flow and a
statutory 100 % *Beitragsgarantie* that is a constraint on the projection rather than a
parameter of it.
"""
import operator
import pathlib

LIB = pathlib.Path(__file__).resolve().parents[1]

ANNUAL = {"grid": "annual", "age_basis": "ALB", "discounted": False}
MONTHLY = {"grid": "monthly", "age_basis": "ALB", "discounted": False}

# ``ANNUAL`` has no members below, and that is **not** the same as saying the library has no
# use for it.  The metadata is a statement about a model rather than about the library: a
# model added or converted to an annual step registers ``ANNUAL`` here, and
# ``test_the_name_carries_the_right_grid_suffix`` then requires its name to end ``_A``.  The
# row and the name move together, which is the point of asserting the suffix from the
# metadata rather than from the folder.
#
# The row is checked against the **frame** as well as against the name.  A suffix is
# spelling, and six of these models spent a while carrying ``_S`` in the registry while
# still stepping a year at a time; ``test_a_monthly_registry_entry_means_a_monthly_frame``
# reads the grid off the attained age instead, which steps once every twelve periods on a
# monthly frame and every period on an annual one.  Mis-registering a model is therefore a
# failure rather than a rename.

# name -> (path relative to the library root, metadata)
#
# The name is <short name>_<country>_<grid>: the short form the German market itself uses
# where there is one — KLV, RLV, BU — and a short descriptor where there is not, then DE,
# then _A for an annual step or _S for a monthly one.  The grid letters follow lifelib,
# where annuallife/TradLife_A is the annual-step model and basiclife/BasicTerm_S and
# savings/CashValue_SE are the monthly ones.
#
# This pairing is not derivable from the folder slug — "fondsgebundene_rentenversicherung"
# spelled out is unusable in a model name — so it lives here, and
# test_model_conventions_de.py asserts that the name, the folder and the model's own _name
# all agree.
#
# An SEC model takes its twin's name with "EC" after the grid letter, and lives in its
# twin's product directory (DELIB-SEC-PLAN.md G1): E for running in force at t = 0, as
# basiclife/BasicTerm_SE does, C for compiling, as basiclife/BasicTerm_SC does.  The name is
# the family's from the model's first commit, at stage "E" as at "EC", so it never moves
# when the stage does.  Its entry is the twin's metadata plus the SEC keys:
#
#     "RLV_DE_SEC": ("products/risikolebensversicherung/RLV_DE_SEC",
#                    MONTHLY | {"twin": "RLV_DE_S", "stage": "E"}),
#
# with "param": "idx" and the "reporting" label accessors added at stage "EC", and there
# "reporting_columns" where a label returns another column, "python_calls" where a cell
# keeps a Python builtin or a module's function and "engine" where it keeps S's cells a
# compiled cell does not call.  Each is entered directly after its twin, with its
# INPUT_FILES set below.
MODELS = {
    # Kapitalbildende Lebensversicherung und private Rentenversicherung (Schicht 3)
    "KLV_DE_S": ("products/kapitallebensversicherung/KLV_DE_S", MONTHLY),
    "KLV_DE_SEC": ("products/kapitallebensversicherung/KLV_DE_SEC", MONTHLY | {
        "twin": "KLV_DE_S", "stage": "EC", "param": "idx",
        "reporting": ("policy_id", "sex", "smoker", "prem_freq", "unterjaehrig_form",
                      "cost_id", "surplus_use", "scenario_id")}),
    "RV_DE_S": ("products/klassische_rentenversicherung/RV_DE_S", MONTHLY),
    "RV_DE_SEC": ("products/klassische_rentenversicherung/RV_DE_SEC", MONTHLY | {
        "twin": "RV_DE_S", "stage": "EC", "param": "idx", "reporting": ()}),
    "FRV_DE_S": ("products/fondsgebundene_rentenversicherung/FRV_DE_S", MONTHLY),
    "FRV_DE_SEC": ("products/fondsgebundene_rentenversicherung/FRV_DE_SEC", MONTHLY | {
        "twin": "FRV_DE_S", "stage": "EC", "param": "idx",
        "reporting": ("policy_id", "sex", "prem_form", "db_form", "charge_id",
                      "scenario_id", "rentenfaktor_id")}),
    "Index_DE_S": ("products/indexpolice/Index_DE_S", MONTHLY),
    "Index_DE_SEC": ("products/indexpolice/Index_DE_SEC", MONTHLY | {
        "twin": "Index_DE_S", "stage": "EC", "param": "idx",
        "reporting": ("policy_id", "sex", "prem_form", "prem_freq", "payoff_form",
                      "index_id", "elect_id", "ann_option")}),
    # Geförderte Altersvorsorge (Schicht 1 und Schicht 2)
    "Basis_DE_S": ("products/basisrente/Basis_DE_S", MONTHLY),
    "Basis_DE_SEC": ("products/basisrente/Basis_DE_SEC", MONTHLY | {
        "twin": "Basis_DE_S", "stage": "EC", "param": "idx", "reporting": ()}),
    "Riester_DE_S": ("products/riester_rente/Riester_DE_S", MONTHLY),
    "Riester_DE_SEC": ("products/riester_rente/Riester_DE_SEC", MONTHLY | {
        "twin": "Riester_DE_S", "stage": "EC", "param": "idx",
        "reporting": ("policy_id", "sex", "contrib_form", "income_id", "zulage_id",
                      "prem_freq", "scenario_id")}),
    # Rentenbezug
    "Sofort_DE_S": ("products/sofortrente/Sofort_DE_S", MONTHLY),
    # closing_pols_if: its pols_if, like S's, counts the contracts on which a payment
    # obligation remains, which falls as the lives die, where the count that weights a row,
    # pols_if_at(t, BEF_DECR), is never decremented.
    "Sofort_DE_SEC": ("products/sofortrente/Sofort_DE_SEC", MONTHLY | {
        "twin": "Sofort_DE_S", "stage": "EC", "param": "idx", "closing_pols_if": True,
        "reporting": ("policy_id", "sex", "refund_form", "payment_timing", "surplus_form"),
        "reporting_columns": {"sex": {1: "sex", 2: "surv_sex"}}}),
    # Biometrie
    "RLV_DE_S": ("products/risikolebensversicherung/RLV_DE_S", MONTHLY),
    "RLV_DE_SEC": ("products/risikolebensversicherung/RLV_DE_SEC", MONTHLY | {
        "twin": "RLV_DE_S", "stage": "EC", "param": "idx",
        "reporting": ("policy_id", "sex", "smoker", "premium_form", "prem_freq",
                      "benefit_schedule_id", "nvg_schedule_id", "surplus_form", "smoker2",
                      "mort_table_id")}),
    "BU_DE_S": ("products/berufsunfaehigkeit/BU_DE_S", MONTHLY),
    "BU_DE_SEC": ("products/berufsunfaehigkeit/BU_DE_SEC", MONTHLY | {
        "twin": "BU_DE_S", "stage": "EC", "param": "idx",
        "reporting": ("sex", "berufsgruppe", "premium_form", "prem_mode")}),
    "Pflege_DE_S": ("products/pflegerentenversicherung/Pflege_DE_S", MONTHLY),
    "Pflege_DE_SEC": ("products/pflegerentenversicherung/Pflege_DE_SEC", MONTHLY | {
        "twin": "Pflege_DE_S", "stage": "EC", "param": "idx",
        "reporting": ("policy_id", "sex", "staffel_id", "prem_mode"),
        # A force of transition is the logarithm of a rate, and a month's probabilities the
        # exponential of a sum of forces, in the ledger and in the tariff alike.
        "python_calls": {
            "mort_force": ("math.log",), "inc_force": ("math.log",),
            "det_force": ("math.log",), "rec_force": ("math.log",),
            "tar_mort_force": ("math.log",), "tar_inc_force": ("math.log",),
            "tar_mort_force_care": ("math.log",), "tar_det_force": ("math.log",),
            "tar_rec_force": ("math.log",),
            "mort_rate_care": ("math.exp",), "rec_rate_at_age": ("math.exp",),
            "p_act_stay": ("math.exp",), "p_pg_stay": ("math.exp",),
            "tar_p_act_stay": ("math.exp",), "tar_p_pg_stay": ("math.exp",),
            "tar_mort_rate_care": ("math.exp", "math.log")}}),
}


# name -> the exact set of input files a full sweep of the shipped model point table reads.
#
# ``test_model_conventions_de.py`` asserts this set, not merely that whatever was read was
# read once.  Counting only the files that happen to be read makes the check self-
# fulfilling: a file that stops being read drops out of the counter, and the read-once
# assertion then passes over less coverage rather than failing.  Registering the set is
# what turns "each file is read once per model" into a statement about *which* files.
#
# This table is generated from a real sweep rather than transcribed by hand — see
# ``tools/`` in the repository root — but it is committed, because a generated-at-run-time
# expectation would assert nothing at all.
INPUT_FILES = {
    "BU_DE_S": {
        "claim_duration_table.csv", "freq_loading_table.csv", "inception_table.csv",
        "lapse_table.csv", "model_point_table.csv", "mortality_table.csv",
        "occupation_table.csv"},
    "BU_DE_SEC": {
        "claim_duration_table.csv", "freq_loading_table.csv", "inception_table.csv",
        "inforce_claims_sec.csv", "inforce_runoff_sec.csv", "lapse_table.csv",
        "model_point_table_sec.csv", "mortality_table.csv", "occupation_table.csv"},
    "Basis_DE_S": {
        "behaviour_table.csv", "charge_table.csv", "model_point_table.csv",
        "mort_table.csv", "option_table.csv", "rentenfaktor_table.csv",
        "surplus_table.csv"},
    "Basis_DE_SEC": {
        "behaviour_table.csv", "charge_table.csv", "model_point_table_sec.csv",
        "mort_table.csv", "option_table.csv", "rentenfaktor_table.csv",
        "surplus_table.csv"},
    "FRV_DE_S": {
        "charge_table.csv", "fund_scenario_table.csv", "lapse_table.csv",
        "model_point_table.csv", "mort_table.csv"},
    "FRV_DE_SEC": {
        "charge_table.csv", "fund_scenario_table.csv", "lapse_table.csv",
        "model_point_table_sec.csv", "mort_table.csv"},
    "Index_DE_S": {
        "election_table.csv", "freq_load_table.csv", "index_param_table.csv",
        "index_return_table.csv", "lapse_table.csv", "model_point_table.csv",
        "mort_table.csv", "surplus_rate_table.csv"},
    "Index_DE_SEC": {
        "election_table.csv", "freq_load_table.csv", "index_param_table.csv",
        "index_return_table.csv", "lapse_table.csv", "model_point_table_sec.csv",
        "mort_table.csv", "surplus_rate_table.csv"},
    "KLV_DE_S": {
        "cost_table.csv", "deckrv_table.csv", "freq_loading_table.csv",
        "lapse_table.csv", "model_point_table.csv", "mort_table.csv",
        "surplus_rate_table.csv"},
    "KLV_DE_SEC": {
        "cost_table.csv", "deckrv_table.csv", "freq_loading_table.csv",
        "lapse_table.csv", "model_point_table_sec.csv", "mort_table.csv",
        "surplus_rate_table.csv"},
    "Pflege_DE_S": {
        "basis_table.csv", "benefit_scale_table.csv", "care_table.csv",
        "expense_table.csv", "incidence_table.csv", "lapse_table.csv",
        "model_point_table.csv", "mort_table.csv", "surrender_table.csv"},
    "Pflege_DE_SEC": {
        "basis_table.csv", "benefit_scale_table.csv", "care_table.csv",
        "expense_table.csv", "incidence_table.csv", "inforce_karenz_sec.csv",
        "lapse_table.csv", "model_point_table_sec.csv", "mort_table.csv",
        "surrender_table.csv"},
    "RLV_DE_S": {
        "benefit_schedule.csv", "freq_loading_table.csv", "lapse_table.csv",
        "model_point_table.csv", "mort_table.csv", "nvg_schedule.csv"},
    "RLV_DE_SEC": {
        "benefit_schedule.csv", "freq_loading_table.csv", "lapse_table.csv",
        "model_point_table_sec.csv", "mort_table.csv", "nvg_schedule.csv"},
    "RV_DE_S": {
        "charge_table.csv", "decl_rate_table.csv", "freq_load_table.csv",
        "lapse_table.csv", "model_point_table.csv", "mort_table.csv", "param_table.csv",
        "rentenfaktor_table.csv"},
    "RV_DE_SEC": {
        "charge_table.csv", "decl_rate_table.csv", "freq_load_table.csv",
        "lapse_table.csv", "model_point_table_sec.csv", "mort_table.csv",
        "param_table.csv", "rentenfaktor_table.csv"},
    "Riester_DE_S": {
        "annuity_mort_table.csv", "freq_loading.csv", "income_schedule.csv",
        "lapse_table.csv", "model_point_table.csv", "mort_table_accum.csv",
        "surplus_scenario.csv", "zulage_schedule.csv"},
    "Riester_DE_SEC": {
        "annuity_mort_table.csv", "freq_loading.csv", "income_schedule.csv",
        "lapse_table.csv", "model_point_table_sec.csv", "mort_table_accum.csv",
        "surplus_scenario.csv", "zulage_schedule.csv"},
    "Sofort_DE_S": {
        "hoechstrechnungszins_table.csv", "improvement_table.csv",
        "model_point_table.csv", "mort_table.csv", "surplus_scale_table.csv"},
    "Sofort_DE_SEC": {
        "hoechstrechnungszins_table.csv", "improvement_table.csv",
        "model_point_table_sec.csv", "mort_table.csv", "surplus_scale_table.csv"},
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
