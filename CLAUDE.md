# CLAUDE.md — bakerydemo 현대화 하네스

Wagtail 예제 빵집 사이트를 유저 기능은 그대로 둔 채 2022년 판(Wagtail 2.16.3 · Django 4.0.10 · Python 3.10.22)에서
현행(Wagtail 8.1 · Django 6 · Python 3.12)으로 올린다. 기능을 테스트로 먼저 고정하고, 한 번에 올린다.

## 1. 먼저 읽을 것

| 문서 | 담는 것 | 상태 |
|---|---|---|
| [docs/CONTEXT.md](docs/CONTEXT.md) | 현황 · 문제 · 근본 원인 · 목표 · 완료 조건 C1–C4 · 보존 범위 · 열린 결정 D-n | 있음 |
| [docs/TEST_DESIGN.md](docs/TEST_DESIGN.md) | 테스트 원칙 · 도구 · Fixture/Factory/Parameterized 기준 · 매핑 · 하네스 검사 | 있음 |
| [docs/FEATURE_CHECKLIST.md](docs/FEATURE_CHECKLIST.md) | 기능 명세 44개(목적 · 사전 조건 · 입력 · 기대 결과 · 데이터 · 커버리지 케이스 · 예정 테스트 ID) · 연계 INT-n | 있음 |
| [docs/ROADMAP.md](docs/ROADMAP.md) | 5단계 작업 계획 · 단계 완료 조건 · 실패 처리 · 나눠 올리기 · REVIEW_LOG 양식 | 있음(아직 시작 전) |
| [docs/REVIEW_LOG.md](docs/REVIEW_LOG.md) | 단계별 리뷰 누적 기록(추가만) | 있음 |
| tests/feature_map.json | 기능–코드–테스트 매핑(기계용, tests는 `harness.py sync`가 만든다) | 있음 |

작업을 시작하면 이 표의 「있음」 문서를 먼저 읽고, 지금 몇 단계인지 ROADMAP · REVIEW_LOG로 확인한다.

## 2. 지키는 규칙

1. **테스트 · 기대값(`tests/golden/`) · 기능 명세를 통과시키려고 바꾸지 않는다.** 실패하면 코드에서 원인을 찾는다. 기대값이 틀렸다고 보이면 멈추고 근거와 함께 사람에게 묻는다.
2. **원본은 건드리지 않는다**: 원본 `.venv`, 원본 DB `bakerydemodb`. 새 판은 새 가상환경(`.venv-new`)에, DB는 복사본으로 작업한다. `bakerydemodb`는 git이 무시하므로 git으로 되돌릴 수 없다.
3. **범위 밖은 고치지 않는다**: 업그레이드와 무관한 리팩터링 · 포맷 · 린트 정리, 의심 동작(CONTEXT §2.2 Q-n) 수정은 하지 않는다. 발견하면 기록만 한다.
4. **확인하지 않은 것을 사실로 쓰지 않는다.** 판 번호 · 수 · 동작은 실행한 명령이나 `파일:줄`로 근거를 단다.
5. **단계 완료 조건을 채우기 전에는 다음 단계로 가지 않는다.** 단계를 마칠 때 전체 회귀를 돌리고 REVIEW_LOG에 기록한다.
6. 커밋 · 푸시 · 패키지 설치 · DB 복사본 교체는 단계 계획에 있는 것만 하고, 없는 것은 먼저 묻는다.

## 3. 명령 (Windows, 저장소 루트 `bakerydemo`에서)

| 하는 일 | 명령 |
|---|---|
| 원본 서버 | `.\.venv\Scripts\python.exe manage.py runserver 8040` → http://127.0.0.1:8040/ |
| 원본 판 목록 | `.\.venv\Scripts\python.exe -c "import importlib.metadata as m; [print(d.metadata['Name'], d.version) for d in m.distributions()]"` (이 venv에는 pip이 없다) |
| Django 셸 스크립트 | `.\.venv\Scripts\python.exe manage.py shell -c "exec(open('<파일>', encoding='utf-8').read())"` (PowerShell 파이프는 BOM이 붙어 실패한다) |
| 테스트 설치(새 venv) | `py -3.12 ..\setup\kituv.py pip install -p <venv> -r requirements/test.txt` |
| 매핑 검사 | `<venv>\Scripts\python.exe tools/harness.py check` (테스트를 고치면 먼저 `sync`) |
| 영향 분석 · 선별 실행 | `… tools/harness.py affected --base <ref>` · `… run --affected --base <ref>` |
| 전체 회귀 | `… tools/harness.py run --all` (무작위 순서, 약 1분) |
| golden 수집(원본 · 기준점 전에만) | `.venv\Scripts\python.exe tools/collect_golden.py` |

## 4. 공통 ID 컨벤션

### 4.1 형식

| 대상 | 형식 | 예 |
|---|---|---|
| 기능 | `F-{DOMAIN}-{NNN}` | `F-BREAD-002` |
| 테스트 | `T-{DOMAIN}-{NNN}-{TYPE}-{NNN}` — 앞 NNN은 주 기능 번호, 뒤 NNN은 그 기능 안의 순번 | `T-BREAD-002-FUNC-003` |
| 문제 · 완료 조건 · 결정 · 의심 동작 | `P-n` · `C-n` · `D-n` · `Q-n` (CONTEXT.md 안에서만 쓰는 문서 내 ID) | `D-2` |

- DOMAIN · TYPE은 대문자 영문, NNN은 0을 채운 세 자리 숫자. 정규식: `^F-[A-Z]+-\d{3}$`, `^T-[A-Z]+-\d{3}-(FUNC|INT|REG|UI)-\d{3}$`.
- ID는 저장소 안에서 고유하다. 파일 이동 · 함수 이름 변경 · 리팩터링에도 ID는 그대로다.
- 지운 ID는 `tests/feature_map.json`의 `retired`로 옮기고 **다시 쓰지 않는다.**
- 테스트는 검증하는 기능 ID를 마커로 적는다: `@pytest.mark.feature("F-…")`. 여러 기능이면 모두 적고 매핑에도 모두 적는다(다대다).
- 기능 · 테스트를 추가 · 변경 · 삭제하면 같은 커밋에서 FEATURE_CHECKLIST와 feature_map을 함께 고친다. 형식 · 중복 · 누락 · 끊어진 참조는 `harness.py check`가 잡는다.

### 4.2 용어 사전 — 여기 없는 DOMAIN · TYPE은 쓰지 않는다(추가는 사람 승인 후 이 표에)

| DOMAIN | 뜻 | 화면 · 대상 |
|---|---|---|
| NAV | 공통 탐색 | 상단 메뉴 · ☰ 모바일 메뉴 · 빵 부스러기 · 푸터 · 404 |
| HOME | 홈 | `/` |
| BREAD | 빵 | `/breads/` · 빵 상세 |
| LOC | 매장 | `/locations/` · 매장 상세 · 영업시간 |
| BLOG | 블로그 | `/blog/` · 글 · 태그 |
| GALLERY | 갤러리 | `/gallery/` |
| PAGE | 일반 페이지 | `/about/` 등 StandardPage |
| FORM | 문의 폼 | `/contact-us/` 제출 · 감사 화면 · 메일 |
| SEARCH | 검색 | `/search/` |
| SEO | 기계가 읽는 화면 정보 | `/sitemap.xml` |
| API | 외부 연동 API | `/api/v2/pages · images · documents` |
| DATA | 데이터 보존 | 테이블별 수 · 페이지 트리 · 미디어 |
| ADMIN | 편집자 화면 | `/admin/` (보존 범위는 CONTEXT D-1) |
| ENV | 실행 환경 | 설치된 판 · `manage.py check` |

| TYPE | 뜻 |
|---|---|
| FUNC | 기능 하나의 관측 가능한 동작 |
| INT | 여러 화면 · 기능에 걸친 연계와 데이터 정합성 |
| REG | 원본에서 수집한 기대값과의 비교(화면 · API · 데이터) |
| UI | 실제 브라우저에서만 보이는 동작(JS · 스크린샷) |

## 5. 설명 · 보고 체계

### 5.1 보고의 종류

| 종류 | 언제 | 형태 |
|---|---|---|
| 진행 | 오래 걸리는 작업 도중 | 한두 문장: 지금 무엇을 하는지, 다음에 무엇을 하는지 |
| 단계 보고 | 단계(ROADMAP)를 마칠 때 | 5.2 양식. 같은 내용을 REVIEW_LOG에 추가 |
| 막힘 보고 | 같은 실패를 두 번 고쳐도 남을 때, 규칙 2–6에 걸릴 때 | 무엇이 막혔나 · 시도한 것 · 근거(명령 · 출력) · 고를 수 있는 길과 추천 |
| 결정 요청 | 열린 결정(D-n)이나 기대값에 닿을 때 | 물음 한 줄 + 선택지 + 추천 + 고르면 달라지는 것 |

### 5.2 단계 보고 양식

```
## <단계 이름> — 결과: 완료 | 미완료 | 막힘
결론: 한두 문장.
한 일: 바꾼 것을 3–7줄로 (파일:줄)
테스트: 통과 N · 실패 N · 건너뜀 N · 미실행 N  (실행 명령, 선별/전체)
  실패·미실행: <테스트 ID> — 기대 / 실제 / 원인 가설 / 다음 조치
Diff: git diff --stat 요약, 변경 사유
기능 보존: 영향 기능 ID → 보존 확인 테스트 ID
잔여 위험: 남은 것과 이유
다음: 다음 단계 또는 사람이 정할 것
```

### 5.3 쓰는 법

- 결론을 먼저, 근거를 뒤에. 숫자는 실행 출력 그대로 옮기고 반올림하지 않는다.
- 사실의 확실성을 표시한다: **[확인]** 실행 · 코드로 확인 / **[교안]** 자료 기준, 재확인 안 함 / **[추정]** / **[미확인]** / **[버그의심]**.
- 근거는 `파일:줄`, 실행한 명령, 테스트 ID로 단다. 「잘 된다」 「문제없다」 같은 말만 쓰지 않는다.
- 실패 · 건너뜀 · 미실행을 숨기거나 통과에 합치지 않는다.
- 처음 나오는 전문 용어는 괄호로 풀어 쓴다. 예: 렌디션(이미지를 크기별로 만든 파생 파일).

## 6. MD 작성 체계

1. **한 사실은 한 문서에만.** §1 표의 「담는 것」이 그 사실의 원본이다. 다른 문서는 복사하지 않고 링크한다(예: ID 규칙은 이 파일 §4만).
2. **머리말 세 줄**: `> 목적:` 한 줄, `> 기준:` 커밋 · 날짜 · 데이터 출처, `> 상태:` 초안 | 확정 | 다음 단계.
3. **문체**: 한국어 평서문(「~다」), 문장은 짧게, 결론 먼저. 비교 · 목록은 표로, 흐름은 번호 목록이나 코드 블록 다이어그램으로.
4. **표기**: ID · 파일 · 명령 · 판 번호는 `백틱`. 판 번호와 수에는 출처 표시(5.3)를 단다. 날짜는 `YYYY-MM-DD`.
5. **파일 이름**: `docs/` 아래 대문자 스네이크(`FEATURE_CHECKLIST.md`). 문서는 늘리지 않고 §1 표의 파일에 넣는다. 새 문서가 필요하면 §1 표에 먼저 추가한다.
6. **갱신**: 코드 · 테스트가 바뀌면 같은 커밋에서 관련 문서를 고친다. `REVIEW_LOG.md`는 추가만 하고 지난 기록을 고치지 않는다(정정은 새 항목으로).
7. **기능 명세(FEATURE_CHECKLIST) 항목 양식**: 기능 ID · 이름 · 목적 · 사전 조건 · 입력 · 실행 행동 · 기대 결과 · 데이터(종류 · 구조 · 제약) · 데이터 구축 흐름 · 커버리지 케이스(입력 → 기대, 근거) · 연계 기능 · 코드 위치 · 표시([확인]/[버그의심]).

## 7. 테스트 규칙 요약 — 자세히는 docs/TEST_DESIGN.md

- 관측 가능한 결과만 검증한다(HTTP 응답 · HTML 내용 · JSON · 메일 · 저장된 제출 · DB 수). 내부 함수는 부르지 않는다.
- Given–When–Then 주석 세 줄, 같은 흐름은 `parametrize` + 케이스 표(케이스마다 테스트 ID와 근거).
- Wagtail · Django import는 `tests/support/compat.py`로만. 테스트는 원본과 새 판에서 고치지 않고 돈다.
- 새 Fixture · Factory · assert를 만들기 전에 `tests/support/`의 것을 먼저 쓴다.
- 작업 중에는 `harness.py run --affected`, 단계 끝 · 병합 전에는 `--all`. 영향 범위를 확정할 수 없으면 `--all`.
