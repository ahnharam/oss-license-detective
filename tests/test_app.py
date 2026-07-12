"""Streamlit smoke tests for the required first screen and login flow."""

from pathlib import Path

from streamlit.testing.v1 import AppTest

from src.config import QUIZ_DATA_PATH, STUDENT_ID, STUDENT_NAME
from src.data_loader import read_and_compile_quiz


APP_PATH = Path(__file__).resolve().parents[1] / "app.py"


def _markdown_text(app: AppTest) -> str:
    return "\n".join(str(item.value) for item in app.markdown)


def test_first_screen_shows_student_identity_and_login_form() -> None:
    app = AppTest.from_file(str(APP_PATH)).run(timeout=20)
    assert not app.exception
    rendered = _markdown_text(app)
    assert STUDENT_ID in rendered
    assert STUDENT_NAME in rendered
    assert len(app.text_input) == 2
    assert any(button.label == "배지 확인 후 입장" for button in app.button)


def test_failed_then_successful_login() -> None:
    app = AppTest.from_file(str(APP_PATH)).run(timeout=20)
    app.text_input[0].set_value("wrong-user")
    app.text_input[1].set_value("wrong-password")
    login_button = next(
        button for button in app.button if button.label == "배지 확인 후 입장"
    )
    login_button.click()
    app.run(timeout=20)
    assert len(app.error) == 1
    assert "인증에 실패" in app.error[0].value

    app.text_input[0].set_value("detective")
    app.text_input[1].set_value("license2026")
    login_button = next(
        button for button in app.button if button.label == "배지 확인 후 입장"
    )
    login_button.click()
    app.run(timeout=20)
    assert not app.exception
    assert any(radio.label == "수사 메뉴" for radio in app.radio)
    assert "코드 사용 전" in _markdown_text(app)


def test_perfect_answers_render_final_report() -> None:
    questions = read_and_compile_quiz(QUIZ_DATA_PATH)["questions"]
    app = AppTest.from_file(str(APP_PATH))
    app.session_state["authenticated"] = True
    app.session_state["username"] = "detective"
    app.session_state["navigation"] = "최종 보고서"
    app.session_state["answers"] = {
        question["id"]: question["answer"] for question in questions
    }
    app.session_state["confidence"] = {
        question["id"]: "보통" for question in questions
    }
    app.run(timeout=20)

    assert not app.exception
    assert any(metric.value == "100점" for metric in app.metric)
    assert "라이선스 아키텍트" in _markdown_text(app)


def test_stale_session_answers_are_discarded_safely() -> None:
    app = AppTest.from_file(str(APP_PATH))
    app.session_state["authenticated"] = True
    app.session_state["username"] = "detective"
    app.session_state["navigation"] = "최종 보고서"
    app.session_state["answers"] = {"removed-case-id": "old answer"}
    app.session_state["confidence"] = {"removed-case-id": "높음"}
    app.run(timeout=20)

    assert not app.exception
    assert not app.session_state["answers"]
    assert any("10건의 사건이 남아" in warning.value for warning in app.warning)
