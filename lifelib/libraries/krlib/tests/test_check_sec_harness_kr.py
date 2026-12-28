"""Tests of ``tools/check_sec_harness.py``, which holds krlib's SEC harness to uslib's.

``kr_sec_support.py`` is uslib's ``sec_support.py`` under krlib's own name, and the check
is what keeps the copy a copy (KRLIB-SEC-PLAN.md KR3, after JPLIB-SEC-PLAN.md J3,
UKLIB-SEC-PLAN.md U3 and K10): it compares the two files statement by statement outside
their product specs, krlib's three spellings read as uslib's, and holds each file's product
specs, which it does not compare, to what they may hold.  A check that passed everything
would leave every suite green on drifted copies, so each kind of finding is shown here on
small synthetic files written to ``tmp_path``, shaped as the real ones are, shared code
around a block of product specs.  These are jplib's tests of the check,
``test_check_sec_harness_jp.py``, which are uklib's with jplib's spellings, with krlib's
spellings where jplib's has its own:

* the pair as written agrees, and a change to code in either copy fails, as does a
  function that only one copy holds;
* a file whose markers are missing, doubled or out of order is refused, exit 2;
* prose is each library's own: a changed docstring, a constant's documentation or a
  comment passes, and so does a uslib spelling in krlib's prose, and a change to the code
  of one copy's product specs;
* uslib's spellings in krlib's code fail, outside the product specs and inside them;
* each rule of the product specs, in either file: a statement there that is not a
  definition, an assignment to plain names or an assignment's documentation fails, with
  its line; so does a name bound there, by any means, that either file binds outside
  them, and a ``global`` declaration there of such a name; and what the rules allow
  passes, a comprehension's loop variable and a function's local among it, which bind no
  name of the module;
* ``DIVERGENCES``: an entry whose name no longer differs fails, and so does one with no
  reason, and one with its reason is reported as allowed.

And what the copies beside uklib's add, jplib's the third and krlib's the fourth, which
uklib's tests, holding one copy, could not show:

* a copy is known by its file's name, ``kr_sec_support.py`` krlib's, and a name that gives
  no library is refused, exit 2, the refusal naming the three that do;
* the copy the check holds as krlib's is this library's own ``kr_sec_support.py``, read
  with krlib's three spellings;
* uklib's spellings and jplib's in krlib's code fail too, outside the product specs and
  inside them, since a product spec of one library is written from another's; and so do
  krlib's in jplib's code and in uklib's, which krlib's entry in the tool's copies alone
  makes foreign there;
* with no argument, each copy is compared and reported on its own, so that a finding in
  one, or a copy refused, hides nothing found in another, and a copy missing where the
  check looks for it is refused, the others compared all the same;
* a divergence may name the copies it holds for, ``{name: {library: reason}}``, and reaches
  no other, and one that names no library, or a library no copy is, is a finding;
* a name of krlib's is held in both spellings, as written and read as uslib's.

The no-argument runs read synthetic files too: the tool's ``USLIB`` and ``COPIES`` are
pointed at ``tmp_path`` under ``monkeypatch``, a synthetic copy of uklib's and of jplib's
beside krlib's.  Per ``CLAUDE.md`` no test here reads another library's file, so unlike
uklib's tests none runs the check on the repository's harnesses: that is CI's ``test``
job's step, which ``test_compiled_conventions_kr.py`` holds to the workflow.  What a test
here can hold of the repository is krlib's own part of it: the path and the spellings the
tool gives krlib's copy.  The tool is the source repository's, outside the library, so it
is loaded by its path, under a module name of its own, and every test skips, with the
reason, where it is absent, as from a ``lifelib.create()`` copy.
"""
import ast
import importlib.util

import pytest

from kr_registry import LIB

TOOL = LIB.parents[2] / "tools" / "check_sec_harness.py"

BEGIN = "# >>> product specs: this library's own.\n"
END = "# <<< product specs\n"

# The synthetic harness in uslib's spelling: shared code, the product specs, and shared
# code again, each kind of statement the check compares among it.
TOP = '''\
"""The synthetic harness: the module's docstring, which is prose."""
import re

from us_registry import MODELS, model_path

TWIN_EXEMPT_DEFAULT = frozenset({"model_point"})
"""The cells T1 leaves out: a constant's documentation, which is prose."""


def twin_mismatches(s_proj, sec_proj, limit=20):
    """T1's comparison: a function's docstring, which is prose."""
    # A comment, which is prose.
    return [s_proj, sec_proj, limit, MODELS]


class SecSpec:
    """A product's spec."""
    twin: str = ""
    """The S model: an attribute's documentation, which is prose."""


'''

US_SPECS = BEGIN + '''
def _wl_state(row):
    """WholeLife's opening state."""
    return row["av_pp"]


SEC_SPECS = {"WholeLife_US_SEC": SecSpec()}
"""uslib's specs."""

''' + END

KR_SPECS = BEGIN + '''
def _term_state(row):
    """Term's opening state."""
    return row["sum_assured"]


SEC_SPECS: dict = {"Term_KR_SEC": SecSpec()}

''' + END

BOTTOM = '''

CYTHON_SHARD = "USLIB_CYTHON_SHARD"


def cython_shard(name):
    """The shard of a test module."""
    found = re.fullmatch(r"test_(\\w+)_us_sec\\.py", name)
    return found and found.group(1)
'''


# The spellings KR3 substituted in krlib's copy, J3 in jplib's and U3 in uklib's, (uslib's,
# the copy's).
KR_SPELLINGS = (("us_registry", "kr_registry"), ("USLIB_", "KRLIB_"),
                ("_us_sec", "_kr_sec"))
JP_SPELLINGS = (("us_registry", "jp_registry"), ("USLIB_", "JPLIB_"),
                ("_us_sec", "_jp_sec"))
UK_SPELLINGS = (("us_registry", "uk_registry"), ("USLIB_", "UKLIB_"),
                ("_us_sec", "_uk_sec"))


def _spelt(text, spellings):
    """uslib's ``text`` with a copy's three spellings."""
    for us, own in spellings:
        text = text.replace(us, own)
    return text


def as_krlib(text):
    """uslib's ``text`` with krlib's three spellings, as KR3 substituted them."""
    return _spelt(text, KR_SPELLINGS)


FILES = {"uslib": TOP + US_SPECS + BOTTOM,
         "krlib": as_krlib(TOP) + KR_SPECS + as_krlib(BOTTOM)}


@pytest.fixture(scope="module")
def check():
    """The tool as a module, loaded by its path under a name of its own."""
    if not TOOL.is_file():
        pytest.skip("tools/check_sec_harness.py is the source repository's, and it is "
                    "absent, as from a lifelib.create() copy")
    spec = importlib.util.spec_from_file_location("check_sec_harness_kr", TOOL)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    # The repository's deliberate divergences name what the repository's harnesses hold,
    # krlib's FINGERPRINT_RTOL among them, which no synthetic file holds: each would read
    # as stale, or as naming no copy, in every synthetic comparison.  So the tests run on
    # none, each that needs one setting its own, and the repository's are kept for a test
    # that reads the repository's files.
    module.REPOSITORY_DIVERGENCES = module.DIVERGENCES
    module.DIVERGENCES = {}
    return module


def _pair(tmp_path, lib=None, old=None, new=None):
    """The synthetic pair written to ``tmp_path``, ``(uslib's, krlib's)``, with ``old``
    replaced by ``new`` in ``lib``'s file where one is given."""
    texts = dict(FILES)
    if lib is not None:
        assert texts[lib].count(old) == 1, old
        texts[lib] = texts[lib].replace(old, new)
    paths = tmp_path / "sec_support.py", tmp_path / "kr_sec_support.py"
    for path, lib in zip(paths, ("uslib", "krlib")):
        path.write_text(texts[lib], encoding="utf-8")
    return paths


def _run(check, capsys, paths):
    """The check's command line on ``paths``: ``(exit code, its report)``."""
    code = check.main([str(path) for path in paths])
    return code, capsys.readouterr().out


def _line(text, start, after=None):
    """The number of the line of ``text`` that is ``start``, the first after the line
    ``after`` where one is given."""
    lines = text.splitlines()
    return lines.index(start, 0 if after is None else lines.index(after)) + 1


def test_the_synthetic_pair_agrees(check, capsys, tmp_path):
    """The pair every test below edits passes as written: seven statements compared, and
    set aside as product specs three of uslib's, a documentation string among them, and
    two of krlib's."""
    code, out = _run(check, capsys, _pair(tmp_path))
    assert code == 0, out
    assert "agree outside their product specs: 7 statements compared, and 3 and 2 set " \
           "aside" in out, out


@pytest.mark.parametrize("lib", ["uslib", "krlib"])
def test_a_changed_code_line_in_either_copy_fails(check, capsys, tmp_path, lib):
    """The finding names the function and shows the line, from uslib's side of the diff
    to krlib's: removed where krlib's copy changed it, added where uslib's did."""
    code, out = _run(check, capsys, _pair(
        tmp_path, lib, "return [s_proj, sec_proj, limit, MODELS]",
        "return [s_proj, sec_proj, MODELS]"))
    assert code == 1, out
    assert "differs: function twin_mismatches" in out, out
    side = "-" if lib == "krlib" else "+"
    assert f"{side}    return [s_proj, sec_proj, limit, MODELS]" in out, out


@pytest.mark.parametrize("lib", ["uslib", "krlib"])
def test_a_function_in_one_copy_alone_fails(check, capsys, tmp_path, lib):
    code, out = _run(check, capsys, _pair(
        tmp_path, lib, "    return found and found.group(1)\n",
        "    return found and found.group(1)\n\n\ndef helper():\n    return 1\n"))
    assert code == 1, out
    assert f"only in {lib}: function helper" in out, out


# Each marker fault: what replaces what, and what the refusal says.
MARKER_FAULTS = {
    "begin missing": (BEGIN, "", "no line begins '# >>> product specs'"),
    "end missing": (END, "", "no line begins '# <<< product specs'"),
    "begin doubled": (BEGIN, BEGIN + "\n" + BEGIN, "2 lines begin '# >>> product specs'"),
    "end doubled": (END, END + "\n" + END, "2 lines begin '# <<< product specs'"),
    "out of order": (BEGIN, END, None),
}


@pytest.mark.parametrize("lib", ["uslib", "krlib"])
@pytest.mark.parametrize("fault", sorted(MARKER_FAULTS))
def test_a_missing_doubled_or_misordered_marker_is_refused(check, capsys, tmp_path, lib,
                                                           fault):
    """A file without each marker once, in order, is not compared: exit 2.  Out of
    order is the end marker before the begin marker, the begin moved past the end."""
    old, new, said = MARKER_FAULTS[fault]
    if fault == "out of order":
        text = FILES[lib].replace(BEGIN, "").replace(END, END + "\n" + BEGIN)
        old, new = FILES[lib], text
        said = "'# <<< product specs' at line"
    code, out = _run(check, capsys, _pair(tmp_path, lib, old, new))
    assert code == 2, out
    assert out.startswith("check_sec_harness: refused: ") and said in out, out


# Prose, and the product specs' code, are each library's own: an edit to krlib's copy, as
# (what, its replacement).
OWN = {
    "module docstring": (
        '"""The synthetic harness: the module\'s docstring, which is prose."""',
        '"""krlib\'s own words for it, which name us_registry and USLIB_ freely."""'),
    "function docstring": (
        '"""T1\'s comparison: a function\'s docstring, which is prose."""',
        '"""Said otherwise, as us_registry says it."""'),
    "constant documentation": (
        '"""The cells T1 leaves out: a constant\'s documentation, which is prose."""',
        '"""Said otherwise."""'),
    "attribute documentation": (
        '"""The S model: an attribute\'s documentation, which is prose."""',
        '"""Said otherwise."""'),
    "comment": ("# A comment, which is prose.", "# Another, naming test_x_us_sec.py."),
    "product specs' docstring": ('"""Term\'s opening state."""',
                                 '"""As uslib\'s USLIB_ extractors have it."""'),
    "product specs' comment": (END, "# A comment naming us_registry.\n" + END),
    "product specs' code": ('return row["sum_assured"]', 'return row["sum_assured_init"]'),
}


@pytest.mark.parametrize("edit", sorted(OWN))
def test_a_changed_docstring_comment_or_product_spec_passes(check, capsys, tmp_path,
                                                             edit):
    """Prose is not compared, and holds uslib's spellings freely; a product spec's code is
    the library's own."""
    code, out = _run(check, capsys, _pair(tmp_path, "krlib", *OWN[edit]))
    assert code == 0, out


# A uslib spelling in krlib's code: what replaces what, and the statement the finding
# names, by its first line and how the report gives it, ``{line}`` its number.
SPELLINGS = {
    "import outside": ("from kr_registry import MODELS, model_path",
                       "from us_registry import MODELS, model_path",
                       "from us_registry import MODELS, model_path",
                       "from us_registry import (line {line})"),
    "constant outside": ('CYTHON_SHARD = "KRLIB_CYTHON_SHARD"',
                         'CYTHON_SHARD = "USLIB_CYTHON_SHARD"',
                         'CYTHON_SHARD = "USLIB_CYTHON_SHARD"',
                         "assignment CYTHON_SHARD (line {line})"),
    "regex outside": ('"test_(\\w+)_kr_sec\\.py"', '"test_(\\w+)_us_sec\\.py"',
                      "def cython_shard(name):", "function cython_shard (line {line})"),
    "function in the specs": ('return row["sum_assured"]',
                              'return row["sum_assured"] or "test_term_us_sec.py"',
                              "def _term_state(row):",
                              "krlib's product specs, line {line}:"),
    "assignment in the specs": ('{"Term_KR_SEC": SecSpec()}',
                                '{"Term_KR_SEC": SecSpec(), "USLIB_SHARD": None}',
                                'SEC_SPECS: dict = {"Term_KR_SEC": SecSpec(), '
                                '"USLIB_SHARD": None}',
                                "krlib's product specs, line {line}:"),
}


@pytest.mark.parametrize("case", sorted(SPELLINGS))
def test_a_uslib_spelling_in_krlib_s_code_fails(check, capsys, tmp_path, case):
    """Read as uslib's, krlib's ``from us_registry import`` compares equal to uslib's own
    import, so the check refuses a uslib spelling in krlib's code by itself: outside the
    product specs, and inside them, which are not compared at all."""
    old, new, start, where = SPELLINGS[case]
    paths = _pair(tmp_path, "krlib", old, new)
    where = where.format(line=_line(paths[1].read_text(encoding="utf-8"), start))
    code, out = _run(check, capsys, paths)
    assert code == 1, out
    found = [line for line in out.splitlines() if "krlib spells uslib's" in line]
    assert len(found) == 1 and where in found[0], out


# Statements the product specs may not hold, each added at their end: the statement, the
# text of the line the finding names, and what the finding says.
REFUSED = {
    "import": ("import json", "import json", "an import"),
    "import from": ("from os import path", "from os import path", "an import"),
    "expression": ('print("specs")', 'print("specs")', "an expression statement"),
    "stray string": ('def _f():\n    return 0\n\n\n"""Documents no assignment."""',
                     '"""Documents no assignment."""',
                     "a string documenting no assignment"),
    "if": ("if SEC_SPECS:\n    _X = 1", "if SEC_SPECS:", "a control-flow statement"),
    "for": ("for _key in SEC_SPECS:\n    pass", "for _key in SEC_SPECS:",
            "a control-flow statement"),
    "try": ("try:\n    _X = 1\nexcept ImportError:\n    _X = 0", "try:",
            "a control-flow statement"),
    "with": ("with open(__file__) as _handle:\n    pass", "with open(__file__) as _handle:",
             "a control-flow statement"),
    "augmented": ("_COUNT = 0\n_COUNT += 1", "_COUNT += 1", "an augmented assignment"),
    "attribute": ('SecSpec.twin = "x"', 'SecSpec.twin = "x"',
                  "an assignment to an attribute"),
    "subscript": ('MODELS["Toy"] = ("toy", {})', 'MODELS["Toy"] = ("toy", {})',
                  "an assignment to a subscript"),
    "tuple": ("_A, _B = 1, 2", "_A, _B = 1, 2", "an assignment to a tuple"),
    "del": ("del SEC_SPECS", "del SEC_SPECS", "a statement of kind Delete"),
    "rebinds by assignment": (
        'TWIN_EXEMPT_DEFAULT = TWIN_EXEMPT_DEFAULT | {"result_cf"}',
        'TWIN_EXEMPT_DEFAULT = TWIN_EXEMPT_DEFAULT | {"result_cf"}',
        "'TWIN_EXEMPT_DEFAULT' is bound here, and bound outside the product specs"),
    "rebinds by definition": (
        "def twin_mismatches(s_proj, sec_proj, **kw):\n    return []",
        "def twin_mismatches(s_proj, sec_proj, **kw):",
        "'twin_mismatches' is bound here, and bound outside the product specs"),
    "rebinds by a decorated definition": (
        "@staticmethod\ndef twin_mismatches(s_proj, sec_proj):\n    return []",
        "@staticmethod", "'twin_mismatches' is bound here"),
    "rebinds by class": ("class SecSpec:\n    pass", "class SecSpec:",
                         "'SecSpec' is bound here"),
    "rebinds by annotation": ("MODELS: dict = {}", "MODELS: dict = {}",
                              "'MODELS' is bound here"),
    "rebinds by chained assignment": ("_X = model_path = None", "_X = model_path = None",
                                      "'model_path' is bound here"),
    "rebinds an import": ("from os import path as model_path",
                          "from os import path as model_path",
                          "'model_path' is bound here"),
    "rebinds by walrus": ("_X = (twin_mismatches := None)",
                          "_X = (twin_mismatches := None)",
                          "'twin_mismatches' is bound here"),
    "rebinds by walrus in a default": ("def _f(x=(MODELS := {})):\n    return x",
                                       "def _f(x=(MODELS := {})):",
                                       "'MODELS' is bound here"),
    "rebinds by walrus in a comprehension": (
        '_KEYS = [(model_path := key) for key in "ab"]',
        '_KEYS = [(model_path := key) for key in "ab"]', "'model_path' is bound here"),
    "declares global in a function": (
        "def _hook():\n    global TWIN_EXEMPT_DEFAULT\n"
        "    TWIN_EXEMPT_DEFAULT = frozenset()",
        "def _hook():", "'TWIN_EXEMPT_DEFAULT' is declared global here"),
    "declares global in a method": (
        "class _Cache:\n    def reset(self):\n        global MODELS\n        MODELS = {}",
        "class _Cache:", "'MODELS' is declared global here"),
    "declares global in a nested function": (
        "def _outer():\n    def _inner():\n        global twin_mismatches\n"
        "        twin_mismatches = None\n    return _inner",
        "def _outer():", "'twin_mismatches' is declared global here"),
}


def _with_specs(tmp_path, lib, statement):
    """The pair with ``statement`` added at the end of ``lib``'s product specs."""
    return _pair(tmp_path, lib, "\n" + END, "\n" + statement + "\n\n" + END)


@pytest.mark.parametrize("lib", ["uslib", "krlib"])
@pytest.mark.parametrize("case", sorted(REFUSED))
def test_the_product_specs_hold_no_other_statement_and_no_shared_name(
        check, capsys, tmp_path, lib, case):
    """Each statement the product specs may not hold fails the check, in either file,
    with its line: a statement that is not a definition, an assignment to plain names, or
    the string that documents an assignment; a name the product specs bind, in whatever
    way, that the harness binds outside them; and a ``global`` declaration of one."""
    statement, line, said = REFUSED[case]
    paths = _with_specs(tmp_path, lib, statement)
    number = _line(paths[lib == "krlib"].read_text(encoding="utf-8"), line,
                   after=BEGIN.rstrip("\n"))
    code, out = _run(check, capsys, paths)
    assert code == 1, out
    found = [text for text in out.splitlines()
             if text.startswith(f"{lib}'s product specs, line {number}: ") and said in text]
    assert found, out


@pytest.mark.parametrize("lib, other", [("uslib", "krlib"), ("krlib", "uslib")])
def test_a_name_bound_outside_the_specs_in_the_other_file_alone_is_refused(
        check, capsys, tmp_path, lib, other):
    """The names held are those either file binds outside its product specs: a helper of
    one file's shared code alone, defined among the other's product specs, fails there
    too, besides being only in the one."""
    paths = dict(zip(("uslib", "krlib"), _pair(
        tmp_path, other, "    return found and found.group(1)\n",
        "    return found and found.group(1)\n\n\ndef helper():\n    return 1\n")))
    text = paths[lib].read_text(encoding="utf-8").replace(
        "\n" + END, "\ndef helper():\n    return 2\n\n" + END)
    paths[lib].write_text(text, encoding="utf-8")
    shared = _line(paths[other].read_text(encoding="utf-8"), "def helper():")
    code, out = _run(check, capsys, paths.values())
    assert code == 1, out
    assert (f"{lib}'s product specs, line {_line(text, 'def helper():')}: 'helper' is "
            f"bound here, and bound outside the product specs ({other} line {shared})"
            ) in out, out


# What the product specs may hold: definitions, decorated or not, assignments to plain
# names of their own, chained or annotated, and the string documenting one; a global
# declaration of a name of their own; and names that bind nothing in the module, a
# comprehension's loop variable, a lambda's assignment expression, a function's local,
# named as the harness's names are.
ALLOWED = '''\
def _keep(function):
    return function


@_keep
def _decorated(row):
    """A decorated extractor."""
    return row


class _Extractor:
    """An extractor as a class."""
    column = "sum_assured"
    """Its column."""

    def __call__(self, row):
        return row[self.column]


_A = _B = 1
_C: int = 2
"""Two names, documented."""

_CACHE = {}


def _reset():
    global _CACHE
    _CACHE = {}


_NAMES = [model_path for model_path in ("a", "b")]
_PICK = lambda row: (MODELS := row)                         # noqa: E731


def _local():
    TWIN_EXEMPT_DEFAULT = frozenset()
    return TWIN_EXEMPT_DEFAULT
'''


@pytest.mark.parametrize("lib", ["uslib", "krlib"])
def test_the_product_specs_may_hold_definitions_and_names_of_their_own(
        check, capsys, tmp_path, lib):
    code, out = _run(check, capsys, _with_specs(tmp_path, lib, ALLOWED))
    assert code == 0, out


def test_a_stale_divergence_fails(check, capsys, tmp_path, monkeypatch):
    """An entry for a name that no longer differs is itself a finding, so that
    ``DIVERGENCES`` stays the record of what differs and why."""
    monkeypatch.setattr(check, "DIVERGENCES", {"twin_mismatches": "krlib's T1 needs it"})
    code, out = _run(check, capsys, _pair(tmp_path))
    assert code == 1, out
    assert ("DIVERGENCES['twin_mismatches'] is stale: twin_mismatches no longer differs; "
            "take its entry out") in out, out


def _differing(tmp_path):
    return _pair(tmp_path, "krlib", "return [s_proj, sec_proj, limit, MODELS]",
                 "return [s_proj, sec_proj, MODELS]")


@pytest.mark.parametrize("reason", ["", "   "])
def test_a_divergence_without_a_reason_fails(check, capsys, tmp_path, monkeypatch, reason):
    monkeypatch.setattr(check, "DIVERGENCES", {"twin_mismatches": reason})
    code, out = _run(check, capsys, _differing(tmp_path))
    assert code == 1, out
    assert "DIVERGENCES['twin_mismatches'] gives no reason" in out, out


def test_a_divergence_with_its_reason_is_reported_as_allowed(check, capsys, tmp_path,
                                                             monkeypatch):
    monkeypatch.setattr(check, "DIVERGENCES",
                        {"twin_mismatches": "krlib's T1 drops the limit"})
    code, out = _run(check, capsys, _differing(tmp_path))
    assert code == 0, out
    assert "allowed: twin_mismatches: krlib's T1 drops the limit" in out, out


# ---------------------------------------------------------------------------
# What the copies beside uklib's add: jplib's, the third, and krlib's, the fourth


def test_a_copy_whose_name_gives_no_library_is_refused(check, capsys, tmp_path):
    """Given two paths, the second's library is its file name's, ``kr_sec_support.py``
    krlib's, ``jp_sec_support.py`` jplib's and ``uk_sec_support.py`` uklib's; a copy named
    otherwise gives no library, and is not compared, exit 2, the refusal naming the three
    names that do."""
    us, kr = _pair(tmp_path)
    other = kr.with_name("xx_sec_support.py")
    kr.rename(other)
    code, out = _run(check, capsys, (us, other))
    assert code == 2, out
    assert out.startswith("check_sec_harness: refused: ") and (
        "xx_sec_support.py: its name gives no library; a copy of uslib's harness is named "
        "as its library names it, uk_sec_support.py, uklib's or jp_sec_support.py, "
        "jplib's or kr_sec_support.py, krlib's") in out, out


def test_the_check_holds_krlib_s_own_copy_with_its_spellings(check):
    """The copy the tool compares as krlib's is this library's ``tests/kr_sec_support.py``,
    read with krlib's three spellings, and the file is there.  A path gone wrong in the
    tool, a directory misspelt or the file renamed, would otherwise leave krlib's copy
    uncompared, or compare another file, with every suite green; and a spelling lost
    would read a line of krlib's code as differing from uslib's, or one spelt as uslib's
    as agreeing.  It reads the tool and no file of another library."""
    held = check.COPIES["krlib"]
    own = LIB / "tests" / "kr_sec_support.py"
    assert held.library == "krlib", held
    assert held.path.resolve() == own.resolve(), (
        f"the tool compares {held.path} as krlib's copy, not {own}")
    assert own.is_file(), f"{own} is absent"
    assert tuple(held.substitutions) == KR_SPELLINGS, held.substitutions
    assert check.copy_of(own) == held



def test_krlib_s_one_divergence_is_its_fingerprint_tolerance(check):
    """The repository's divergences reach krlib's copy with one name alone,
    ``FINGERPRINT_RTOL``, entered library by library with krlib's own reason, and krlib's
    copy holds the tolerance the reason gives, 1e-10, where uslib's is 1e-12
    (KRLIB-SEC-PLAN.md §4, *Decided at the first CI run*).  Another library may enter the
    same name with a reason of its own, which its suite holds, as delib's does.  It reads
    the tool and krlib's own harness, parsed, not imported, and no file of another library.
    """
    reaching = {name: entry for name, entry in check.REPOSITORY_DIVERGENCES.items()
                if not isinstance(entry, dict) or "krlib" in entry}
    assert list(reaching) == ["FINGERPRINT_RTOL"], reaching
    entry = reaching["FINGERPRINT_RTOL"]
    assert isinstance(entry, dict), entry
    assert "1e-10" in entry["krlib"] and "macos-latest" in entry["krlib"], entry
    tree = ast.parse((LIB / "tests" / "kr_sec_support.py").read_text(encoding="utf-8"))
    values = [ast.literal_eval(node.value) for node in tree.body
              if isinstance(node, ast.Assign)
              and [getattr(t, "id", None) for t in node.targets] == ["FINGERPRINT_RTOL"]]
    assert values == [1e-10], values

# Each copy's synthetic product specs, which uslib's shared code in its spellings goes
# around.
UK_SPECS = BEGIN + '''
def _ci_state(row):
    """CI's opening state."""
    return row["sum_assured"]


SEC_SPECS: dict = {"Term_UK_SEC": SecSpec()}

''' + END

JP_SPECS = BEGIN + '''
def _term_state(row):
    """Term's opening state."""
    return row["sum_assured"]


SEC_SPECS: dict = {"Term_JP_SEC": SecSpec()}

''' + END

# Each copy's spellings and its synthetic file, by library, krlib's as FILES has it.
COPY_SPELLINGS = {"uklib": UK_SPELLINGS, "jplib": JP_SPELLINGS, "krlib": KR_SPELLINGS}
COPY_FILES = {"uklib": _spelt(TOP, UK_SPELLINGS) + UK_SPECS + _spelt(BOTTOM, UK_SPELLINGS),
              "jplib": _spelt(TOP, JP_SPELLINGS) + JP_SPECS + _spelt(BOTTOM, JP_SPELLINGS),
              "krlib": FILES["krlib"]}

# Each library's file, by the name its library gives it.
FILE_NAMES = {"uslib": "sec_support.py", "uklib": "uk_sec_support.py",
              "jplib": "jp_sec_support.py", "krlib": "kr_sec_support.py"}


def _placements(holder, owner):
    """Where a spelling of ``owner``'s copy may stand in the code of ``holder``'s, as
    :data:`SPELLINGS` has uslib's in krlib's: ``{case: (what, what replaces it, the line
    the finding names, how the report names the statement)}``, ``{line}`` its number.

    Three outside the product specs, an import, a constant and a regex, each of which
    also differs from uslib's statement, and two inside them, a function and an
    assignment, where the finding is all there is."""
    mine, theirs = COPY_SPELLINGS[holder], COPY_SPELLINGS[owner]
    specs = COPY_FILES[holder][COPY_FILES[holder].index(BEGIN):]
    defined = next(line for line in specs.splitlines() if line.startswith("def "))
    assigned = next(line for line in specs.splitlines() if line.startswith("SEC_SPECS"))
    entry = assigned.split(" = ", 1)[1]
    flag = _spelt("USLIB_SHARD", theirs)
    return {
        "import outside": (_spelt("from us_registry import MODELS, model_path", mine),
                           _spelt("from us_registry import MODELS, model_path", theirs),
                           _spelt("from us_registry import MODELS, model_path", theirs),
                           _spelt("from us_registry import", theirs) + " (line {line})"),
        "constant outside": (_spelt('CYTHON_SHARD = "USLIB_CYTHON_SHARD"', mine),
                             _spelt('CYTHON_SHARD = "USLIB_CYTHON_SHARD"', theirs),
                             _spelt('CYTHON_SHARD = "USLIB_CYTHON_SHARD"', theirs),
                             "assignment CYTHON_SHARD (line {line})"),
        "regex outside": (_spelt('"test_(\\w+)_us_sec\\.py"', mine),
                          _spelt('"test_(\\w+)_us_sec\\.py"', theirs),
                          "def cython_shard(name):", "function cython_shard (line {line})"),
        "function in the specs": ('return row["sum_assured"]',
                                  'return row["sum_assured"] or "'
                                  + _spelt("test_term_us_sec.py", theirs) + '"',
                                  defined, f"{holder}'s product specs, line {{line}}:"),
        "assignment in the specs": (entry, entry[:-1] + f', "{flag}": None}}',
                                    assigned[:-len(entry)] + entry[:-1]
                                    + f', "{flag}": None}}',
                                    f"{holder}'s product specs, line {{line}}:"),
    }


def _copy_pair(tmp_path, holder, old, new):
    """uslib's synthetic file and ``holder``'s copy, written to ``tmp_path`` by their own
    names, ``old`` replaced by ``new`` in the copy: ``(uslib's, the copy's)``."""
    text = COPY_FILES[holder]
    assert text.count(old) == 1, old
    paths = tmp_path / FILE_NAMES["uslib"], tmp_path / FILE_NAMES[holder]
    paths[0].write_text(FILES["uslib"], encoding="utf-8")
    paths[1].write_text(text.replace(old, new), encoding="utf-8")
    return paths


# Each copy's spelling another copy's code may not hold: (the copy holding it, the copy the
# spelling is of), krlib's code holding uklib's and jplib's, and theirs holding krlib's.
FOREIGN = [("krlib", "uklib"), ("krlib", "jplib"), ("jplib", "krlib"), ("uklib", "krlib")]


@pytest.mark.parametrize("case", sorted(_placements("krlib", "uklib")))
@pytest.mark.parametrize("holder, owner", FOREIGN)
def test_another_copy_s_spelling_in_a_copy_s_code_fails(check, capsys, tmp_path, holder,
                                                        owner, case):
    """No copy's code may hold another copy's spellings: a product spec of one library is
    written from another's.  krlib's may hold none of uklib's or jplib's, and jplib's and
    uklib's none of krlib's, which only krlib's entry in the tool's ``COPIES`` makes
    foreign to them.  Outside the product specs such a statement also differs from
    uslib's, and inside them, which are not compared, the finding is all there is; either
    way it is one finding of its own, naming the other copy's spelling and the holder's,
    and no uslib spelling is reported."""
    old, new, start, where = _placements(holder, owner)[case]
    paths = _copy_pair(tmp_path, holder, old, new)
    where = where.format(line=_line(paths[1].read_text(encoding="utf-8"), start))
    code, out = _run(check, capsys, paths)
    assert code == 1, out
    found = [line for line in out.splitlines() if f"{holder} spells {owner}'s" in line]
    assert len(found) == 1 and where in found[0], out
    assert f"{holder} spells uslib's" not in out, out


# A name spelt for its library, bound by one file outside its product specs, by its
# library's name.
SPELT_NAMES = {"uslib": "USLIB_ONLY", "krlib": "KRLIB_ONLY"}


@pytest.mark.parametrize("lib, other", [("krlib", "uslib"), ("uslib", "krlib")])
def test_a_name_is_held_as_written_and_as_uslib_spells_it(check, capsys, tmp_path, lib,
                                                          other):
    """A name of krlib's is held in both spellings, as written and read as uslib's: a name
    one file's product specs bind, which the other file binds outside them in its own
    library's spelling, is bound outside them all the same, as a shared statement moved
    into the product specs and spelt for its library would be.  So krlib's ``KRLIB_ONLY``
    there is refused where uslib's file binds ``USLIB_ONLY`` outside, and uslib's
    ``USLIB_ONLY`` there where krlib's binds ``KRLIB_ONLY``."""
    paths = dict(zip(("uslib", "krlib"), _pair(
        tmp_path, other, "\n\nCYTHON_SHARD =",
        f"\n\n{SPELT_NAMES[other]} = 1\n\nCYTHON_SHARD =")))
    text = paths[lib].read_text(encoding="utf-8").replace(
        "\n" + END, f"\n{SPELT_NAMES[lib]} = 2\n\n" + END)
    paths[lib].write_text(text, encoding="utf-8")
    bound = _line(paths[other].read_text(encoding="utf-8"), f"{SPELT_NAMES[other]} = 1")
    code, out = _run(check, capsys, paths.values())
    assert code == 1, out
    assert (f"{lib}'s product specs, line {_line(text, f'{SPELT_NAMES[lib]} = 2')}: "
            f"{SPELT_NAMES[lib]!r} is bound here, and bound outside the product specs "
            f"({other} line {bound})") in out, out


# The copies, in the order the tool's COPIES gives them, which is the order reported.
LIBS = ("uklib", "jplib", "krlib")


def _tree(check, monkeypatch, tmp_path, edits=(), absent=()):
    """The four synthetic files written to ``tmp_path`` as the tool's ``USLIB`` and
    ``COPIES``, under ``monkeypatch``: each ``(lib, old, new)`` of ``edits`` replaces
    ``old`` by ``new`` in ``lib``'s file, and a library of ``absent`` has no file."""
    texts = {"uslib": FILES["uslib"], **COPY_FILES}
    for lib, old, new in edits:
        assert texts[lib].count(old) == 1, old
        texts[lib] = texts[lib].replace(old, new)
    paths = {lib: tmp_path / name for lib, name in FILE_NAMES.items()}
    for lib, text in texts.items():
        if lib not in absent:
            paths[lib].write_text(text, encoding="utf-8")
    monkeypatch.setattr(check, "USLIB", paths["uslib"])
    monkeypatch.setattr(check, "COPIES", {
        lib: check.Copy(lib, paths[lib], COPY_SPELLINGS[lib]) for lib in LIBS})
    return paths


# An edit to the code of one copy's twin_mismatches, which the comparison finds.
DROP_LIMIT = ("return [s_proj, sec_proj, limit, MODELS]",
              "return [s_proj, sec_proj, MODELS]")


def _agreeing(out):
    """The copies the report says agree with uslib's, by library, in the order reported.

    A report names a file outside the repository by its path as the platform writes it, so
    the file's name follows a slash or, on Windows, a backslash.
    """
    return [lib for line in out.splitlines() if "agree outside their product specs" in line
            for lib, name in FILE_NAMES.items()
            if f"/{name} agree" in line or f"\\{name} agree" in line]


def test_with_no_argument_each_copy_the_tree_holds_is_compared(check, capsys, tmp_path,
                                                               monkeypatch):
    """With no argument the check reads uslib's harness and each copy, uklib's, jplib's and
    then krlib's, and reports each comparison: seven statements, and two of each copy's set
    aside."""
    _tree(check, monkeypatch, tmp_path)
    code, out = _run(check, capsys, [])
    assert code == 0, out
    assert _agreeing(out) == list(LIBS), out
    assert out.count("7 statements compared, and 3 and 2 set aside") == 3, out


@pytest.mark.parametrize("faulted", [("krlib",), ("jplib",), ("uklib",), ("uklib", "krlib"),
                                     LIBS])
def test_a_finding_in_one_copy_hides_none_in_another(check, capsys, tmp_path, monkeypatch,
                                                     faulted):
    """Each copy is reported on its own: a change to one copy's code is found in that copy,
    named by its library, the others still agreeing, and with two or three changed each is
    found, counted in its own copy."""
    _tree(check, monkeypatch, tmp_path, [(lib, *DROP_LIMIT) for lib in faulted])
    code, out = _run(check, capsys, [])
    assert code == 1, out
    for lib in LIBS:
        if lib in faulted:
            assert (f"differs: function twin_mismatches (uslib line 10, {lib} line 10)"
                    in out), out
            assert f"check_sec_harness: 1 finding in {lib}'s copy." in out, out
    assert _agreeing(out) == [lib for lib in LIBS if lib not in faulted], out


@pytest.mark.parametrize("refused, faulted", [("krlib", "jplib"), ("jplib", "krlib"),
                                              ("uklib", "krlib")])
def test_a_refused_copy_hides_nothing_found_in_another(check, capsys, tmp_path,
                                                       monkeypatch, refused, faulted):
    """A copy that cannot be compared, its markers gone, is refused, and the others are
    compared all the same, the faulted one's finding reported and the third agreeing:
    exit 2, as any refusal exits."""
    _tree(check, monkeypatch, tmp_path, [(refused, BEGIN, ""), (faulted, *DROP_LIMIT)])
    code, out = _run(check, capsys, [])
    assert code == 2, out
    assert (f"check_sec_harness: refused: {(tmp_path / FILE_NAMES[refused]).resolve()}: no "
            f"line begins '# >>> product specs'") in out, out
    assert f"check_sec_harness: 1 finding in {faulted}'s copy." in out, out
    assert _agreeing(out) == [lib for lib in LIBS if lib not in (refused, faulted)], out


def _missing(tmp_path, lib):
    """The line that refuses ``lib``'s copy, missing from ``tmp_path``."""
    path = (tmp_path / FILE_NAMES[lib]).resolve()
    return (f"check_sec_harness: refused: {path}, {lib}'s copy as COPIES names it, is no "
            f"file")


@pytest.mark.parametrize("absent", LIBS)
def test_a_missing_copy_is_refused_and_the_others_compared(check, capsys, tmp_path,
                                                           monkeypatch, absent):
    """A copy missing where :data:`COPIES` puts it is refused, exit 2, and not passed over:
    every copy exists, so a path in ``COPIES`` gone wrong, or a copy renamed, is an error
    the step must report, since no suite fails on it.  The others are compared all the
    same, their agreement or a finding reported, and with every copy missing each is
    refused."""
    others = [lib for lib in LIBS if lib != absent]
    _tree(check, monkeypatch, tmp_path, absent=(absent,))
    code, out = _run(check, capsys, [])
    assert code == 2, out
    assert _missing(tmp_path, absent) in out, out
    assert _agreeing(out) == others, out
    _tree(check, monkeypatch, tmp_path, [(others[0], *DROP_LIMIT)], absent=(absent,))
    code, out = _run(check, capsys, [])
    assert code == 2 and f"check_sec_harness: 1 finding in {others[0]}'s copy." in out, out
    assert _agreeing(out) == others[1:], out
    for lib in others:
        (tmp_path / FILE_NAMES[lib]).unlink()
    code, out = _run(check, capsys, [])
    assert code == 2, out
    assert all(_missing(tmp_path, lib) in out for lib in LIBS), out


# DIVERGENCES of each form, with krlib's twin_mismatches changed and uklib's and jplib's as
# written: the entry, the exit, and what the report must say.
LIBRARY_DIVERGENCES = {
    "every copy": ({"twin_mismatches": "the copies drop the limit"}, 1,
                   ["allowed: twin_mismatches: the copies drop the limit",
                    "DIVERGENCES['twin_mismatches'] is stale: twin_mismatches no longer "
                    "differs; take its entry out",
                    "check_sec_harness: 1 finding in uklib's copy.",
                    "check_sec_harness: 1 finding in jplib's copy."]),
    "krlib's alone": ({"twin_mismatches": {"krlib": "krlib's T1 drops the limit"}}, 0,
                      ["allowed: twin_mismatches: krlib's T1 drops the limit"]),
    "jplib's alone": ({"twin_mismatches": {"jplib": "jplib's T1 drops the limit"}}, 1,
                      ["differs: function twin_mismatches (uslib line 10, krlib line 10)",
                       "DIVERGENCES['twin_mismatches'] is stale",
                       "check_sec_harness: 1 finding in krlib's copy.",
                       "check_sec_harness: 1 finding in jplib's copy."]),
    "no copy's library": ({"twin_mismatches": {"krlib": "drops the limit",
                                               "frlib": "drops the limit"}}, 1,
                          ["DIVERGENCES['twin_mismatches'] names ['frlib'], no copy's "
                           "library: the copies are uklib, jplib, krlib"]),
    "no library": ({"twin_mismatches": {}}, 1,
                   ["DIVERGENCES['twin_mismatches'] names no library, so it reaches no "
                    "copy",
                    "differs: function twin_mismatches (uslib line 10, krlib line 10)",
                    "check_sec_harness: 2 findings in krlib's copy.",
                    "check_sec_harness: 1 finding in jplib's copy.",
                    "check_sec_harness: 1 finding in uklib's copy."]),
}


@pytest.mark.parametrize("case", sorted(LIBRARY_DIVERGENCES))
def test_a_divergence_reaches_the_copies_it_names(check, capsys, tmp_path, monkeypatch,
                                                 case):
    """``{name: reason}`` holds for every copy, so where only krlib's copy differs it is
    allowed there and stale in uklib's and jplib's; ``{name: {library: reason}}`` holds
    for the copies it names alone, so krlib's entry is allowed in krlib's comparison and
    reaches no other, and jplib's leaves krlib's difference a finding and is stale in
    jplib's; and a library that is no copy's is a finding, and so is an entry that names
    no library, which would otherwise reach no comparison and so never be stale, krlib's
    difference still found."""
    entry, exit_code, said = LIBRARY_DIVERGENCES[case]
    _tree(check, monkeypatch, tmp_path, [("krlib", *DROP_LIMIT)])
    monkeypatch.setattr(check, "DIVERGENCES", entry)
    code, out = _run(check, capsys, [])
    assert code == exit_code, out
    for text in said:
        assert text in out, (text, out)
    if case == "krlib's alone":
        assert _agreeing(out) == list(LIBS), out
