"""Quiz schema, compilation, and cache tests."""

from __future__ import annotations

import json
import os
from copy import deepcopy
from pathlib import Path

import pytest

import src.data_loader as data_loader
from src.config import QUIZ_DATA_PATH
from src.data_loader import QuizDataError, load_quiz, load_quiz_bundle, read_and_compile_quiz


def _payload() -> dict:
    return json.loads(QUIZ_DATA_PATH.read_text(encoding="utf-8"))


def _write_payload(tmp_path: Path, payload: dict) -> Path:
    target = tmp_path / "quiz.json"
    target.write_text(json.dumps(payload, ensure_ascii=False), encoding="utf-8")
    return target


def test_real_quiz_data_compiles() -> None:
    bundle = read_and_compile_quiz(QUIZ_DATA_PATH)
    assert bundle["meta"]["question_count"] == 10
    assert len(bundle["meta"]["dataset_sha256"]) == 64
    assert set(bundle["meta"]["category_totals"]) == {
        "notice",
        "copyleft",
        "risk",
        "community",
    }
    assert [question["case_no"] for question in bundle["questions"]] == list(
        range(1, 11)
    )


def test_duplicate_question_id_is_rejected(tmp_path: Path) -> None:
    payload = deepcopy(_payload())
    payload["questions"][1]["id"] = payload["questions"][0]["id"]
    with pytest.raises(QuizDataError, match="중복된 문제 id"):
        read_and_compile_quiz(_write_payload(tmp_path, payload))


def test_question_id_must_be_a_nonempty_string(tmp_path: Path) -> None:
    payload = deepcopy(_payload())
    payload["questions"][0]["id"] = 101
    with pytest.raises(QuizDataError, match="비어 있지 않은 문자열"):
        read_and_compile_quiz(_write_payload(tmp_path, payload))


def test_answer_must_exist_in_options(tmp_path: Path) -> None:
    payload = deepcopy(_payload())
    payload["questions"][0]["answer"] = "존재하지 않는 판단"
    with pytest.raises(QuizDataError, match="정답이 선택지에 없습니다"):
        read_and_compile_quiz(_write_payload(tmp_path, payload))


def test_source_url_must_use_https(tmp_path: Path) -> None:
    payload = deepcopy(_payload())
    payload["questions"][0]["source_url"] = "http://example.com"
    with pytest.raises(QuizDataError, match="HTTPS"):
        read_and_compile_quiz(_write_payload(tmp_path, payload))


def test_streamlit_cache_reuses_compiled_bundle(monkeypatch: pytest.MonkeyPatch) -> None:
    real_compiler = data_loader.read_and_compile_quiz
    compiler_calls = 0

    def counting_compiler(path: Path) -> dict:
        nonlocal compiler_calls
        compiler_calls += 1
        return real_compiler(path)

    monkeypatch.setattr(data_loader, "read_and_compile_quiz", counting_compiler)
    load_quiz_bundle.clear()
    first = load_quiz(QUIZ_DATA_PATH)
    second = load_quiz(QUIZ_DATA_PATH)
    assert compiler_calls == 1
    assert first["meta"]["compiled_at_utc"] == second["meta"]["compiled_at_utc"]
    assert first["meta"]["dataset_sha256"] == second["meta"]["dataset_sha256"]


def test_file_change_invalidates_cache(tmp_path: Path) -> None:
    payload = deepcopy(_payload())
    target = _write_payload(tmp_path, payload)
    load_quiz_bundle.clear()
    first = load_quiz(target)

    payload["title"] = "수정된 사건 기록"
    target.write_text(json.dumps(payload, ensure_ascii=False), encoding="utf-8")
    current_ns = target.stat().st_mtime_ns
    os.utime(target, ns=(current_ns + 10_000_000, current_ns + 10_000_000))
    second = load_quiz(target)

    assert first["meta"]["dataset_sha256"] != second["meta"]["dataset_sha256"]
