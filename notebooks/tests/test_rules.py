import pytest

from tests.rules import ROOT, notebooks, violations


def test_there_are_notebooks_to_check():
    assert notebooks()


@pytest.mark.parametrize("path", notebooks(), ids=lambda p: p.name)
def test_notebook_obeys_the_rules(path):
    assert violations(path.read_text(encoding="utf-8")) == []


@pytest.mark.parametrize(
    "snippet",
    [
        "import requests",
        "import pandas as pd",
        "class Thing: pass",
        "open('x.txt', 'w')",
        "from pathlib import Path\nPath('x').write_text('y')",
        "fig.savefig('x.png')",
        "learn.Question(prompt='p', options={'once $h$ is small': 'why'}, answer='x')",
        "def long():\n" + "\n".join("    x = 1" for _ in range(25)),
        "@app.cell\ndef _(mo):\n    mo.md('a heading marimo never shows')\n    mo.vstack([])\n",
    ],
)
def test_rules_catch_each_violation(snippet):
    assert violations(snippet)


def test_rules_allow_the_intended_surface():
    ok = (
        "import marimo as mo\nimport numpy as np\nimport sympy as sp\nfrom scipy import linalg\n"
        "import learn\nfrom open_textbook import otkd\nopen('x.txt').read()\n"
        "@app.cell\ndef _():\n" + "\n".join("    y = 2" for _ in range(40))
    )
    assert violations(ok) == []


def test_rules_read_the_notebooks_folder():
    assert all(p.is_relative_to(ROOT) for p in notebooks())
