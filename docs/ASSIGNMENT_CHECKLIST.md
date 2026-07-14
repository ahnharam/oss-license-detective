# 노션 과제 요구사항 대응표

원문: [중간고사 대체 과제 - Streamlit](https://kdpark.notion.site/Streamlit-2fa6afd87d3a80d38551cf616beb75d3)

| 요구사항 | 구현 위치 | 확인 방법 |
|---|---|---|
| 첫 화면에 학번·이름 | `app.py`의 `render_identity_banner()` | 로그인 전 화면 최상단에서 `2023612016 안하람` 확인 |
| 사용자 입력 로그인 | `app.py`의 `render_login()` | 아이디·비밀번호 입력 폼 확인 |
| 로그인 성공/실패 처리 | `src/auth.py`, `render_login()` | 틀린 계정은 실패 횟수, 데모 계정은 성공 후 메뉴 표시 |
| 로그인 상태 구분 | `st.session_state.authenticated` | 로그인 전 폼 / 로그인 후 사이드바 배지·로그아웃 확인 |
| Streamlit 캐싱 | `src/data_loader.py` | `@st.cache_data`와 캐시 감식실의 생성 시각·지문 확인 |
| 의미 있는 캐시 대상 | JSON 파싱·검증·체크섬·색인 | 위젯 rerun 시 동일한 데이터 처리 결과 재사용 |
| 문제 제시 | `render_quiz()` | 사건 시나리오와 네 선택지 표시 |
| 사용자 응답 | `st.radio`, `st.select_slider` | 판단과 확신도 제출 |
| 정답/결과 계산 | `src/quiz_engine.py` | 문제별 정오답과 100점 만점 계산 |
| 최종 결과 | `render_results()` | 등급, 분야별 점수, 확신도 분석, 오답 기록 표시 |
| 개인별 특색 | `data/quiz.json`, 맞춤 CSS | 라이선스 탐정 콘셉트, 10개 직접 구성 사건, 증거 보드 UI |
| Python `.gitignore` | `.gitignore` | 가상환경, 캐시, IDE, OS 파일 제외 |
| 적절한 의존성 | `requirements.txt` | 실행에 필요한 Streamlit만 고정 버전으로 포함 |
| 명확한 실행 파일 | `app.py` | `streamlit run app.py` |
| GitHub 공개 저장소 | 저장소 설정 | `ahnharam/oss-license-detective` 공개 접근 확인 |
| 로컬 실행 | README 빠른 실행 | 새 가상환경에서 설치·실행 확인 |
| 설명 포함 데모 | `docs/DEMO_SCRIPT.md` | [YouTube 일부 공개 영상](https://youtu.be/wt5jfglwSH0)에서 확인 |

## 제출 직전 수동 확인

- [x] GitHub Actions 테스트가 통과했는가?
- [x] 저장소가 Public 상태인가?
- [x] 앱 첫 화면에서 학번과 이름이 잘 보이는가?
- [x] 잘못된 계정과 올바른 계정을 모두 시연했는가?
- [x] 캐시 적중과 초기화 후 생성 시각 변화를 시연했는가?
- [x] 최소 한 문제의 풀이와 최종 보고서를 시연했는가?
- [x] 영상에 음성·자막·화면 텍스트 중 하나의 설명이 포함됐는가?
- [x] YouTube 영상을 일부 공개(Unlisted)로 올렸는가?
- [ ] GitHub 주소와 YouTube 주소를 KLAS에 제출했는가? — 사용자 제출 대기
- [x] 영상을 2026-07-20까지 유지할 수 있는가? — 일부 공개 상태로 유지 예정
