"""The parts of a study notebook the quiz widgets do not cover.

A notebook follows one spine: the question, try first, warm-up, the idea, a worked example,
common errors, faded practice, mixed practice, a closed-book check, your connection, and the
answers folded at the end. These helpers are the pieces of that spine.
"""

from __future__ import annotations

from collections.abc import Mapping
from typing import Any

import marimo as mo


def question(text: str) -> Any:
    """The notebook's driving question, stated before anything is taught."""
    return mo.callout(mo.md(f"**The question.** {text}"), kind="neutral")


def watch_out(error: str, contrast: str, check: str) -> Any:
    """A common error: state it, show the contrast with the right reasoning, give a check."""
    body = f"**Watch out.** {error}\n\n{contrast}\n\n**Check:** {check}"
    return mo.callout(mo.md(body), kind="warn")


def hint(*steps: str) -> Any:
    """Hints revealed one fold at a time, least help first."""
    return mo.accordion({f"Hint {n}": mo.md(step) for n, step in enumerate(steps, 1)})


def connection(prompt: str) -> Any:
    """Where the learner writes their own link to the idea; kept in the session only."""
    return mo.vstack(
        [
            mo.md(f"## Your connection\n\n{prompt}"),
            mo.ui.text_area(placeholder="Write it in your own words.", full_width=True, rows=4),
        ]
    )


def answers(items: Mapping[str, str]) -> Any:
    """Every practice answer in one fold at the end, never beside its question."""
    return mo.accordion({"Answers": mo.md("\n\n".join(f"**{k}.** {v}" for k, v in items.items()))})
