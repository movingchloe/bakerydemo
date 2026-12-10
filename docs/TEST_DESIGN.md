# 테스트 설계 — 기능을 먼저 고정한다

> 목적: 판을 올리기 전에 유저 · 외부 시스템이 보는 동작을 테스트로 고정하는 공통 기준을 정한다.
> 기준: 커밋 `e6ce35a` · 2026-12-10
> 상태: 구축 완료(2026-12-10, ROADMAP 1단계). 이 문서의 구조대로 `tests/` · `tools/`가 있다.
> ID 규칙과 용어 사전은 [CLAUDE.md](../CLAUDE.md) §4가 원본이다. 여기서는 다시 정의하지 않는다.

---

## 1. 원칙

1. **관측 가능한 동작만 검증한다.** HTTP 응답(상태 코드 · 리다이렉트 · HTML 안의 내용 · JSON), 보낸 메일, 저장된 제출, DB의 수. 내부 함수 · 클래스 · 템플릿 변수는 검증하지 않는다(판을 올리면 바뀌는 곳이라서).
2. **기대값은 원본이 실제로 낸 결과다.** 원본 환경(`legacy-start`)에서 수집해 파일로 커밋하고, 그 뒤로는 고치지 않는다.
3. **모든 테스트는 Given–When–Then이다.** 테스트 본문에 `# Given` `# When` `# Then` 주석 세 줄을 둔다.
4. **한 테스트 코드, 여러 데이터.** 같은 실행 · 검증 흐름은 Parameterized로 묶고 케이스를 데이터로 늘린다.
5. **두 판에서 같은 테스트가 돈다.** 테스트 파일은 업그레이드 중 수정 금지. 판 차이는 §2.3의 compat 한 곳에만 둔다.

## 2. 기술 선택 — 현 스택(Django 4.0 / Wagtail 2.16 → Django 6 / Wagtail 8.1) 기준

### 2.1 도구

| 도구 | 쓰는 곳 | 이유 | 판 고정 |
|---|---|---|---|
| pytest | 실행기 | Parameterized(`@pytest.mark.parametrize`) · 마커 · 노드 ID로 선별 실행 | 3.10과 3.12 둘 다 되는 한 판으로 고정 |
| pytest-django | DB · 설정 · 클라이언트 Fixture | Django 테스트 DB를 pytest에서 쓴다 | 위와 같음, 구축 단계에서 두 venv에 설치해 확인 |
| factory_boy | Factory | 기본값 · 속성 재정의 · 연관 생성(SubFactory). Wagtail 판에 묶이지 않는다 | 위와 같음 |
| freezegun | 시각 고정 | 「지금 열었나」(Q-1) 검증 | 위와 같음 |
| (Playwright) | UI 타입 | **설치하지 않는다(D-5)**. UI 테스트는 자리만 두고 `ui` 마커로 「미실행」 보고 | - |

- 테스트 의존성은 `requirements/test.txt` 한 파일에 둔다. 원본 `.venv`에도 이 파일만 추가로 설치한다(`lock-2022.txt` 판은 건드리지 않는다).
- `wagtail-factories`는 쓰지 않는다(Wagtail 판에 묶여 있어 두 판에서 같은 코드가 못 돈다).

### 2.2 폴더 구조

```
pytest.ini                 # DJANGO_SETTINGS_MODULE=tests.settings, 마커 등록
requirements/test.txt      # 테스트 의존성(두 venv에 같은 판)
tests/
  settings.py              # dev 설정 + DB · 미디어 복사본 · locmem 메일 · DEBUG=False
  conftest.py              # 공통 Fixture (전역) · 수집 결과 내보내기(harness용)
  support/
    compat.py              # 판 차이 흡수: wagtail.core ↔ wagtail, Query 위치, 임베드 캐시
    cases.py               # 케이스 자료형 case(테스트 ID, 입력…, expect=, why=)
    factories.py           # 도메인별 Factory(B 데이터)
    html.py                # HTML 정규화(표준 html.parser) · 선택 도우미(BeautifulSoup)
    asserts.py             # get · page · assert_redirect · assert_same_html · assert_same_json · public_urls
    golden.py              # 기대값 읽기 · 비교(쓰기는 원본 환경 + 수집 명령에서만)
  golden/                  # 원본에서 수집한 기대값 (기준점 이후 수정 금지)
    pages/<url>.json       # 화면 전체 정규화 토큰(54개)
    api/<이름>.json        # API 응답 전체(76개)
    data/ · nav/ · blog/ · search/ · seo/ · admin/
  feature_map.json         # 기능–코드–테스트 매핑 (§5)
  test_nav.py test_home.py test_bread.py test_loc.py test_blog.py
  test_page.py(GALLERY · PAGE) test_form.py test_search.py(SEARCH · SEO) test_api.py
  test_data.py(DATA · ADMIN · ENV)
tools/
  harness.py               # check · sync · affected · run (§6)
  collect_golden.py        # 원본에서 기대값 수집 + 재현 확인 (기준점 전에만)
```

### 2.3 compat 규칙

- 테스트와 Factory는 Wagtail · Django 모듈을 **`tests/support/compat.py`를 거쳐서만** import한다.
- compat은 처음부터 두 판을 모두 쓴다: `try: from wagtail.models import Page` / `except ImportError: from wagtail.core.models import Page`.
- compat은 업그레이드 전에 커밋하고, 업그레이드 중에는 원칙적으로 고치지 않는다. 고쳐야 한다면 이유를 REVIEW_LOG에 적고 사람 승인을 받는다(기대값을 바꾸는 수정은 어떤 경우에도 금지).

## 3. 데이터 — 두 가지 원천

| 원천 | 내용 | 쓰는 테스트 | 이유 |
|---|---|---|---|
| **A. 원본 데이터** | 원본 DB 복사본(업그레이드 뒤에는 같은 복사본을 `migrate`한 것) | REG · API · DATA · 대부분의 FUNC | 「원본과 같다」를 같은 데이터 위에서만 비교할 수 있다 |
| **B. Factory 데이터** | 같은 DB 안의 **별도 사이트**(호스트 `b.testserver`, 루트 바로 아래 새 홈)에 필요한 것만 생성 | 경계값 · 비정상값 · 상태별 FUNC (예: 빵 13개로 쪽 나눔 경계) | 원본 데이터에 없는 조건을 만든다 |

- 테스트 DB는 하나다: 세션 시작 때 원본 `bakerydemodb`를 임시 폴더로 복사 → `migrate`(원본 판에서는 할 일 없음, 새 판에서는 이관) → `update_index`. 모든 테스트는 트랜잭션 안에서 돌고 끝나면 롤백되므로 A는 늘 원본 그대로다.
- B 데이터는 다른 호스트의 사이트에 만들어 A 화면에 섞이지 않는다. 사이트에 매이지 않는 전역 조회(푸터 문구 · 검색 · API 수)를 B로 검증할 때는 B 데이터만 맞는 고유한 값(예: 검색어 `zyxrye`)을 쓴다.
- A는 `bakerydemo.json` fixture를 새 판에 `loaddata`하는 대신 **DB 복사본을 migrate**한다. 2022년 fixture는 새 판의 모델 필드와 어긋날 수 있고, DB 이관이 실제 운영에서 일어나는 경로와 같다.

### 3.1 데이터 구축 흐름(모든 기능 공통)

```
초기 상태 설정   → Fixture: 설정(메일 locmem, 미디어 임시 폴더), DB(A 복사본 또는 빈 DB)
사전 데이터 생성 → A면 없음 / B면 Factory (사이트 루트 → 인덱스 페이지 → 자식 페이지 순)
입력 데이터 구성 → parametrize 케이스의 입력(URL, 쿼리, 폼 값)
기대 결과 정의   → A면 golden 파일 / B면 케이스 표의 expected
```

## 4. Fixture · Factory · Parameterized 공통 기준

### 4.1 Fixture

| Fixture | 범위 | 하는 일 | 독립성 · 정리 |
|---|---|---|---|
| `tests/settings.py` | 세션 | dev 설정 + 메일 locmem · `MEDIA_ROOT` 임시 복사본 · 빠른 비밀번호 해시 · `DEBUG=False` | 소스(`bakerydemo/settings`)는 건드리지 않는다 |
| `django_db_setup`(재정의) | 세션 | 원본 DB를 임시 폴더로 복사 → `migrate` → `update_index` | 원본 파일은 읽기만 |
| `db`(자동) | 함수 | 모든 테스트를 트랜잭션으로 감싼다 | 끝나면 롤백 |
| `site_b` | 함수 | B용 사이트(`b.testserver`)와 빈 홈 | 롤백 |
| `client` / `client_b` | 함수 | 익명 HTTP 클라이언트(A / B 호스트) | 테스트마다 새 세션(Q-9 메시지 섞임 방지) |
| `frozen_now` | 함수 | freezegun으로 시각 고정 | 테스트 끝나면 풀린다 |
| `mailbox` | 함수 | 보낸 메일 목록(locmem) | 테스트마다 비운다 |

규칙: 테스트끼리 순서에 기대지 않는다(무작위 순서로 돌려도 통과해야 한다). 파일 · 메일 · 시각 같은 바깥 상태는 Fixture만 만진다.

### 4.2 Factory

- 위치: `tests/support/factories.py` 한 파일, 도메인 순서(BREAD · LOC · BLOG · PAGE · FORM)로 묶는다.
- 페이지 Factory는 반드시 **부모를 받아 `add_child` 후 publish**한다(트리 구조 유지). 부모 기본값은 해당 인덱스 페이지 Factory(SubFactory), 인덱스는 `empty_site`의 홈 아래.
- 기본값은 「최소한으로 유효한 공개 페이지」. 테스트는 검증에 쓰는 속성만 재정의한다.
- 연관 데이터(원산지 · 종류 · 재료, 저자 · 태그, 영업시간)는 Factory의 trait/옵션으로 만든다. 같은 조회용 값(예: Country "France")은 `django_get_or_create`로 중복 생성을 막는다.
- 새 Factory를 만들기 전에 기존 Factory + 재정의로 되는지 먼저 본다(리뷰 항목).

### 4.3 Parameterized Testing

케이스는 테스트 파일 머리의 **케이스 표**(리스트)로 관리하고, 각 케이스가 테스트 ID를 갖는다.

```python
# tests/test_bread.py
BREAD_PAGINATION_CASES = [
    # (테스트 ID,                 빵 수, ?page=, 기대 쪽, 기대 항목 수)  근거
    case("T-BREAD-002-FUNC-001", 12, None,  1, 12),  # 경계: 한 쪽 꽉 참
    case("T-BREAD-002-FUNC-002", 13, "2",   2, 1),   # 경계 직후: 둘째 쪽 1개
    case("T-BREAD-002-FUNC-003", 13, "999", 2, 1),   # 범위 밖 → 마지막 쪽 (Q-2)
    case("T-BREAD-002-FUNC-004", 13, "abc", 1, 12),  # 비정상값 → 1쪽 (Q-2)
]

@pytest.mark.feature("F-BREAD-002")
@pytest.mark.parametrize("c", BREAD_PAGINATION_CASES, ids=lambda c: c.id)
def test_bread_index_pagination(c, empty_site, client):
    # Given: 빵 c.n개가 공개된 빵 목록
    # When:  /breads/?page=c.page 를 연다
    # Then:  c.expected_page 쪽이 c.expected_count개를 보여 준다
```

- `case()`는 `tests/support`의 공통 자료형(ID · 입력 · 기대 · 근거 주석). 파라미터 ID = 테스트 ID라서 `pytest -k T-BREAD-002` 로 바로 고른다.
- 커버리지 항목(케이스마다 하나 이상 표시): 정상 · 경계 · 경계 직전 · 경계 직후 · 비정상 · 누락 · 권한 · 데이터 상태(비공개 · 삭제 · 빈 목록).
- 실행 흐름이 다르면 parametrize로 억지로 묶지 않고 테스트 함수를 나눈다.

## 5. 기능–코드–테스트 매핑 (`tests/feature_map.json`)

JSON으로 둔다(두 Python 판 모두 표준 라이브러리로 읽는다).

```json
{
  "features": {
    "F-BREAD-002": {
      "name": "빵 목록 쪽 나눔",
      "sources": ["bakerydemo/breads/models.py", "bakerydemo/templates/breads/breads_index_page.html",
                  "bakerydemo/templates/includes/pagination.html"],
      "depends_on": ["F-NAV-001"]
    }
  },
  "tests": {
    "T-BREAD-002-FUNC-001": { "features": ["F-BREAD-002"], "node": "tests/test_bread.py::test_bread_index_pagination" }
  },
  "global_sources": ["requirements*", "bakerydemo/settings/**", "bakerydemo/templates/base.html",
                     "bakerydemo/templates/includes/**", "bakerydemo/static/**", "bakerydemo/urls.py", "tests/support/**"],
  "retired": ["F-…", "T-…"]
}
```

- 테스트 쪽 원본은 코드의 `@pytest.mark.feature("F-…")`이고, `tests` 항목은 하네스가 이것과 대조한다. 한 테스트가 여러 기능을 검증하면 마커에 여럿을 적고 `tests.*.features`에도 모두 적는다(다대다).
- `sources`는 파일 또는 글롭. 간접 의존은 `depends_on`(기능→기능)으로 적고, 선별 시 거슬러 올라간다.

## 6. 하네스 검사와 선별 실행 (`tools/harness.py`, 예정)

| 명령 | 하는 일 | 실패 조건 |
|---|---|---|
| `harness.py check` | 매핑 검사 | ID 형식 · 사전 위반 · ID 중복 · `retired` ID 재사용 · 테스트 ID의 주 기능이 마커에 없음 · 마커는 있는데 매핑 없음(또는 반대) · 존재하지 않는 기능/파일 참조 · 기능에 테스트 0개 · 명세(FEATURE_CHECKLIST)와 기능 · 테스트 ID 불일치 · 테스트 본문에 Given/Then 없음 · **기준점 태그 뒤 금지 변경**(golden · 테스트 파일 · 명세 · `html.py` · `compat.py` · `cases.py` · `golden.py` · `templates/` · `static/`) |
| `harness.py sync` | 코드의 `@pytest.mark.feature` 마커 → 매핑의 `tests` 갱신 | - |
| `harness.py affected [--base <ref>]` | `git diff --name-only <ref>` → 파일 → 기능(+`depends_on` 역추적) → 테스트 노드 | - |
| `harness.py run --affected` | 위 노드만 pytest로 실행 | 테스트 실패 |
| `harness.py run --all` | 전체 회귀 | 테스트 실패 |

**전체 실행으로 넘어가는 경우**: 바뀐 파일이 `global_sources`에 걸림 · 어느 기능에도 매핑되지 않은 파일 · 마이그레이션 · 의존성 파일 변경 · 매핑 파일 자체 변경. 단계를 마치거나 병합하기 전에는 항상 `--all`.

## 7. 테스트 타입별 기준

| TYPE | 검증 대상 | 데이터 | 기대값 |
|---|---|---|---|
| FUNC | 기능 하나의 동작(HTTP 수준). `API` 도메인은 응답 계약(D-2: 원본 JSON과 완전 일치), `ENV` 도메인은 설치된 판 · `manage.py check` | A 또는 B | 케이스 표 · golden/api · CONTEXT §3.1 C1 |
| INT | 화면 · 기능에 걸친 연계(메뉴 ↔ 페이지 트리, 검색 ↔ 페이지 공개 상태, 폼 제출 ↔ 메일 · 저장) | A 또는 B | 케이스 표 |
| REG | 원본과의 비교: 화면별 정규화 추출 결과(D-3), API 전체 응답, `DATA` 도메인의 테이블별 수 · 페이지 트리 · 미디어 파일 | A | golden/pages · golden/api · golden/data |
| UI | 실제 브라우저: ☰ 접기 — **미실행(D-5)**, 자리만 둔다 | - | - |

HTML 정규화(REG, D-3): 문서 전체(`<html>`)를 태그 · 속성 · 글자의 트리로 바꿔 원본과 **전부** 비교한다. 지우는 것은 CSRF 토큰 값, 렌디션 파일명의 무작위 꼬리(`_abc1234`), 글자 사이 공백의 양, 속성 순서뿐이다. 규칙은 `tests/support/html.py` 한 곳에 두고 기준점 전에 확정한다(기준점 뒤 수정은 사람 승인).

## 8. 리뷰 · 하네스 검증에 넣는 항목

- [ ] 테스트가 내부 구현(모델 메서드 · 템플릿 컨텍스트)을 직접 부르지 않는가
- [ ] Given/When/Then이 있고, Then이 관측 가능한 결과인가
- [ ] 기존 Fixture · Factory · assert로 될 일을 새로 만들지 않았는가
- [ ] 케이스 표에 테스트 ID와 근거가 있는가, 커버리지 종류가 표시됐는가
- [ ] 마커 · 매핑 · 기능 명세 세 곳이 맞는가(`harness.py check` 통과)
- [ ] golden · 기능 명세 · 테스트가 「통과시키려고」 바뀌지 않았는가
