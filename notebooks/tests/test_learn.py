import random

import pytest

import learn
from learn.quiz import CONFIDENCE, Question


def q(answer="b"):
    return Question(prompt=r"Is $\frac{a}{b}$ {braced}?", options={"a": "no", "b": "yes"}, answer=answer, revisit="m02 §1")


def test_a_question_needs_its_answer_among_the_options():
    with pytest.raises(ValueError):
        q(answer="c")


def test_shuffle_is_fixed_per_question_and_keeps_every_option():
    assert q().shuffled() == q().shuffled()
    assert sorted(q().shuffled()) == ["a", "b"]


def test_latex_braces_survive_the_form_template():
    form = learn.quiz([q()])
    assert form.value is None
    assert "frac" in form.text and "{braced}" in form.text


def test_feedback_waits_for_submission_then_scores_and_scores_confidence():
    assert "Check answers" in learn.feedback([q()], None).text
    right = learn.feedback([q()], {"a0": "b", "c0": "Certain"}).text
    wrong = learn.feedback([q()], {"a0": "a", "c0": "Certain"}).text
    assert "1 / 1" in right and "0.003" in right
    assert "0 / 1" in wrong and "confident miss" in wrong and "Revisit m02 §1" in wrong


def test_reveal_hides_the_result_until_a_prediction_is_locked():
    assert "Lock in" in learn.reveal(q(), None, "SECRET").text
    assert "SECRET" not in learn.reveal(q(), {"a0": None}, "SECRET").text
    assert "SECRET" in learn.reveal(q(), {"a0": "a"}, "SECRET").text


def test_numeric_check_respects_tolerance_and_always_offers_the_solution():
    near = learn.check({"x": 0.68}, answer=0.6818, tolerance=0.005, worked="WORKED").text
    far = learn.check({"x": 0.5}, answer=0.6818, tolerance=0.005, worked="WORKED").text
    assert "Right" in near and "Not quite" in far and "Worked solution" in far


def test_ordering_marks_each_step_against_the_true_order():
    steps = ["one", "two", "three"]
    display = list(steps)
    random.Random("Order").shuffle(display)
    perfect = {f"s{i}": str(steps.index(s) + 1) for i, s in enumerate(display)}
    assert "3 / 3" in learn.check_order("Order", steps, perfect).text
    assert "0 / 3" in learn.check_order("Order", steps, {k: None for k in perfect}).text


def test_confidence_levels_read_as_probabilities():
    assert all(0.5 <= p < 1 for p in CONFIDENCE.values())


def test_source_names_the_repository_file_and_line():
    from open_textbook.otkd.solvers import newton

    text = learn.source(newton.newton).text
    assert "solvers/otkd/src/open_textbook/otkd/solvers/newton.py:" in text
    with pytest.raises(ValueError):
        learn.source()


def test_source_file_shows_a_slice_of_a_repository_file():
    text = learn.source_file("solvers/ot-solve/src/kernels/newton.rs", start=1, end=5).text
    assert "solvers/ot-solve/src/kernels/newton.rs:1-5" in text


def test_spine_pieces_render():
    assert "The question." in learn.question("Why?").text
    text = learn.watch_out("Dividing by h.", "Contrast.", "Halve h.").text
    assert "Watch out." in text and "Check:" in text
    assert "Hint 2" in learn.hint("a", "b").text
    assert "Your connection" in learn.connection("Where?").text
    assert "Answers" in learn.answers({"1": "x"}).text


def test_breaks_and_derivations_validate():
    with pytest.raises(ValueError):
        learn.Breaks(1, "Newton", " ", "x", "y")
    with pytest.raises(ValueError):
        learn.Derivation("§1 A", "Insecure", "http://example.org", "x")
    with pytest.raises(ValueError):
        learn.derivations([])


def test_corner_finds_every_example_and_reads_every_committed_payload():
    from learn import corner

    for name in ("double-wishbone", "double-wishbone-two-leg", "double-wishbone-ubj",
                 "double-wishbone-compliant", "ride-height", "quarter-car"):
        assert (corner.example(name) / "topology.yaml").is_file()
    for path in sorted(corner.BUNDLE.glob("*/out.js")):
        assert corner.read_payload(path), path
    with pytest.raises(FileNotFoundError):
        corner.example("no-such-model")
