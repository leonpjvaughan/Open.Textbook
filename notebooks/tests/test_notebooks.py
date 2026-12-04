"""Each notebook carries the study spine, its bank entries line up, and it runs headless."""

import re
import subprocess
import sys
from collections import Counter

import pytest

from learn import bank
from tests.rules import ROOT, notebook_id, notebooks

BOOKS = {notebook_id(p): p for p in notebooks()}
ALL = [(n, item) for n in bank.available() for item in bank.questions(n) + bank.recall(n)]

SPINE = (
    "learn.question(",
    "learn.objectives(",
    "learn.predict(",
    "learn.watch_out(",
    "learn.hint(",
    "learn.numeric(",
    "learn.connection(",
    "learn.answers(",
    "learn.takeaways(",
)


def test_every_notebook_has_a_bank_module_and_every_module_a_notebook():
    assert set(BOOKS) == set(bank.available())


@pytest.mark.parametrize("n", sorted(BOOKS))
def test_notebook_carries_the_study_spine(n):
    text = BOOKS[n].read_text(encoding="utf-8")
    missing = [piece for piece in SPINE if piece not in text]
    assert not missing, f"{n} lacks {missing}"
    assert f'learn.bank.questions("{n}")' in text
    assert f'learn.bank.derived("{n}")' in text
    if bank.ORDER.index(n) > 0:
        assert f'learn.bank.warmup("{n}")' in text


@pytest.mark.parametrize("n", sorted(BOOKS))
def test_bank_sizes(n):
    assert len(bank.questions(n)) >= 5, f"{n} quiz"
    assert len(bank.recall(n)) >= 3, f"{n} recall"
    assert bank.derived(n), f"{n} has no derivation sources"


@pytest.mark.parametrize(("n", "item"), ALL, ids=lambda x: str(x)[:40])
def test_every_option_explains_itself(n, item):
    assert len(item.options) >= 3
    assert all(len(why) > 20 for why in item.options.values())


@pytest.mark.parametrize("n", sorted(BOOKS))
def test_answers_are_not_cued_by_their_position(n):
    items = bank.questions(n) + bank.recall(n)
    slots = Counter(item.shuffled().index(item.answer) for item in items)
    assert max(slots.values()) <= 0.6 * len(items), f"{n}: reorder some options dicts; slots {dict(slots)}"


@pytest.mark.parametrize(("n", "item"), ALL, ids=lambda x: str(x)[:40])
def test_option_labels_are_plain_text(n, item):
    assert not [o for o in item.options if "$" in o or "\\" in o], "radio labels do not render LaTeX"


def test_warmup_draws_only_from_earlier_notebooks_without_repeats():
    done = bank.available()
    for n in done:
        items = bank.warmup(n)
        earlier = [x for m in bank.ORDER[: bank.ORDER.index(n)] if m in done for x in bank.recall(m)]
        assert all(x in earlier for x in items)
        assert len({x.prompt for x in items}) == len(items)
        if earlier:
            assert items, f"{n} has earlier notebooks but no warm-up"


def _sections(text):
    marks = list(re.finditer(r"^\s*## (\d+)\. ", text, flags=re.MULTILINE))
    ends = [m.start() for m in marks[1:]] + [len(text)]
    return {int(m.group(1)): text[m.start() : end] for m, end in zip(marks, ends, strict=True)}


@pytest.mark.parametrize("n", sorted(BOOKS))
def test_breaks_notes_and_sources_point_at_real_sections(n):
    text = BOOKS[n].read_text(encoding="utf-8")
    sections = _sections(text)
    noted = {b.section for b in bank._module(n).BREAKS}
    assert noted, f"{n} has no 'when it breaks' notes"
    assert noted <= set(sections), f"notes for missing sections {noted - set(sections)}"
    for k, body in sections.items():
        placed = f'learn.bank.breaks("{n}", {k})' in body
        assert placed == (k in noted), f"{n} §{k}: note placed {placed}"
    for d in bank.derived(n):
        number = re.match(r"§(\d+) ", d.section)
        assert number and int(number.group(1)) in sections, d.section


@pytest.mark.parametrize("n", sorted(BOOKS))
def test_notebook_runs_headless(n):
    run = subprocess.run(
        [sys.executable, str(BOOKS[n])], cwd=ROOT, capture_output=True, text=True, timeout=600
    )
    assert run.returncode == 0, run.stderr[-3000:]
    assert "Traceback" not in run.stderr, run.stderr[-3000:]


def test_marimo_check_passes():
    run = subprocess.run(
        [sys.executable, "-m", "marimo", "check", *map(str, BOOKS.values())],
        cwd=ROOT, capture_output=True, text=True, timeout=300,
    )
    assert run.returncode == 0 and not run.stdout.strip(), run.stdout + run.stderr


def _cited_urls() -> set[str]:
    books = ROOT.parent / "books"
    return {
        url
        for path in books.glob("*/sources.yaml")
        for url in re.findall(r"url:\s*(\S+)", path.read_text(encoding="utf-8"))
    }


@pytest.mark.parametrize("n", sorted(BOOKS))
def test_every_source_is_one_the_books_already_cite(n):
    cited = _cited_urls()
    unknown = [d.url for d in bank.derived(n) if d.url not in cited]
    assert not unknown, f"{n} cites URLs no books/*/sources.yaml has checked: {unknown}"
