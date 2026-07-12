"""Pure scoring and investigator-profile tests."""

from src.config import QUIZ_DATA_PATH
from src.data_loader import read_and_compile_quiz
from src.quiz_engine import result_profile, score_answers, strongest_category


QUESTIONS = read_and_compile_quiz(QUIZ_DATA_PATH)["questions"]


def test_perfect_score_and_category_breakdown() -> None:
    answers = {question["id"]: question["answer"] for question in QUESTIONS}
    result = score_answers(QUESTIONS, answers)
    assert result["correct"] == 10
    assert result["percent"] == 100
    assert all(score == 100 for score in result["category_percent"].values())


def test_unanswered_quiz_scores_zero() -> None:
    result = score_answers(QUESTIONS, {})
    assert result["correct"] == 0
    assert result["percent"] == 0
    assert len(result["review"]) == 10
    assert all(row["selected"] is None for row in result["review"])


def test_one_correct_answer_scores_ten_percent() -> None:
    first = QUESTIONS[0]
    result = score_answers(QUESTIONS, {first["id"]: first["answer"]})
    assert result["correct"] == 1
    assert result["percent"] == 10


def test_profile_boundaries() -> None:
    assert result_profile(90)["badge"] == "S"
    assert result_profile(89)["badge"] == "A"
    assert result_profile(70)["badge"] == "A"
    assert result_profile(69)["badge"] == "B"
    assert result_profile(50)["badge"] == "B"
    assert result_profile(49)["badge"] == "C"


def test_strongest_category_is_stable_for_ties() -> None:
    assert strongest_category({"notice": 80, "risk": 80}) == "notice"
    assert strongest_category({}) is None

