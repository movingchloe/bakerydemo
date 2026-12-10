# REVIEW_LOG — 단계별 실행 · 검증 · 리뷰 기록

> 목적: ROADMAP 단계마다 무엇을 했고 무엇으로 확인했는지 쌓는다(추가만, 지난 항목은 고치지 않는다).
> 기준: [ROADMAP.md](ROADMAP.md) · 시작 커밋 `e6ce35a`(`legacy-start`) · 하네스 문서 커밋 `f2485e4`
> 상태: 진행 중

## 2026-12-10 1단계 기능 고정 — 시작
- 시작 ref: `f2485e4`(하네스 문서 · 결정 D-1 ~ D-6 반영)
- 선행 조건: [x] 결정 D-1 ~ D-6 확정(CONTEXT §3.4) [x] 원본 서버 기동 가능 [x] 작업 트리 깨끗
- 계획한 변경 파일: 새 파일만 — `requirements/test.txt` · `pytest.ini` · `tests/**` · `tools/harness.py` · `tools/collect_golden.py` · 이 문서. 원본 `.venv`에 테스트 의존성 추가 설치
- 작업 전 영향 분석: 소스 변경 없음 → 영향 기능 없음. 대상은 기능 44개 전부(새 테스트)

## 2026-12-10 1단계 기능 고정 — 결과: 완료
결론: 기능 44개를 테스트 199개로 고정했다. 원본 환경에서 통과 194 · 실패 0, 미실행 5(UI 3 = D-5, 새 판 전용 2). 소스 diff는 0이다.

### 테스트
| 구분 | 수 | 실행 명령 | 환경 |
|---|---|---|---|
| 통과 | 194 | `.venv\Scripts\python.exe tools/harness.py run --all` × 3(무작위 순서, 시드 매번 다름) | 원본(Python 3.10.22 · Django 4.0.10 · Wagtail 2.16.3) |
| 실패 | 0 | | |
| 건너뜀 | 0 | | |
| 미실행 | 5 | | |

| 미실행 ID | 이유 |
|---|---|
| T-NAV-002-UI-001 · 002 · 003 | D-5: 브라우저 테스트 도구를 설치하지 않는다. ☰ 메뉴는 `T-NAV-002-FUNC-001`(마크업 · JS 파일)과 템플릿 · static 무변경(D-3 · D-4)으로 지킨다 |
| T-ENV-001-FUNC-001 | 새 판에서만 참(목표 판 확인) |
| T-ENV-002-FUNC-002 | 새 판에서만 검사: 원본은 마이그레이션이 하나 빠져 있다(Q-11, 아래) |

### 만든 것
| 파일 | 내용 |
|---|---|
| `requirements/test.txt` | pytest 9.2.0 · pytest-django 4.14.0 · factory-boy 3.3.3 · Faker 40.69.0 · freezegun 1.5.5 · python-dateutil 3.0.0 · pytest-randomly 4.0.1 (키트 uv로 원본 `.venv`에 설치) |
| `pytest.ini` · `tests/settings.py` · `tests/conftest.py` | 원본 DB · 미디어 **복사본**으로 도는 테스트 환경, 트랜잭션 롤백, B 사이트(`b.testserver`), 캐시 비우기, 시각 고정 |
| `tests/support/*` | compat(두 판 import · Wagtail 8.1 소스를 내려받아 이름 확인) · cases · factories · html(표준 파서 정규화) · asserts · golden |
| `tests/test_*.py` 11개 | 테스트 199개, 케이스 표 + `@pytest.mark.feature` + Given/When/Then |
| `tests/golden/` | 원본에서 수집: 화면 54 · API 76 · 데이터 · 메뉴 · 제목 · 사이트맵 등. 두 번 수집해 차이 없음 확인 |
| `tests/feature_map.json` | 기능 44 · 테스트 199 매핑, 공통 소스 · 무시 소스 |
| `tools/harness.py` | `check` · `sync` · `affected` · `run`. 위반 13종을 일부러 넣어 모두 잡는 것을 확인한 뒤 되돌렸다 |
| `tools/collect_golden.py` | 원본에서만 수집 + 재현 확인 |

### 구축 중 확정한 것 · 바로잡은 것
- **[미확인] 13곳을 실측으로 확정**하고 FEATURE_CHECKLIST에 반영했다(예: 갤러리 컬렉션 미지정 → 그림 0, subject 256자 → 오류 문구가 보인다, 결과 없는 검색은 검색어를 화면에 안 보인다, 일반 사용자의 `/admin/` → 302 로그인).
- 명세와 실제가 달랐던 것(원본 동작 쪽으로 명세를 고침): 문의 폼 `purpose` select에는 `required` 속성이 없다 · 빵 목록 1쪽의 링크는 `?page=&page=2`와 next `?page=2` 둘 · 제목 블록 size가 비면 아무 태그도 없다 · 이미지 다운로드는 DEBUG 전용이라 HTTP 대신 파일 존재로 확인.
- 「공개 페이지 31개」 → **30개**로 바로잡았다(DB 31개 중 트리 루트는 URL이 없다).
- 화면 전체 회귀(D-3)를 위해 REG 테스트 11개, 경계 · 분기 테스트 12개를 명세에 추가했다(명세 테스트 ID 171 → 199).
- 새 의심 동작 **Q-11**(CONTEXT): 원본에 `blog.BlogPageTag.tag` 마이그레이션이 빠져 있다.
- 테스트 격리 결함을 하나 찾아 고쳤다: Wagtail이 사이트 목록을 캐시해서, B 사이트를 만든 테스트 뒤에 원본 화면의 URL이 절대 주소로 바뀌었다 → 테스트 앞뒤로 캐시를 비운다.

### Git Diff
`git diff --stat e6ce35a -- bakerydemo/ requirements.txt requirements/base.txt` → 변경 없음(소스 무변경)
| 파일 | 변경 사유 |
|---|---|
| 새 파일(위 표) | 1단계 계획 |
| `docs/CONTEXT.md` | Q-11 추가 |
| `docs/FEATURE_CHECKLIST.md` | [미확인] 확정 · 새 테스트 ID · 30개로 정정 |
| `docs/TEST_DESIGN.md` | 실제 폴더 구조 · 단일 DB + B 사이트 방식 · check 항목 |
- 금지 변경: 없음(기준점 전 단계)

### 작업 후 영향 분석
- `harness.py affected --base HEAD` → 공통 소스(tests/support · conftest · settings · harness) 변경 → 전체 실행. 계획과 같다.

### 기능 보존
| 영향 기능 ID | 확인 테스트 ID | 결과 |
|---|---|---|
| 전부(소스 무변경) | 199개 | 통과 194 · 미실행 5 |

### 잔여 위험 · 미확인
- UI(☰ 접기)는 브라우저로 확인하지 않는다(D-5). 지키는 것은 마크업 · JS 파일 · 템플릿 무변경뿐이다.
- golden에 Wagtail 2.16 고유의 표현(렌디션 파일명 `…2e16d0ba.fill-…`, API 날짜 형식 등)이 들어 있다. 새 판이 다르게 내면 D-2 · D-3에 따라 **코드로** 원본 모양을 맞춰야 한다 — 3 · 4단계의 가장 큰 위험.
- 검색 결과 순서는 원본 뷰가 `path` 순으로 다시 고르므로 검색 엔진 점수와 무관하다.

### 완료 조건
- [x] 원본 venv에서 `harness.py run --all` 실패 0 · 건너뜀은 `target_only` · UI뿐 (3회 연속, 무작위 순서)
- [x] `harness.py check` 통과: 기능 44개 모두 테스트 ≥ 1, 고아 테스트 0, ID 위반 0
- [x] `git diff --stat e6ce35a -- bakerydemo/ requirements.txt requirements/base.txt` 비어 있음
- [x] golden을 두 번 수집해도 차이 없음
- [x] FEATURE_CHECKLIST의 [미확인] 0개
- [x] REVIEW_LOG 기록, 커밋 「1단계: 기능 고정 테스트 · 하네스」

### 다음
- 다음 단계 진입: 가능 → 2단계 기준점
- 사람이 정할 것: 없음

## 2026-12-10 2단계 기준점 — 시작
- 시작 ref: `47d1caa`(1단계 커밋)
- 선행 조건: [x] 1단계 완료
- 계획한 변경: 백업 폴더 `../backup/baseline-2026-12-10/`(git 밖), `docs/CONTEXT.md` P1 실측, 이 문서, 1단계 커밋에 잘못 들어간 `bash.exe.stackdump`(Git Bash 크래시 덤프) 삭제, 태그 `baseline-tests`
- 작업 전 영향 분석: 소스 · 테스트 변경 없음

## 2026-12-10 2단계 기준점 — 결과: 완료
결론: 코드 · 데이터 · 측정값을 박제했다. 업그레이드가 막히면 태그 `baseline-tests`와 백업 폴더로 돌아온다.

### 테스트
| 구분 | 수 | 실행 명령 | 환경 |
|---|---|---|---|
| 통과 | 194 | `harness.py run --all -- --junitxml=…` (리포트 보관) | 원본 |
| 실패 | 0 | | |
| 건너뜀 | 0 | | |
| 미실행 | 5 | UI 3(D-5) · 새 판 전용 2 | |
- 백업 복사본으로 `T-DATA-*` 6개 실행(`BAKERY_SOURCE_DB` · `BAKERY_SOURCE_MEDIA`를 백업으로) → 통과 6

### 백업 `../backup/baseline-2026-12-10/`
| 파일 | 내용 |
|---|---|
| `bakerydemodb` · `media/` | 원본 DB · 미디어(파일 55개) 복사본 |
| `manifest.txt` | SHA-256: DB `ca3796f1…a2cfd` 원본 = 복사본, 미디어 트리 `6feeba58…12a3a` 원본 = 복사본 |
| `installed-2022.txt` | 원본 `.venv`의 판 목록(52개, 테스트 의존성 포함) |
| `test-report.txt` · `test-report.xml` | 원본 전체 회귀 결과(194 통과 · 5 미실행) |
| `lock-2022.req` · `audit-2022.json` | 취약점 점검 입력 · 결과 |

### 보안 재측정(P1)
`pip-audit -r lock-2022.req --no-deps` → **140건 / 6개 패키지**: Pillow 71 · wagtail 37 · Django 19 · djangorestframework 7 · setuptools 3 · soupsieve 3. 교안 값(「100건 넘게, 절반이 Pillow」)과 맞는다. CONTEXT P1을 [확인]으로 고쳤다.

### Git Diff
| 파일 | 변경 사유 |
|---|---|
| `docs/CONTEXT.md` | P1 실측값 |
| `docs/REVIEW_LOG.md` | 2단계 기록 |
| `bash.exe.stackdump` 삭제 | 1단계 커밋에 실수로 들어간 크래시 덤프 |
- 금지 변경: 없음

### 완료 조건
- [x] 태그 `baseline-tests`가 1단계 커밋 이후를 가리키고 `git status` 깨끗
- [x] 백업 폴더에 DB · 미디어 · 판 목록 · 테스트 리포트 · 해시가 있고, 해시가 원본과 같다
- [x] 복사본으로 `T-DATA-*` 통과
- [x] CONTEXT P1이 실측값으로 바뀜
- [x] REVIEW_LOG 2단계 기록

### 다음
- 다음 단계 진입: 가능 → 3단계 새 판 설치 · 기동(브랜치 `modernize/upgrade`)
