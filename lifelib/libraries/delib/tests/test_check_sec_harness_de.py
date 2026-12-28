"""Tests of ``tools/check_sec_harness.py``, which holds delib's SEC harness to uslib's.

``de_sec_support.py`` is uslib's ``sec_support.py`` under delib's own name, and the check
is what keeps the copy a copy (DELIB-SEC-PLAN.md G3, after UKLIB-SEC-PLAN.md U3 and K10):
it compares the two files statement by statement outside their product specs, delib's
three spellings read as uslib's, and holds each file's product specs, which it does not
compare, to what they may hold.  A check that passed everything would leave every suite
green on drifted copies, so each kind of finding is shown here on small synthetic files
written to ``tmp_path``, shaped as the real ones are, shared code around a block of product
specs.  These are jplib's tests of the check, ``test_check_sec_harness_jp.py``, with
delib's spellings where jplib's has its own:

* the pair as written agrees, and a change to code in either copy fails, as does a
  function that only one copy holds;
* a file whose markers are missing, doubled or out of order is refused, exit 2;
* prose is each library's own: a changed docstring, a constant's documentation or a
  comment passes, and so does a uslib spelling in delib's prose, and a change to the code
  of one copy's product specs;
* uslib's spellings in delib's code fail, outside the product specs and inside them;
* each rule of the product specs, in either file: a statement there that is not a
  definition, an assignment to plain names or an assignment's documentation fails, with
  its line; so does a name bound there, by any means, that either file binds outside
  them, and a ``global`` declaration there of such a name; and what the rules allow
  passes, a comprehension's loop variable and a function's local among it, which bind no
  name of the module;
* ``DIVERGENCES``: an entry whose name no longer differs fails, and so does one with no
  reason, and one with its reason is reported as allowed.

And what one copy among several adds, jplib's standing beside delib's as the other copy:

* a copy is known by its file's name, and a name that gives no library is refused, exit 2;
* the copy the check holds as delib's is this library's own ``de_sec_support.py``, read
  with delib's three spellings;
* jplib's spellings and uklib's in delib's code fail too, outside the product specs and
  inside them, since a product spec of one library is written from another's;
* with no argument, each copy is compared and reported on its own, so that a finding in
  one, or a copy refused, hides nothing found in the other, and a copy missing where the
  check looks for it is refused, the other compared all the same;
* a divergence may name the copies it holds for, ``{name: {library: reason}}``, and reaches
  no other, and one that names no library, or a library no copy is, is a finding.

The no-argument runs read synthetic files too: the tool's ``USLIB`` and ``COPIES`` are
pointed at ``tmp_path`` under ``monkeypatch``.  Per ``CLAUDE.md`` no test here reads another
library's file, so none runs the check on the repository's harnesses: that is CI's ``test``
job's step, which ``test_compiled_conventions_de.py`` holds to the workflow.  What a test
here can hold of the repository is delib's own part of it: the path and the spellings the
tool gives delib's copy.  The tool is the source repository's, outside the library, so it is
loaded by its path, under a module name of its own, and every test skips, with the reason,
where it is absent, as from a ``lifelib.create()`` copy.
"""
import ast
import importlib.util

import pytest

from de_registry import LIB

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

DE_SPECS = BEGIN + '''
def _term_state(row):
    """Term's opening state."""
    return row["sum_assured"]


SEC_SPECS: dict = {"Term_DE_SEC": SecSpec()}

''' + END

BOTTOM = '''

CYTHON_SHARD = "USLIB_CYTHON_SHARD"


def cython_shard(name):
    """The shard of a test module."""
    found = re.fullmatch(r"test_(\\w+)_us_sec\\.py", name)
    return found and found.group(1)
'''


# The spellings G3 substituted in delib's copy, and J3 in jplib's, (uslib's, the copy's).
DE_SPELLINGS = (("us_registry", "de_registry"), ("USLIB_", "DELIB_"),
                ("_us_sec", "_de_sec"))
JP_SPELLINGS = (("us_registry", "jp_registry"), ("USLIB_", "JPLIB_"),
                ("_us_sec", "_jp_sec"))


def _spelt(text, spellings):
    """uslib's ``text`` with a copy's three spellings."""
    for us, own in spellings:
        text = text.replace(us, own)
    return text


def as_delib(text):
    """uslib's ``text`` with delib's three spellings, as G3 substituted them."""
    return _spelt(text, DE_SPELLINGS)


FILES = {"uslib": TOP + US_SPECS + BOTTOM,
         "delib": as_delib(TOP) + DE_SPECS + as_delib(BOTTOM)}


@pytest.fixture(scope="module")
def check():
    """The tool as a module, loaded by its path under a name of its own, with no divergence
    entered: those the tool lists are between the repository's harnesses, and the synthetic
    files here are not theirs.  They are kept as ``REPOSITORY_DIVERGENCES``, for the test
    that reads delib's own."""
    if not TOOL.is_file():
        pytest.skip("tools/check_sec_harness.py is the source repository's, and it is "
                    "absent, as from a lifelib.create() copy")
    spec = importlib.util.spec_from_file_location("check_sec_harness_de", TOOL)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    module.REPOSITORY_DIVERGENCES, module.DIVERGENCES = module.DIVERGENCES, {}
    return module


def _pair(tmp_path, lib=None, old=None, new=None):
    """The synthetic pair written to ``tmp_path``, ``(uslib's, delib's)``, with ``old``
    replaced by ``new`` in ``lib``'s file where one is given."""
    texts = dict(FILES)
    if lib is not None:
        assert texts[lib].count(old) == 1, old
        texts[lib] = texts[lib].replace(old, new)
    paths = tmp_path / "sec_support.py", tmp_path / "de_sec_support.py"
    for path, lib in zip(paths, ("uslib", "delib")):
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
    two of delib's."""
    code, out = _run(check, capsys, _pair(tmp_path))
    assert code == 0, out
    assert "agree outside their product specs: 7 statements compared, and 3 and 2 set " \
           "aside" in out, out


@pytest.mark.parametrize("lib", ["uslib", "delib"])
def test_a_changed_code_line_in_either_copy_fails(check, capsys, tmp_path, lib):
    """The finding names the function and shows the line, from uslib's side of the diff
    to delib's: removed where delib's copy changed it, added where uslib's did."""
    code, out = _run(check, capsys, _pair(
        tmp_path, lib, "return [s_proj, sec_proj, limit, MODELS]",
        "return [s_proj, sec_proj, MODELS]"))
    assert code == 1, out
    assert "differs: function twin_mismatches" in out, out
    side = "-" if lib == "delib" else "+"
    assert f"{side}    return [s_proj, sec_proj, limit, MODELS]" in out, out


@pytest.mark.parametrize("lib", ["uslib", "delib"])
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


@pytest.mark.parametrize("lib", ["uslib", "delib"])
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


# Prose, and the product specs' code, are each library's own: an edit to delib's copy, as
# (what, its replacement).
OWN = {
    "module docstring": (
        '"""The synthetic harness: the module\'s docstring, which is prose."""',
        '"""delib\'s own words for it, which name us_registry and USLIB_ freely."""'),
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
    code, out = _run(check, capsys, _pair(tmp_path, "delib", *OWN[edit]))
    assert code == 0, out


# A uslib spelling in delib's code: what replaces what, and the statement the finding
# names, by its first line and how the report gives it, ``{line}`` its number.
SPELLINGS = {
    "import outside": ("from de_registry import MODELS, model_path",
                       "from us_registry import MODELS, model_path",
                       "from us_registry import MODELS, model_path",
                       "from us_registry import (line {line})"),
    "constant outside": ('CYTHON_SHARD = "DELIB_CYTHON_SHARD"',
                         'CYTHON_SHARD = "USLIB_CYTHON_SHARD"',
                         'CYTHON_SHARD = "USLIB_CYTHON_SHARD"',
                         "assignment CYTHON_SHARD (line {line})"),
    "regex outside": ('"test_(\\w+)_de_sec\\.py"', '"test_(\\w+)_us_sec\\.py"',
                      "def cython_shard(name):", "function cython_shard (line {line})"),
    "function in the specs": ('return row["sum_assured"]',
                              'return row["sum_assured"] or "test_term_us_sec.py"',
                              "def _term_state(row):",
                              "delib's product specs, line {line}:"),
    "assignment in the specs": ('{"Term_DE_SEC": SecSpec()}',
                                '{"Term_DE_SEC": SecSpec(), "USLIB_SHARD": None}',
                                'SEC_SPECS: dict = {"Term_DE_SEC": SecSpec(), '
                                '"USLIB_SHARD": None}',
                                "delib's product specs, line {line}:"),
}


@pytest.mark.parametrize("case", sorted(SPELLINGS))
def test_a_uslib_spelling_in_delib_s_code_fails(check, capsys, tmp_path, case):
    """Read as uslib's, delib's ``from us_registry import`` compares equal to uslib's own
    import, so the check refuses a uslib spelling in delib's code by itself: outside the
    product specs, and inside them, which are not compared at all."""
    old, new, start, where = SPELLINGS[case]
    paths = _pair(tmp_path, "delib", old, new)
    where = where.format(line=_line(paths[1].read_text(encoding="utf-8"), start))
    code, out = _run(check, capsys, paths)
    assert code == 1, out
    found = [line for line in out.splitlines() if "delib spells uslib's" in line]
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


@pytest.mark.parametrize("lib", ["uslib", "delib"])
@pytest.mark.parametrize("case", sorted(REFUSED))
def test_the_product_specs_hold_no_other_statement_and_no_shared_name(
        check, capsys, tmp_path, lib, case):
    """Each statement the product specs may not hold fails the check, in either file,
    with its line: a statement that is not a definition, an assignment to plain names, or
    the string that documents an assignment; a name the product specs bind, in whatever
    way, that the harness binds outside them; and a ``global`` declaration of one."""
    statement, line, said = REFUSED[case]
    paths = _with_specs(tmp_path, lib, statement)
    number = _line(paths[lib == "delib"].read_text(encoding="utf-8"), line,
                   after=BEGIN.rstrip("\n"))
    code, out = _run(check, capsys, paths)
    assert code == 1, out
    found = [text for text in out.splitlines()
             if text.startswith(f"{lib}'s product specs, line {number}: ") and said in text]
    assert found, out


@pytest.mark.parametrize("lib, other", [("uslib", "delib"), ("delib", "uslib")])
def test_a_name_bound_outside_the_specs_in_the_other_file_alone_is_refused(
        check, capsys, tmp_path, lib, other):
    """The names held are those either file binds outside its product specs: a helper of
    one file's shared code alone, defined among the other's product specs, fails there
    too, besides being only in the one."""
    paths = dict(zip(("uslib", "delib"), _pair(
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


@pytest.mark.parametrize("lib", ["uslib", "delib"])
def test_the_product_specs_may_hold_definitions_and_names_of_their_own(
        check, capsys, tmp_path, lib):
    code, out = _run(check, capsys, _with_specs(tmp_path, lib, ALLOWED))
    assert code == 0, out


def test_a_stale_divergence_fails(check, capsys, tmp_path, monkeypatch):
    """An entry for a name that no longer differs is itself a finding, so that
    ``DIVERGENCES`` stays the record of what differs and why."""
    monkeypatch.setattr(check, "DIVERGENCES", {"twin_mismatches": "delib's T1 needs it"})
    code, out = _run(check, capsys, _pair(tmp_path))
    assert code == 1, out
    assert ("DIVERGENCES['twin_mismatches'] is stale: twin_mismatches no longer differs; "
            "take its entry out") in out, out


def _differing(tmp_path):
    return _pair(tmp_path, "delib", "return [s_proj, sec_proj, limit, MODELS]",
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
                        {"twin_mismatches": "delib's T1 drops the limit"})
    code, out = _run(check, capsys, _differing(tmp_path))
    assert code == 0, out
    assert "allowed: twin_mismatches: delib's T1 drops the limit" in out, out


# ---------------------------------------------------------------------------
# What one copy among several adds


def test_a_copy_whose_name_gives_no_library_is_refused(check, capsys, tmp_path):
    """Given two paths, the second's library is its file name's, ``de_sec_support.py``
    delib's; a copy named otherwise gives no library, and is not compared, exit 2, the
    refusal naming the names that do."""
    us, de = _pair(tmp_path)
    other = de.with_name("xx_sec_support.py")
    de.rename(other)
    code, out = _run(check, capsys, (us, other))
    assert code == 2, out
    names = " or ".join(f"{copy.path.name}, {copy.library}'s"
                        for copy in check.COPIES.values())
    assert "de_sec_support.py, delib's" in names, names
    assert out.startswith("check_sec_harness: refused: ") and (
        f"xx_sec_support.py: its name gives no library; a copy of uslib's harness is named "
        f"as its library names it, {names}") in out, out


# A spelling of another copy's in delib's code: what replaces what, and the statement the
# finding names, by its first line and how the report gives it, as in SPELLINGS above.
# ``xx`` and ``XX`` stand for the other library's tag.
OTHER_IN_DELIB = {
    "import outside": ("from de_registry import MODELS, model_path",
                       "from xx_registry import MODELS, model_path",
                       "from xx_registry import MODELS, model_path",
                       "from xx_registry import (line {line})"),
    "constant outside": ('CYTHON_SHARD = "DELIB_CYTHON_SHARD"',
                         'CYTHON_SHARD = "XXLIB_CYTHON_SHARD"',
                         'CYTHON_SHARD = "XXLIB_CYTHON_SHARD"',
                         "assignment CYTHON_SHARD (line {line})"),
    "regex outside": ('"test_(\\w+)_de_sec\\.py"', '"test_(\\w+)_xx_sec\\.py"',
                      "def cython_shard(name):", "function cython_shard (line {line})"),
    "function in the specs": ('return row["sum_assured"]',
                              'return row["sum_assured"] or "test_term_xx_sec.py"',
                              "def _term_state(row):",
                              "delib's product specs, line {line}:"),
    "assignment in the specs": ('{"Term_DE_SEC": SecSpec()}',
                                '{"Term_DE_SEC": SecSpec(), "XXLIB_SHARD": None}',
                                'SEC_SPECS: dict = {"Term_DE_SEC": SecSpec(), '
                                '"XXLIB_SHARD": None}',
                                "delib's product specs, line {line}:"),
}


@pytest.mark.parametrize("tag", ["uk", "jp"])
@pytest.mark.parametrize("case", sorted(OTHER_IN_DELIB))
def test_another_copy_s_spelling_in_delib_s_code_fails(check, capsys, tmp_path, case, tag):
    """delib's code may hold no other copy's spellings either: a product spec of one
    library is written from another's.  Outside the product specs such a statement also
    differs from uslib's, and inside them, which are not compared, the finding is all
    there is; either way it is one finding of its own, naming the other library's spelling
    and delib's."""
    old, new, start, where = (text.replace("xx", tag).replace("XX", tag.upper())
                              for text in OTHER_IN_DELIB[case])
    paths = _pair(tmp_path, "delib", old, new)
    where = where.format(line=_line(paths[1].read_text(encoding="utf-8"), start))
    code, out = _run(check, capsys, paths)
    assert code == 1, out
    found = [line for line in out.splitlines() if f"delib spells {tag}lib's" in line]
    assert len(found) == 1 and where in found[0], out
    assert "delib spells uslib's" not in out, out


# A name spelt for its library, bound by one file outside its product specs, by its
# library's name.
SPELT_NAMES = {"uslib": "USLIB_ONLY", "delib": "DELIB_ONLY"}


@pytest.mark.parametrize("lib, other", [("delib", "uslib"), ("uslib", "delib")])
def test_a_name_is_held_as_written_and_as_uslib_spells_it(check, capsys, tmp_path, lib,
                                                          other):
    """A name of delib's is held in both spellings, as written and read as uslib's: a name
    one file's product specs bind, which the other file binds outside them in its own
    library's spelling, is bound outside them all the same, as a shared statement moved
    into the product specs and spelt for its library would be.  So delib's ``DELIB_ONLY``
    there is refused where uslib's file binds ``USLIB_ONLY`` outside, and uslib's
    ``USLIB_ONLY`` there where delib's binds ``DELIB_ONLY``."""
    paths = dict(zip(("uslib", "delib"), _pair(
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


# A synthetic copy of jplib's, beside delib's, for the runs with no argument: uslib's shared
# code in jplib's spellings around product specs of jplib's own.
JP_SPECS = BEGIN + '''
def _ci_state(row):
    """CI's opening state."""
    return row["sum_assured"]


SEC_SPECS: dict = {"Term_JP_SEC": SecSpec()}

''' + END

JPLIB_FILE = _spelt(TOP, JP_SPELLINGS) + JP_SPECS + _spelt(BOTTOM, JP_SPELLINGS)

# Each library's file, by the name its library gives it.
FILE_NAMES = {"uslib": "sec_support.py", "jplib": "jp_sec_support.py",
              "delib": "de_sec_support.py"}


def _tree(check, monkeypatch, tmp_path, edits=(), absent=()):
    """The three synthetic files written to ``tmp_path`` as the tool's ``USLIB`` and
    ``COPIES``, under ``monkeypatch``: each ``(lib, old, new)`` of ``edits`` replaces
    ``old`` by ``new`` in ``lib``'s file, and a library of ``absent`` has no file."""
    texts = {"uslib": FILES["uslib"], "jplib": JPLIB_FILE, "delib": FILES["delib"]}
    for lib, old, new in edits:
        assert texts[lib].count(old) == 1, old
        texts[lib] = texts[lib].replace(old, new)
    paths = {lib: tmp_path / name for lib, name in FILE_NAMES.items()}
    for lib, text in texts.items():
        if lib not in absent:
            paths[lib].write_text(text, encoding="utf-8")
    monkeypatch.setattr(check, "USLIB", paths["uslib"])
    monkeypatch.setattr(check, "COPIES", {
        "jplib": check.Copy("jplib", paths["jplib"], JP_SPELLINGS),
        "delib": check.Copy("delib", paths["delib"], DE_SPELLINGS)})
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
    """With no argument the check reads uslib's harness and each copy, jplib's and then
    delib's, and reports each comparison: seven statements, and two of each copy's set
    aside."""
    _tree(check, monkeypatch, tmp_path)
    code, out = _run(check, capsys, [])
    assert code == 0, out
    assert _agreeing(out) == ["jplib", "delib"], out
    assert out.count("7 statements compared, and 3 and 2 set aside") == 2, out


@pytest.mark.parametrize("faulted", [("delib",), ("jplib",), ("jplib", "delib")])
def test_a_finding_in_one_copy_hides_none_in_the_other(check, capsys, tmp_path, monkeypatch,
                                                       faulted):
    """Each copy is reported on its own: a change to one copy's code is found in that copy,
    named by its library, the other still agreeing, and with both changed both are found,
    each counted in its own copy."""
    _tree(check, monkeypatch, tmp_path, [(lib, *DROP_LIMIT) for lib in faulted])
    code, out = _run(check, capsys, [])
    assert code == 1, out
    for lib in ("jplib", "delib"):
        if lib in faulted:
            assert (f"differs: function twin_mismatches (uslib line 10, {lib} line 10)"
                    in out), out
            assert f"check_sec_harness: 1 finding in {lib}'s copy." in out, out
    assert _agreeing(out) == [lib for lib in ("jplib", "delib") if lib not in faulted], out


@pytest.mark.parametrize("refused, faulted", [("delib", "jplib"), ("jplib", "delib")])
def test_a_refused_copy_hides_nothing_found_in_the_other(check, capsys, tmp_path,
                                                         monkeypatch, refused, faulted):
    """A copy that cannot be compared, its markers gone, is refused, and the other is
    compared all the same, its finding reported: exit 2, as any refusal exits."""
    _tree(check, monkeypatch, tmp_path, [(refused, BEGIN, ""), (faulted, *DROP_LIMIT)])
    code, out = _run(check, capsys, [])
    assert code == 2, out
    assert (f"check_sec_harness: refused: {(tmp_path / FILE_NAMES[refused]).resolve()}: no "
            f"line begins '# >>> product specs'") in out, out
    assert f"check_sec_harness: 1 finding in {faulted}'s copy." in out, out


def _missing(tmp_path, lib):
    """The line that refuses ``lib``'s copy, missing from ``tmp_path``."""
    path = (tmp_path / FILE_NAMES[lib]).resolve()
    return (f"check_sec_harness: refused: {path}, {lib}'s copy as COPIES names it, is no "
            f"file")


@pytest.mark.parametrize("absent, other", [("delib", "jplib"), ("jplib", "delib")])
def test_a_missing_copy_is_refused_and_the_other_compared(check, capsys, tmp_path,
                                                          monkeypatch, absent, other):
    """A copy missing where :data:`COPIES` puts it is refused, exit 2, and not passed over:
    every copy exists, so a path in ``COPIES`` gone wrong, or a copy renamed, is an error
    the step must report, since no suite fails on it.  The other copy is compared all the
    same, its agreement or its finding reported, and with both missing both are refused."""
    _tree(check, monkeypatch, tmp_path, absent=(absent,))
    code, out = _run(check, capsys, [])
    assert code == 2, out
    assert _missing(tmp_path, absent) in out, out
    assert _agreeing(out) == [other], out
    _tree(check, monkeypatch, tmp_path, [(other, *DROP_LIMIT)], absent=(absent,))
    code, out = _run(check, capsys, [])
    assert code == 2 and f"check_sec_harness: 1 finding in {other}'s copy." in out, out
    (tmp_path / FILE_NAMES[other]).unlink()
    code, out = _run(check, capsys, [])
    assert code == 2, out
    assert _missing(tmp_path, absent) in out and _missing(tmp_path, other) in out, out


def test_the_check_holds_delib_s_own_copy_with_its_spellings(check):
    """The copy the tool compares as delib's is this library's ``tests/de_sec_support.py``,
    read with delib's three spellings, and the file is there.  A path gone wrong in the
    tool, a directory misspelt or the file renamed, would otherwise leave delib's copy
    uncompared, or compare another file, with every suite green; and a spelling lost
    would read a line of delib's code as differing from uslib's, or one spelt as uslib's
    as agreeing.  It reads the tool and no file of another library."""
    held = check.COPIES["delib"]
    own = LIB / "tests" / "de_sec_support.py"
    assert held.library == "delib", held
    assert held.path.resolve() == own.resolve(), (
        f"the tool compares {held.path} as delib's copy, not {own}")
    assert own.is_file(), f"{own} is absent"
    assert tuple(held.substitutions) == DE_SPELLINGS, held.substitutions
    assert check.copy_of(own) == held


def test_delib_s_divergences_are_the_three_its_plan_gives(check):
    """The repository's divergences reach delib's copy with three names, each entered for
    delib with a reason of its own: the reports a fingerprint freezes, those of them a model
    has by month, and C2's tolerance, which delib's copy holds at the 1e-10 its reason gives,
    where uslib's is 1e-12 (DELIB-SEC-PLAN.md G3).  It reads the tool and delib's own
    harness, parsed, and no file of another library."""
    reaching = {name: entry for name, entry in check.REPOSITORY_DIVERGENCES.items()
                if not isinstance(entry, dict) or "delib" in entry}
    assert sorted(reaching) == ["FINGERPRINT_REPORTS", "FINGERPRINT_RTOL", "_point_frames"]
    assert all(isinstance(entry, dict) and entry["delib"] for entry in reaching.values())
    assert "1e-10" in reaching["FINGERPRINT_RTOL"]["delib"], reaching
    tree = ast.parse((LIB / "tests" / "de_sec_support.py").read_text(encoding="utf-8"))
    values = [ast.literal_eval(node.value) for node in tree.body
              if isinstance(node, ast.Assign)
              and [getattr(t, "id", None) for t in node.targets] == ["FINGERPRINT_RTOL"]]
    assert values == [1e-10], values


# DIVERGENCES of each form, with delib's twin_mismatches changed and jplib's as written:
# the entry, the exit, and what the report must say.
LIBRARY_DIVERGENCES = {
    "every copy": ({"twin_mismatches": "the copies drop the limit"}, 1,
                   ["allowed: twin_mismatches: the copies drop the limit",
                    "DIVERGENCES['twin_mismatches'] is stale: twin_mismatches no longer "
                    "differs; take its entry out",
                    "check_sec_harness: 1 finding in jplib's copy."]),
    "delib's alone": ({"twin_mismatches": {"delib": "delib's T1 drops the limit"}}, 0,
                      ["allowed: twin_mismatches: delib's T1 drops the limit"]),
    "jplib's alone": ({"twin_mismatches": {"jplib": "jplib's T1 drops the limit"}}, 1,
                      ["differs: function twin_mismatches (uslib line 10, delib line 10)",
                       "DIVERGENCES['twin_mismatches'] is stale",
                       "check_sec_harness: 1 finding in delib's copy.",
                       "check_sec_harness: 1 finding in jplib's copy."]),
    "no copy's library": ({"twin_mismatches": {"delib": "drops the limit",
                                               "krlib": "drops the limit"}}, 1,
                          ["DIVERGENCES['twin_mismatches'] names ['krlib'], no copy's "
                           "library: the copies are jplib, delib"]),
    "no library": ({"twin_mismatches": {}}, 1,
                   ["DIVERGENCES['twin_mismatches'] names no library, so it reaches no "
                    "copy",
                    "differs: function twin_mismatches (uslib line 10, delib line 10)",
                    "check_sec_harness: 2 findings in delib's copy.",
                    "check_sec_harness: 1 finding in jplib's copy."]),
}


@pytest.mark.parametrize("case", sorted(LIBRARY_DIVERGENCES))
def test_a_divergence_reaches_the_copies_it_names(check, capsys, tmp_path, monkeypatch,
                                                 case):
    """``{name: reason}`` holds for every copy, so where only delib's copy differs it is
    allowed there and stale in jplib's; ``{name: {library: reason}}`` holds for the copies
    it names alone, so delib's entry is allowed in delib's comparison and reaches no other,
    and jplib's leaves delib's difference a finding and is stale in jplib's; and a library
    that is no copy's is a finding, and so is an entry that names no library, which would
    otherwise reach no comparison and so never be stale, delib's difference still found."""
    entry, exit_code, said = LIBRARY_DIVERGENCES[case]
    _tree(check, monkeypatch, tmp_path, [("delib", *DROP_LIMIT)])
    monkeypatch.setattr(check, "DIVERGENCES", entry)
    code, out = _run(check, capsys, [])
    assert code == exit_code, out
    for text in said:
        assert text in out, (text, out)
    if case == "delib's alone":
        assert _agreeing(out) == ["jplib", "delib"], out
