"""Application-wide constants.

The student identity is intentionally visible because the assignment rubric
requires it on the first screen. The demo password is stored only as a SHA-256
digest; this is a classroom login demonstration, not production authentication.
"""

from pathlib import Path


APP_TITLE = "오픈소스 라이선스 탐정단"
APP_SUBTITLE = "10개의 사건으로 익히는 오픈소스 라이선스 의사결정"
STUDENT_ID = "2023612016"
STUDENT_NAME = "안하람"

DEMO_USERNAME = "detective"
DEMO_PASSWORD_HINT = "license2026"
DEMO_PASSWORD_SHA256 = (
    "74720e6449e57e6359773d527343824f239431d49bf674ebb84d66de0e00d04c"
)

PROJECT_ROOT = Path(__file__).resolve().parents[1]
QUIZ_DATA_PATH = PROJECT_ROOT / "data" / "quiz.json"

CATEGORY_LABELS = {
    "notice": "고지·귀속",
    "copyleft": "소스 공개 판단",
    "risk": "리스크 감지",
    "community": "커뮤니티 존중",
}

CATEGORY_ICONS = {
    "notice": "📜",
    "copyleft": "🔄",
    "risk": "🛡️",
    "community": "🤝",
}

