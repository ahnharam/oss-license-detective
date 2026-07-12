"""Streamlit entry point for the OSS License Detective assignment."""

from __future__ import annotations

import html
import time
from typing import Any

import streamlit as st

from src.auth import authenticate, masked_username
from src.config import (
    APP_SUBTITLE,
    APP_TITLE,
    CATEGORY_ICONS,
    CATEGORY_LABELS,
    DEMO_PASSWORD_HINT,
    DEMO_USERNAME,
    QUIZ_DATA_PATH,
    STUDENT_ID,
    STUDENT_NAME,
)
from src.data_loader import QuizDataError, load_quiz, load_quiz_bundle
from src.quiz_engine import result_profile, score_answers, strongest_category


st.set_page_config(
    page_title=APP_TITLE,
    page_icon="🕵️",
    layout="wide",
    initial_sidebar_state="expanded",
)


CUSTOM_CSS = """
<style>
    :root {
        --ink: #0b132b;
        --panel: #14213d;
        --paper: #f8fafc;
        --evidence: #f4c95d;
        --rust: #e76f51;
        --mint: #57cc99;
        --muted: #a8b2c7;
    }
    [data-testid="stAppViewContainer"] {
        background:
            radial-gradient(circle at 85% 5%, rgba(244, 201, 93, .10), transparent 30%),
            linear-gradient(145deg, #08101f 0%, #0b132b 50%, #101b36 100%);
    }
    [data-testid="stHeader"] { background: transparent; }
    [data-testid="stSidebar"] {
        background: linear-gradient(180deg, #101a33 0%, #0a1224 100%);
        border-right: 1px solid rgba(244, 201, 93, .16);
    }
    .block-container { padding-top: 1.4rem; padding-bottom: 3rem; max-width: 1180px; }
    .identity-banner {
        display: flex;
        gap: 1rem;
        justify-content: space-between;
        align-items: center;
        padding: .85rem 1.1rem;
        margin-bottom: 1rem;
        border: 1px solid rgba(244, 201, 93, .55);
        border-left: 6px solid var(--evidence);
        border-radius: 12px;
        background: rgba(20, 33, 61, .88);
        box-shadow: 0 12px 36px rgba(0, 0, 0, .18);
    }
    .identity-label {
        color: var(--evidence);
        font-size: .75rem;
        font-weight: 800;
        letter-spacing: .13em;
        text-transform: uppercase;
    }
    .identity-value { color: var(--paper); font-size: 1.05rem; font-weight: 750; }
    .hero {
        position: relative;
        overflow: hidden;
        padding: clamp(1.6rem, 4vw, 3.5rem);
        border: 1px solid rgba(248, 250, 252, .10);
        border-radius: 22px;
        background: linear-gradient(135deg, rgba(20, 33, 61, .98), rgba(11, 19, 43, .92));
        box-shadow: 0 28px 80px rgba(0, 0, 0, .26);
    }
    .hero::after {
        content: "CASE FILE 2026";
        position: absolute;
        right: -1.5rem;
        bottom: 1.2rem;
        color: rgba(244, 201, 93, .06);
        font-size: clamp(2.5rem, 8vw, 6.2rem);
        font-weight: 900;
        transform: rotate(-7deg);
        white-space: nowrap;
    }
    .eyebrow { color: var(--evidence); font-weight: 800; letter-spacing: .12em; font-size: .8rem; }
    .hero h1 { color: var(--paper); font-size: clamp(2.1rem, 4.5vw, 3.65rem); line-height: 1.08; margin: .55rem 0 .8rem; word-break: keep-all; }
    .hero p { color: #cbd5e1; max-width: 680px; font-size: 1.05rem; line-height: 1.75; word-break: keep-all; }
    .case-card, .evidence-card, .result-card {
        height: 100%;
        padding: 1.15rem 1.2rem;
        border: 1px solid rgba(248, 250, 252, .11);
        border-radius: 15px;
        background: rgba(20, 33, 61, .72);
    }
    .case-card:hover { border-color: rgba(244, 201, 93, .45); transform: translateY(-2px); transition: .18s ease; }
    .case-number { color: var(--evidence); font-size: .75rem; font-weight: 800; letter-spacing: .1em; }
    .case-card h4, .evidence-card h4 { color: var(--paper); margin: .45rem 0 .6rem; }
    .case-card p, .evidence-card p { color: #cbd5e1; font-size: .9rem; line-height: 1.55; }
    .license-pill {
        display: inline-block;
        padding: .22rem .58rem;
        margin-top: .4rem;
        border-radius: 999px;
        background: rgba(244, 201, 93, .12);
        color: var(--evidence);
        font-size: .75rem;
        font-weight: 750;
    }
    .dossier {
        padding: 1.25rem 1.4rem;
        margin: .7rem 0 1rem;
        border: 1px solid rgba(244, 201, 93, .22);
        border-radius: 16px;
        background: linear-gradient(145deg, rgba(20, 33, 61, .94), rgba(18, 29, 53, .92));
    }
    .dossier h2 { margin: .3rem 0 .7rem; word-break: keep-all; }
    .dossier p { color: #dbe4f0; line-height: 1.72; word-break: keep-all; }
    .rank-badge {
        width: 82px;
        height: 82px;
        display: grid;
        place-items: center;
        border: 3px solid var(--evidence);
        border-radius: 50%;
        color: var(--evidence);
        font-size: 2.2rem;
        font-weight: 900;
        box-shadow: 0 0 0 8px rgba(244, 201, 93, .08);
    }
    .small-muted { color: var(--muted); font-size: .82rem; }
    .status-line { color: #dbe4f0; font-size: .92rem; }
    hr { border-color: rgba(248, 250, 252, .10) !important; }
    @media (max-width: 700px) {
        .identity-banner { align-items: flex-start; flex-direction: column; gap: .45rem; }
        .hero { padding: 1.5rem; }
        .hero::after { display: none; }
    }
</style>
"""


def initialize_state() -> None:
    defaults: dict[str, Any] = {
        "authenticated": False,
        "username": "",
        "login_attempts": 0,
        "navigation": "수사 브리핑",
        "question_index": 0,
        "answers": {},
        "confidence": {},
        "feedback_visible": False,
        "quiz_attempt": 1,
        "cache_probe": None,
    }
    for key, value in defaults.items():
        if key not in st.session_state:
            st.session_state[key] = value


def render_identity_banner() -> None:
    st.markdown(
        f"""
        <div class="identity-banner" aria-label="제출자 정보">
            <div>
                <div class="identity-label">Student ID · 학번</div>
                <div class="identity-value">{html.escape(STUDENT_ID)}</div>
            </div>
            <div>
                <div class="identity-label">Investigator · 제출자</div>
                <div class="identity-value">{html.escape(STUDENT_NAME)}</div>
            </div>
            <div>
                <div class="identity-label">Assignment</div>
                <div class="identity-value">Streamlit 중간고사 대체 과제</div>
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )


def set_navigation(target: str) -> None:
    st.session_state.navigation = target


def advance_case() -> None:
    st.session_state.question_index += 1
    st.session_state.feedback_visible = False


def finish_quiz() -> None:
    st.session_state.feedback_visible = False
    st.session_state.navigation = "최종 보고서"


def reset_quiz() -> None:
    st.session_state.question_index = 0
    st.session_state.answers = {}
    st.session_state.confidence = {}
    st.session_state.feedback_visible = False
    st.session_state.quiz_attempt += 1
    st.session_state.navigation = "현장 수사"


def reconcile_quiz_state(bundle: dict[str, Any]) -> None:
    """Discard stale session answers when the cached quiz dataset changes."""

    valid_options = {
        question["id"]: set(question["options"]) for question in bundle["questions"]
    }
    clean_answers = {
        question_id: answer
        for question_id, answer in st.session_state.answers.items()
        if question_id in valid_options and answer in valid_options[question_id]
    }
    clean_confidence = {
        question_id: confidence
        for question_id, confidence in st.session_state.confidence.items()
        if question_id in clean_answers and confidence in {"낮음", "보통", "높음"}
    }

    if clean_answers != st.session_state.answers:
        st.session_state.answers = clean_answers
        st.session_state.feedback_visible = False
    if clean_confidence != st.session_state.confidence:
        st.session_state.confidence = clean_confidence

    st.session_state.question_index = min(
        st.session_state.question_index,
        max(len(bundle["questions"]) - 1, 0),
    )
    st.session_state.quiz_data_fingerprint = bundle["meta"]["dataset_sha256"]


def logout() -> None:
    for key in list(st.session_state.keys()):
        del st.session_state[key]


def render_login() -> None:
    left, right = st.columns([1.35, 1], gap="large")
    with left:
        st.markdown(
            f"""
            <section class="hero">
                <div class="eyebrow">INTERACTIVE CASEBOOK · OSS LICENSES</div>
                <h1>{APP_TITLE}</h1>
                <p>{APP_SUBTITLE}. 허용적 라이선스부터 네트워크 카피레프트까지,
                실제 개발팀에서 마주칠 법한 단서를 읽고 출시 판단을 내려 보세요.</p>
            </section>
            """,
            unsafe_allow_html=True,
        )
        st.caption("교육용 시뮬레이션이며 실제 사안에 대한 법률 자문이 아닙니다.")

    with right:
        st.subheader("🔐 탐정 배지 인증")
        st.write("사건 기록에 접근하려면 데모 계정으로 로그인하세요.")
        with st.form("login_form", clear_on_submit=False):
            username = st.text_input(
                "배지 ID",
                placeholder="아이디를 입력하세요",
                autocomplete="username",
            )
            password = st.text_input(
                "접근 암호",
                type="password",
                placeholder="비밀번호를 입력하세요",
                autocomplete="current-password",
            )
            submitted = st.form_submit_button(
                "배지 확인 후 입장",
                type="primary",
                use_container_width=True,
            )

        if submitted:
            if authenticate(username, password):
                st.session_state.authenticated = True
                st.session_state.username = masked_username(username)
                st.session_state.login_attempts = 0
                st.session_state.navigation = "수사 브리핑"
                st.success("인증에 성공했습니다. 수사본부로 이동합니다.")
                st.rerun()
            else:
                st.session_state.login_attempts += 1
                st.error(
                    f"인증에 실패했습니다. 아이디와 암호를 다시 확인하세요. "
                    f"(실패 {st.session_state.login_attempts}회)"
                )

        with st.expander("채점용 데모 계정 확인"):
            st.code(
                f"아이디: {DEMO_USERNAME}\n비밀번호: {DEMO_PASSWORD_HINT}",
                language="text",
            )
            st.caption("이 로그인은 세션 상태와 해시 비교를 보여 주는 수업용 구현입니다.")


def render_sidebar(bundle: dict[str, Any]) -> None:
    with st.sidebar:
        st.markdown("### 🕵️ 수사본부")
        st.success(f"**{st.session_state.username}** 배지 · 로그인 상태")
        st.radio(
            "수사 메뉴",
            ["수사 브리핑", "사건 기록실", "현장 수사", "캐시 감식실", "최종 보고서"],
            key="navigation",
        )
        st.divider()
        meta = bundle["meta"]
        st.caption("데이터 감식 상태")
        st.markdown(
            f"<div class='status-line'>사건 <b>{meta['question_count']}</b>건 · "
            f"지문 <code>{meta['dataset_sha256'][:10]}</code></div>",
            unsafe_allow_html=True,
        )
        st.caption(f"캐시 생성 시각 · {meta['compiled_at_utc']}")
        st.divider()
        st.button("로그아웃", on_click=logout, use_container_width=True)


def render_briefing(bundle: dict[str, Any]) -> None:
    st.markdown(
        f"""
        <section class="hero">
            <div class="eyebrow">WELCOME TO THE LICENSE BUREAU</div>
            <h1>코드 사용 전,<br>단서를 확인하라.</h1>
            <p>{len(bundle['questions'])}개의 사건 파일을 통해 고지 의무, 소스 공개,
            라이선스 경계와 커뮤니티 존중을 판단합니다. 정답 수뿐 아니라 어떤 분야의
            단서에 강한지도 최종 보고서에서 분석합니다.</p>
        </section>
        """,
        unsafe_allow_html=True,
    )
    st.write("")
    metric_cols = st.columns(4)
    metrics = [
        ("사건 파일", f"{len(bundle['questions'])}건"),
        ("수사 분야", f"{len(bundle['meta']['category_totals'])}개"),
        ("예상 시간", "7–10분"),
        ("합격 단서", "70점 이상"),
    ]
    for column, (label, value) in zip(metric_cols, metrics, strict=True):
        column.metric(label, value)

    st.subheader("수사 절차")
    steps = st.columns(4)
    step_data = [
        ("01", "배지 인증", "해시 비교로 성공·실패와 로그인 상태를 구분합니다."),
        ("02", "사건 판독", "배포 맥락과 라이선스 단서를 함께 읽습니다."),
        ("03", "판단 제출", "선택과 확신도를 기록하고 현장 노트를 확인합니다."),
        ("04", "보고서", "점수·분야별 강점·오답 단서를 종합합니다."),
    ]
    for column, (number, title, description) in zip(steps, step_data, strict=True):
        with column:
            st.markdown(
                f"<div class='evidence-card'><div class='case-number'>STEP {number}</div>"
                f"<h4>{title}</h4><p>{description}</p></div>",
                unsafe_allow_html=True,
            )

    st.write("")
    completed = len(st.session_state.answers)
    if completed:
        st.info(f"저장된 수사 기록이 {completed}/{len(bundle['questions'])}건 있습니다.")
        st.button(
            "이어서 수사하기",
            type="primary",
            on_click=set_navigation,
            args=("현장 수사",),
        )
    else:
        st.button(
            "첫 사건 수사 시작",
            type="primary",
            on_click=set_navigation,
            args=("현장 수사",),
        )


def render_archive(bundle: dict[str, Any]) -> None:
    st.title("📚 사건 기록실")
    st.write("문제를 풀기 전에 주요 라이선스의 신호와 확인 지점을 살펴보세요.")
    st.warning(bundle["disclaimer"], icon="⚖️")

    cards = bundle["license_cards"]
    for start in range(0, len(cards), 3):
        columns = st.columns(3)
        for column, card in zip(columns, cards[start : start + 3], strict=False):
            with column:
                st.markdown(
                    f"""
                    <div class="case-card">
                        <div class="case-number">{html.escape(card['family'])}</div>
                        <h4>{html.escape(card['name'])}</h4>
                        <p>{html.escape(card['signal'])}</p>
                        <div class="license-pill">CHECK</div>
                        <p>{html.escape(card['checkpoint'])}</p>
                    </div>
                    """,
                    unsafe_allow_html=True,
                )
        st.write("")

    st.subheader("사건 분야")
    category_cols = st.columns(4)
    for column, (key, label) in zip(
        category_cols, CATEGORY_LABELS.items(), strict=True
    ):
        column.info(f"{CATEGORY_ICONS[key]} **{label}**\n\n{bundle['meta']['category_totals'].get(key, 0)}개 사건")


def render_quiz(bundle: dict[str, Any]) -> None:
    questions = bundle["questions"]
    total = len(questions)
    index = min(st.session_state.question_index, total - 1)
    st.session_state.question_index = index
    question = questions[index]
    question_id = question["id"]

    st.caption(f"현장 수사 · 사건 {index + 1}/{total} ({round((index + 1) / total * 100)}%)")
    st.progress((index + 1) / total)
    st.markdown(
        f"""
        <section class="dossier">
            <div class="case-number">CASE {question['case_no']:02d} · {html.escape(question['difficulty'])}</div>
            <h2>{html.escape(question['title'])}</h2>
            <span class="license-pill">{html.escape(question['license'])}</span>
            <p>{html.escape(question['scenario'])}</p>
        </section>
        """,
        unsafe_allow_html=True,
    )

    widget_key = f"answer_{st.session_state.quiz_attempt}_{question_id}"
    previous_answer = st.session_state.answers.get(question_id)
    default_index = (
        question["options"].index(previous_answer)
        if previous_answer in question["options"]
        else None
    )
    selected = st.radio(
        "현장 판단을 선택하세요",
        question["options"],
        index=default_index,
        key=widget_key,
        disabled=st.session_state.feedback_visible,
    )
    confidence = st.select_slider(
        "이 판단에 대한 확신도",
        options=["낮음", "보통", "높음"],
        value=st.session_state.confidence.get(question_id, "보통"),
        key=f"confidence_{st.session_state.quiz_attempt}_{question_id}",
        disabled=st.session_state.feedback_visible,
    )

    if not st.session_state.feedback_visible:
        if st.button("판단 제출", type="primary", use_container_width=True):
            if selected is None:
                st.warning("판단을 하나 선택해야 사건 기록을 제출할 수 있습니다.")
            else:
                st.session_state.answers[question_id] = selected
                st.session_state.confidence[question_id] = confidence
                st.session_state.feedback_visible = True
                st.rerun()
        st.caption("제출 후 정답과 현장 노트가 공개됩니다. 답변은 세션에 보존됩니다.")
        return

    selected_answer = st.session_state.answers[question_id]
    is_correct = selected_answer == question["answer"]
    if is_correct:
        st.success("✅ 사건 해결 · 핵심 단서를 정확히 찾았습니다.")
    else:
        st.error("❌ 재검토 필요 · 놓친 라이선스 단서가 있습니다.")
        st.markdown(f"**권장 판단:** {question['answer']}")
    st.info(f"**감식 결과**  \n{question['explanation']}", icon="🔎")
    st.caption(f"현장 노트 · {question['field_note']}")
    st.link_button(
        f"공식 근거 확인 · {question['source_label']}",
        question["source_url"],
        use_container_width=True,
    )

    if index == total - 1:
        st.button(
            "최종 감식 보고서 작성",
            type="primary",
            on_click=finish_quiz,
            use_container_width=True,
        )
    else:
        st.button(
            "다음 사건으로 이동",
            type="primary",
            on_click=advance_case,
            use_container_width=True,
        )


def render_cache_lab(bundle: dict[str, Any]) -> None:
    st.title("🧪 캐시 감식실")
    st.write(
        "Streamlit은 위젯을 조작할 때마다 스크립트를 다시 실행합니다. 이 앱은 JSON 읽기, "
        "스키마 검증, 라이선스·분야 색인 생성을 `st.cache_data`로 저장해 동일 작업의 반복을 막습니다."
    )
    st.code(
        '@st.cache_data(show_spinner="사건 기록을 분류하고 있습니다…")\n'
        "def load_quiz_bundle(path_string, modified_time_ns): ...",
        language="python",
    )

    meta = bundle["meta"]
    col1, col2, col3 = st.columns(3)
    col1.metric("검증된 사건", f"{meta['question_count']}건")
    col2.metric("데이터 지문", meta["dataset_sha256"][:12])
    col3.metric("캐시 생성 시각", meta["compiled_at_utc"].split("T")[-1])

    st.info(
        "다른 메뉴를 눌렀다 돌아와도 생성 시각과 지문이 그대로면 캐시가 재사용된 것입니다. "
        "JSON 파일의 수정 시각은 캐시 키에 포함되어 데이터가 바뀌면 자동 무효화됩니다.",
        icon="💡",
    )

    left, right = st.columns(2)
    if left.button("캐시 적중 속도 측정", use_container_width=True):
        started = time.perf_counter()
        probe = load_quiz(QUIZ_DATA_PATH)
        elapsed_ms = (time.perf_counter() - started) * 1000
        st.session_state.cache_probe = {
            "mode": "HIT",
            "elapsed_ms": elapsed_ms,
            "compiled_at": probe["meta"]["compiled_at_utc"],
        }

    if right.button("캐시 비우고 재생성", use_container_width=True):
        load_quiz_bundle.clear()
        started = time.perf_counter()
        probe = load_quiz(QUIZ_DATA_PATH)
        elapsed_ms = (time.perf_counter() - started) * 1000
        st.session_state.cache_probe = {
            "mode": "MISS → REBUILT",
            "elapsed_ms": elapsed_ms,
            "compiled_at": probe["meta"]["compiled_at_utc"],
        }
        st.rerun()

    if st.session_state.cache_probe:
        probe = st.session_state.cache_probe
        st.success(
            f"{probe['mode']} · {probe['elapsed_ms']:.3f} ms · "
            f"생성 시각 {probe['compiled_at']}"
        )


def render_results(bundle: dict[str, Any]) -> None:
    questions = bundle["questions"]
    current_ids = {question["id"] for question in questions}
    answered = len(current_ids.intersection(st.session_state.answers))
    if answered < len(questions):
        st.title("📄 최종 보고서")
        st.warning(
            f"아직 {len(questions) - answered}건의 사건이 남아 있습니다. "
            "모든 판단을 제출하면 보고서가 완성됩니다."
        )
        st.button(
            "현장 수사로 돌아가기",
            type="primary",
            on_click=set_navigation,
            args=("현장 수사",),
        )
        return

    result = score_answers(questions, st.session_state.answers)
    profile = result_profile(result["percent"])
    strongest = strongest_category(result["category_percent"])

    st.title("📄 최종 감식 보고서")
    left, right = st.columns([1, 4], gap="large")
    with left:
        st.markdown(
            f"<div class='rank-badge'>{profile['badge']}</div>",
            unsafe_allow_html=True,
        )
    with right:
        st.markdown(f"## {profile['title']}")
        st.write(profile["message"])
        st.caption(profile["next_step"])

    score_cols = st.columns(3)
    score_cols[0].metric("최종 점수", f"{result['percent']}점")
    score_cols[1].metric("해결 사건", f"{result['correct']}/{result['total']}")
    score_cols[2].metric(
        "강점 분야",
        CATEGORY_LABELS.get(strongest, "분석 중") if strongest else "분석 중",
    )
    st.progress(result["percent"] / 100)

    st.subheader("분야별 수사 역량")
    category_cols = st.columns(4)
    for column, category in zip(
        category_cols, CATEGORY_LABELS.keys(), strict=True
    ):
        value = result["category_percent"].get(category, 0)
        with column:
            st.markdown(f"**{CATEGORY_ICONS[category]} {CATEGORY_LABELS[category]}**")
            st.progress(value / 100)
            st.caption(f"{value}점")

    high_confidence_misses = 0
    low_confidence_hits = 0
    for question in questions:
        question_id = question["id"]
        correct = st.session_state.answers.get(question_id) == question["answer"]
        confidence = st.session_state.confidence.get(question_id, "보통")
        high_confidence_misses += int((not correct) and confidence == "높음")
        low_confidence_hits += int(correct and confidence == "낮음")

    st.subheader("확신도 단서")
    insight_cols = st.columns(2)
    insight_cols[0].metric("과신 단서", f"{high_confidence_misses}건", help="높은 확신으로 제출했지만 틀린 사건")
    insight_cols[1].metric("숨은 실력", f"{low_confidence_hits}건", help="낮은 확신으로 제출했지만 맞힌 사건")

    st.subheader("사건별 감식 기록")
    for row in result["review"]:
        icon = "✅" if row["correct"] else "❌"
        with st.expander(f"{icon} CASE {row['case_no']:02d} · {row['title']}"):
            st.markdown(f"**내 판단:** {row['selected']}")
            if not row["correct"]:
                st.markdown(f"**권장 판단:** {row['answer']}")
            st.write(row["explanation"])
            st.link_button(
                f"공식 근거 · {row['source_label']}",
                row["source_url"],
            )

    st.warning("본 결과는 학습용이며 실제 법률 판단은 라이선스 원문과 전문가 검토가 필요합니다.")
    st.button("새로운 수사 시작", on_click=reset_quiz, use_container_width=True)


def render_footer() -> None:
    st.divider()
    st.caption(
        f"{APP_TITLE} · {STUDENT_ID} {STUDENT_NAME} · "
        "Python + Streamlit · Educational use only"
    )


st.markdown(CUSTOM_CSS, unsafe_allow_html=True)
initialize_state()
render_identity_banner()

try:
    quiz_bundle = load_quiz(QUIZ_DATA_PATH)
except QuizDataError as error:
    st.error(f"사건 기록을 불러오지 못했습니다: {error}")
    st.stop()

reconcile_quiz_state(quiz_bundle)

if not st.session_state.authenticated:
    render_login()
    render_footer()
    st.stop()

render_sidebar(quiz_bundle)

current_view = st.session_state.navigation
if current_view == "수사 브리핑":
    render_briefing(quiz_bundle)
elif current_view == "사건 기록실":
    render_archive(quiz_bundle)
elif current_view == "현장 수사":
    render_quiz(quiz_bundle)
elif current_view == "캐시 감식실":
    render_cache_lab(quiz_bundle)
elif current_view == "최종 보고서":
    render_results(quiz_bundle)

render_footer()
