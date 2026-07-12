"""Cached quiz-data loading and validation.

Streamlit reruns the script after every interaction. Reading, validating, and
indexing the JSON on every rerun would repeat identical work, so the compiled
bundle is cached. The file modification time is part of the cache key, which
means editing the JSON invalidates stale data automatically.
"""

from __future__ import annotations

import hashlib
import json
from datetime import datetime, timezone
from pathlib import Path
from typing import Any
from urllib.parse import urlparse

import streamlit as st


REQUIRED_QUESTION_FIELDS = {
    "id",
    "case_no",
    "title",
    "scenario",
    "license",
    "category",
    "difficulty",
    "options",
    "answer",
    "explanation",
    "field_note",
    "source_label",
    "source_url",
}


class QuizDataError(ValueError):
    """Raised when quiz data cannot be safely used by the application."""


def read_and_compile_quiz(path: Path) -> dict[str, Any]:
    """Read, validate, and compile the quiz JSON into app-ready structures."""

    try:
        raw_bytes = path.read_bytes()
    except FileNotFoundError as exc:
        raise QuizDataError(f"퀴즈 데이터 파일을 찾을 수 없습니다: {path}") from exc

    try:
        payload = json.loads(raw_bytes.decode("utf-8"))
    except (UnicodeDecodeError, json.JSONDecodeError) as exc:
        raise QuizDataError("퀴즈 JSON 형식이 올바르지 않습니다.") from exc

    questions = payload.get("questions")
    if not isinstance(questions, list) or not questions:
        raise QuizDataError("questions에는 한 개 이상의 문제가 필요합니다.")

    seen_ids: set[str] = set()
    license_index: dict[str, list[str]] = {}
    category_totals: dict[str, int] = {}

    for position, question in enumerate(questions, start=1):
        if not isinstance(question, dict):
            raise QuizDataError(f"{position}번 문제는 객체 형식이어야 합니다.")

        missing = REQUIRED_QUESTION_FIELDS - question.keys()
        if missing:
            raise QuizDataError(
                f"{position}번 문제에 필수 항목이 없습니다: {', '.join(sorted(missing))}"
            )

        if not isinstance(question["id"], str) or not question["id"].strip():
            raise QuizDataError(f"{position}번 문제의 id는 비어 있지 않은 문자열이어야 합니다.")
        question_id = question["id"].strip()
        question["id"] = question_id
        if question_id in seen_ids:
            raise QuizDataError(f"중복된 문제 id입니다: {question_id}")
        seen_ids.add(question_id)

        options = question["options"]
        answer = question["answer"]
        if not isinstance(options, list) or len(options) < 2:
            raise QuizDataError(f"{question_id}에는 선택지가 두 개 이상 필요합니다.")
        if len(set(options)) != len(options):
            raise QuizDataError(f"{question_id}에 중복 선택지가 있습니다.")
        if answer not in options:
            raise QuizDataError(f"{question_id}의 정답이 선택지에 없습니다.")

        source_url = urlparse(str(question["source_url"]))
        if source_url.scheme != "https" or not source_url.netloc:
            raise QuizDataError(f"{question_id}의 공식 근거 URL은 HTTPS여야 합니다.")

        category = str(question["category"])
        category_totals[category] = category_totals.get(category, 0) + 1
        license_name = str(question["license"])
        license_index.setdefault(license_name, []).append(question_id)

    payload["questions"] = sorted(questions, key=lambda item: item["case_no"])
    payload["meta"] = {
        "question_count": len(questions),
        "dataset_sha256": hashlib.sha256(raw_bytes).hexdigest(),
        "compiled_at_utc": datetime.now(timezone.utc).isoformat(timespec="microseconds"),
        "category_totals": category_totals,
        "license_index": license_index,
    }
    return payload


@st.cache_data(show_spinner="사건 기록을 분류하고 있습니다…")
def load_quiz_bundle(path_string: str, modified_time_ns: int) -> dict[str, Any]:
    """Return a cached, validated quiz bundle.

    ``modified_time_ns`` is intentionally unused inside the body: it participates
    in Streamlit's cache key so a changed source file triggers recompilation.
    """

    del modified_time_ns
    return read_and_compile_quiz(Path(path_string))


def load_quiz(path: Path) -> dict[str, Any]:
    """Load a quiz using the file's current modification time as a cache key."""

    try:
        modified_time_ns = path.stat().st_mtime_ns
    except FileNotFoundError as exc:
        raise QuizDataError(f"퀴즈 데이터 파일을 찾을 수 없습니다: {path}") from exc
    return load_quiz_bundle(str(path), modified_time_ns)
