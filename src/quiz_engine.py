"""Pure quiz scoring and result-profile logic."""

from __future__ import annotations

from collections import defaultdict
from typing import Any, Mapping


def score_answers(
    questions: list[dict[str, Any]], answers: Mapping[str, str]
) -> dict[str, Any]:
    """Score answers and return totals, per-category results, and review rows."""

    correct_count = 0
    category_correct: dict[str, int] = defaultdict(int)
    category_total: dict[str, int] = defaultdict(int)
    review: list[dict[str, Any]] = []

    for question in questions:
        question_id = str(question["id"])
        selected = answers.get(question_id)
        correct = selected == question["answer"]
        category = str(question["category"])

        category_total[category] += 1
        if correct:
            correct_count += 1
            category_correct[category] += 1

        review.append(
            {
                "case_no": question["case_no"],
                "title": question["title"],
                "selected": selected,
                "answer": question["answer"],
                "correct": correct,
                "explanation": question["explanation"],
                "source_label": question["source_label"],
                "source_url": question["source_url"],
            }
        )

    total = len(questions)
    percent = round((correct_count / total) * 100) if total else 0
    category_percent = {
        category: round((category_correct[category] / count) * 100)
        for category, count in category_total.items()
    }

    return {
        "correct": correct_count,
        "total": total,
        "percent": percent,
        "category_correct": dict(category_correct),
        "category_total": dict(category_total),
        "category_percent": category_percent,
        "review": review,
    }


def result_profile(percent: int) -> dict[str, str]:
    """Map a final percentage to a themed investigator profile."""

    if percent >= 90:
        return {
            "badge": "S",
            "title": "라이선스 아키텍트",
            "message": "복잡한 배포 시나리오에서도 의무와 위험을 함께 설계할 수 있습니다.",
            "next_step": "실제 프로젝트의 SBOM과 NOTICE 파일을 검토해 보세요.",
        }
    if percent >= 70:
        return {
            "badge": "A",
            "title": "컴플라이언스 탐정",
            "message": "핵심 단서를 안정적으로 찾아내며 대부분의 사건을 해결했습니다.",
            "next_step": "네트워크 카피레프트와 결합 저작물 판단을 더 연습해 보세요.",
        }
    if percent >= 50:
        return {
            "badge": "B",
            "title": "수습 조사관",
            "message": "기본 원칙은 이해했지만 배포 방식에 따른 차이를 더 살펴봐야 합니다.",
            "next_step": "오답 사건의 현장 노트를 읽고 한 번 더 도전해 보세요.",
        }
    return {
        "badge": "C",
        "title": "증거 보강 필요",
        "message": "라이선스 이름보다 실제 의무와 배포 맥락을 먼저 확인할 때입니다.",
        "next_step": "사건 기록실의 라이선스 카드를 먼저 살펴본 뒤 재수사해 보세요.",
    }


def strongest_category(category_percent: Mapping[str, int]) -> str | None:
    """Return the strongest category, using key order as a stable tie-breaker."""

    if not category_percent:
        return None
    return max(category_percent, key=lambda key: category_percent[key])
