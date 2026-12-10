# 현황 · 문제 · 목표 — bakerydemo 2022 → 현행

> 목적: 이 사이트가 무엇이고, 무엇이 문제이며, 어디까지 가면 끝인지를 한 곳에 고정한다.
> 기준: 커밋 `e6ce35a`(태그 `legacy-start`) · 원본 `.venv` · 원본 DB `bakerydemodb` · 2026-12-10 실측
> 상태: 확정(1차). 바꾸려면 [CLAUDE.md](../CLAUDE.md) §6의 갱신 규칙을 따른다.

표기: **[확인]** 이 저장소에서 명령·코드로 직접 확인 · **[교안]** 교안 자료 기준, 아직 재확인 안 함 · **[버그의심]** 원본 동작이지만 버그로 보이는 것(고치지 않고 표시만 한다)

---

## 1. 현황

### 1.1 이 사이트

Wagtail 공식 예제 빵집 사이트 「The Wagtail Bakery」. CMS(콘텐츠 관리 시스템) Wagtail 위에 만든 Django 앱이다.

| 누가 | 어디서 | 하는 일 |
|---|---|---|
| 유저(방문자) | 화면 `/` | 빵 · 매장 · 블로그 · 갤러리를 보고, 사이트를 검색하고, 문의 폼을 보낸다 |
| 외부 시스템 | `/api/v2/pages/` · `/api/v2/images/` · `/api/v2/documents/` | 페이지 · 그림 · 문서 데이터를 JSON으로 읽는다 |
| 편집자(관리자) | `/admin/` | 페이지 · 스니펫 · 빵 분류를 편집한다 — **보존 범위는 열린 결정 D-1** |

### 1.2 화면과 URL — [확인] `bakerydemo/urls.py`, DB의 페이지 트리

| URL | 페이지 종류 | 수 | 핵심 동작 (코드 근거) |
|---|---|---|---|
| `/` | HomePage | 1 | 히어로 · 소개 · 추천 섹션 3개 (`base/models.py:134`) |
| `/breads/` | BreadsIndexPage | 1 | 빵 목록, 최신 게시순, **12개씩 페이지 나눔** (`breads/models.py:182-215`) |
| `/breads/<slug>/` | BreadPage | 11 | 원산지 · 종류 · 재료 표시 |
| `/locations/` | LocationsIndexPage | 1 | 매장 목록 (`locations/models.py:114`) |
| `/locations/<slug>/` | LocationPage | 6 | 주소 · 지도 좌표 · 영업시간 · **지금 열었는지** (`locations/models.py:185`) |
| `/blog/` | BlogIndexPage | 1 | 글 목록 최신순 · 태그 목록 (`blog/models.py:170`) |
| `/blog/tags/<tag>/` | (라우트) | - | 태그별 글. 없는 태그면 안내 메시지 + 블로그 목록으로 이동 (`blog/models.py:181-198`) |
| `/blog/<slug>/` | BlogPage | 6 | 본문 · 저자 · 태그 |
| `/gallery/` | GalleryPage | 1 | 컬렉션의 그림 격자 (`base/templatetags/gallery_tags.py`) |
| `/contact-us/` | FormPage | 1 | 문의 폼(필드 5개), 보내면 감사 화면 + 메일 (`base/models.py:342`) |
| `/about/` | StandardPage | 1 | 일반 본문 |
| `/search/?q=&page=` | (뷰) | - | 블로그 · 빵 · 매장만 검색, **10개씩** 나눔, 검색어 기록 (`search/views.py`) |
| `/sitemap.xml` | (뷰) | - | 사이트맵 |
| 모든 화면 공통 | base.html | - | 상단 메뉴 · 빵 부스러기 · 푸터 문구 · 좁은 창의 ☰ 메뉴 접기(JS) |

### 1.3 데이터 — [확인] 원본 DB `bakerydemodb`(SQLite, 1,232,896 B)

| 대상 | 수 |
|---|---|
| 페이지(전체 / 공개) | 31 / 31 |
| 이미지 · 문서 | 37 · 0 |
| 사이트 | 1 (`127.0.0.1:8000`, 루트 `/home/`) |
| 빵 원산지 · 종류 · 재료 | 25 · 18 · 5 |
| 사람(People) · 푸터 문구 | 4 · 1 |
| 블로그 저자 연결 · 블로그 태그 연결 | 8 · 12 |
| 매장 영업시간 행 | 42 (매장 6 × 7일) |
| 문의 폼 필드 | 5 |

- 같은 데이터의 원천: `bakerydemo/base/fixtures/bakerydemo.json` + `fixtures/media/` (`load_initial_data` 명령이 넣는다).
- `bakerydemodb`는 `.gitignore`에 들어 있다 → **git으로는 DB를 되돌릴 수 없다.** 기준점은 파일 복사로 남긴다.

### 1.4 설치된 판 — [확인] 원본 `.venv` (셋업이 `setup/lock-2022.txt`대로 설치)

| 구성 | 지금 판 | 목표 | 상태 |
|---|---|---|---|
| Python | 3.10.22 | 3.12 | Wagtail 8.1은 3.11부터 지원 [교안] |
| Django | 4.0.10 | 6.x | Wagtail 2.16.3이 `Django<4.1`로 묶는다 [확인] |
| Wagtail | 2.16.3 | 8.1 | Python 3.12 지원은 5.2부터 [교안] |
| Pillow | 9.5.0 | 최신 | Wagtail 2.16.3이 `Pillow<10`으로 묶는다 [확인]. 9.5에는 Python 3.12 설치 파일이 없다 [교안] |
| 그 밖의 Wagtail 사슬 | Willow 1.4.1 · django-taggit 2.1.0 · django-filter 21.1 · beautifulsoup4 4.9.3 | - | 모두 Wagtail 2.16의 상한에 묶여 있다 [확인] |
| wagtailfontawesome | 1.1.4 | 결정 필요 | 아이콘을 글꼴로 그린다. 새 Wagtail과의 호환 [미확인] |
| 화면 JS | jQuery 1.12.4 · bootstrap.js 3.3.7 · html5shiv · respond | 결정 필요 | `templates/base.html:42-43`, `includes/head.html:46-47` [확인] |
| 테스트 | 0개 | 기능 중심 테스트 | 저장소에 `test*.py` 없음 [확인] |

**물음: 셋 가운데 하나만 먼저 올릴 수 있나? → 없다.** Python만 3.12로 올리면 Pillow 9.5가 안 깔리고, Django만 올리면 Wagtail 2.16의 `Django<4.1`에 막히고, Wagtail을 올리려면 Django가 함께 올라가야 한다. 셋은 한 사슬이다.

---

## 2. 문제와 근본 원인

| # | 문제 | 근본 원인 | 영향받는 기능 | 근거 |
|---|---|---|---|---|
| P1 | 보안: 알려진 취약점 **140건**(6개 패키지) — Pillow 71 · wagtail 37 · Django 19 · djangorestframework 7 · setuptools 3 · soupsieve 3 | 2022년 판에 고정, 고친 판으로 못 올림 | 전 기능(특히 이미지 처리) | [확인] 2026-12-10 `pip-audit -r setup/lock-2022.txt --no-deps`(38개). 결과: `../backup/baseline-2026-12-10/audit-2022.json` |
| P2 | 묶인 의존성 | Wagtail 2.16의 상한(`Django<4.1`, `Pillow<10`, `Willow<1.5` …)이 사슬을 만든다 | 전 기능 | [확인] `importlib.metadata.requires('wagtail')` |
| P3 | 지원 끝난 프런트 | ☰ 메뉴 접기가 jQuery 1.12.4 + bootstrap.js 3.3.7(`data-toggle="collapse"`)에 기댄다 | 모든 화면의 모바일 메뉴 | [확인] `templates/includes/header.html` |
| P4 | 테스트 0개 | 처음부터 없었다 | 전 기능: 깨져도 모른다 | [확인] |

P1→P2→P4 순서로 막힌다: 보안 때문에 올려야 하고(P1), 하나씩 따로는 못 올리고(P2), 한 번에 올리면 무엇이 깨졌는지 알려 줄 것이 없다(P4).

### 2.1 올리면 깨질 것으로 보이는 코드 지점 — [확인] import · 설정, 깨짐 여부는 [교안]/[미확인]

| 지점 | 위치 | 이유 |
|---|---|---|
| `wagtail.core.*` import | `*/models.py`, `blocks.py`, `navigation_tags.py`, `search/views.py`, `urls.py`, `load_initial_data.py` | Wagtail 3에서 `wagtail.*`로 옮겨졌다 |
| `StreamFieldPanel` · `ImageChooserPanel` · `SnippetChooserPanel` | `base/blog/breads/locations models.py` | Wagtail 3에서 `FieldPanel`로 합쳐졌다 |
| `wagtail.contrib.modeladmin` | `base/wagtail_hooks.py`, `settings/base.py:57` | Wagtail 6에서 코어에서 빠졌다 → 편집자 화면(D-1에 따라) |
| `wagtail.search.models.Query` | `search/views.py:6` | 검색어 기록이 `wagtail.contrib.search_promotions`로 옮겨졌다 |
| `StreamField(...)` 정의 · 마이그레이션 | 각 앱 | 새 판은 `use_json_field` 관련 마이그레이션을 만든다 |
| `wagtailfontawesome` | `includes/head.html:30-31` | 새 판 호환 [미확인] |

### 2.2 원본에서 보이는 의심 동작 — 고치지 않는다, 테스트는 원본 동작 그대로 고정한다

| ID | 동작 | 위치 | 비고 |
|---|---|---|---|
| Q-1 | 「지금 열었나」가 서버 OS의 현지 시각(시간대 없음)으로 판단한다. 게다가 요일 약어가 어긋나 **화 · 목요일은 영업시간 안이어도 늘 「closed」**다(DB는 `TUES` · `THUR`, 코드는 `strftime('%a')` → `TUE` · `THU`) | `locations/models.py:185-197` | [버그의심][확인] 2026-12-08(화) 12:00 · 12-10(목) 12:00 → closed, 12-07(월) 12:00 → open |
| Q-2 | 범위 밖 쪽수(`999` · `0` · `-1`)는 마지막 쪽, 숫자가 아니거나 빈 값이면 1쪽 | `search/views.py`, `breads/models.py:195` | 의도된 동작으로 보임. 경계값 테스트 대상 [확인] |
| Q-3 | 검색은 블로그 · 빵 · 매장만 찾는다(갤러리 · 소개 · 문의는 안 나온다) | `search/views.py` 주석 | 의도된 데모 제한 [확인] `?q=gallery` → 0건 |
| Q-4 | `/test404/` · `/test500/` · `/favicon.ico` · `__debug__`는 DEBUG에서만 있다 | `urls.py` | 개발용. 보존 대상 아님 |
| Q-5 | 문의 폼은 `subject` 필드의 오류만 화면에 보여 준다. 이메일 형식이 틀리면 저장 · 메일 없이 같은 화면이 오류 문구 없이 다시 나온다 | `templates/base/form_page.html` | [버그의심][확인] |
| Q-6 | 빵 목록의 쪽 나눔 줄이 「항목이 2개 이상」이면 쪽이 하나여도 나온다. 쪽 링크가 `?page=&page=N` 꼴이다 | `breads_index_page.html`, `includes/pagination.html` | [버그의심][확인] 11개 → `previous · 1 (current) · next` |
| Q-7 | 검색 결과 화면에 쪽 링크가 없다. 11번째 결과부터는 `?page=2`를 손으로 쳐야 보인다 | `search/search_results.html` | [버그의심] |
| Q-8 | 태그 링크가 끝 슬래시 없이 나가(`/blog/tags/baking`) 301을 한 번 거친다. 태그 주소는 대소문자를 가린다(`BAKING` → 안내 + 목록으로) | `blog/models.py:110-121` | [확인] 동작은 정상 |
| Q-9 | 안내 메시지(없는 태그)는 세션에 남아 **다음에 그려지는 화면**에 나온다 | Django messages | [확인] 테스트끼리 세션을 공유하지 않게 한다 |
| Q-10 | 메뉴에 하위 메뉴가 있으면 `<a>` 안에 `<a>`가 들어간다(지금 데이터에는 하위 메뉴가 없어 드러나지 않는다) | `tags/top_menu.html` | [버그의심] |
| Q-11 | 원본에 마이그레이션이 하나 빠져 있다: `makemigrations --check`가 `blog.BlogPageTag.tag` 변경(taggit 2.x의 related_name)을 낸다 | `blog/models.py:42` | [확인] 2026-12-10. `T-ENV-002-FUNC-002`는 새 판에서만 검사(`target_only`) |
| Q-12 | 원본 검색(Wagtail 2.16 DB 백엔드)이 색인을 object_id만으로 이어, 같은 번호의 그림 제목이 페이지 결과에 섞인다: `bread`·`rye` → Bagel(그림 39 「Rye Bread」), `baking soda` → Bammy(그림 42 「Baking Soda」) | Wagtail 2.16 `wagtail/search/backends/database` | [버그의심][확인] 2026-12-10. 새 판에는 없다 → 4단계 결정 대기 |

---

## 3. 목표와 완료 조건

**최상위 목표**: 유저와 외부 시스템이 보는 동작은 그대로 둔 채, 보안 패치를 받을 수 있는 현행 판으로 올린다.

**방법**(교안): ① 지금 기능을 테스트로 먼저 고정한다(기대값 = 원본이 실제로 내는 결과) → ② 새 가상환경에 목표 판을 한 번에 깔고 테스트가 모두 통과할 때까지 **코드만** 고친다 → ③ 올리기 전에 테스트를 커밋하고 DB를 복사해 기준점을 남긴다. 막히면 기준점으로 돌아가 판을 나눠 올린다.

### 3.1 완료 조건 — 넷이 모두 참이면 끝

| # | 완료 조건 | 정량 기준 | 확인 방법 |
|---|---|---|---|
| C1 | Wagtail 8.1 · Django 6 · Python 3.12로 돈다 | 새 venv의 `wagtail==8.1.*`, `Django==6.*`, `python 3.12.*`; `manage.py check` 오류 0 | 설치된 판 목록 · 테스트 `T-ENV-*` |
| C2 | 유저 기능이 그대로다 | 기능 테스트(FUNC · INT) 실패 0 · 건너뜀 0, 화면 회귀(REG) 차이 0, UI는 미실행(D-5), 템플릿 · static diff 0 | 전체 회귀 실행 결과 · `git diff` |
| C3 | API 응답과 DB 데이터가 그대로다 | 페이지 31 · 이미지 37 · 문서 0, 1.3 표의 수 모두 일치, API 기대값 일치 | 테스트 `T-API-*` · `T-DATA-*` |
| C4 | 기준점과 결과가 커밋되어 있다 | 테스트 커밋이 업그레이드 커밋보다 앞, 작업 트리 깨끗, 기대값 파일이 기준점 이후 바뀌지 않음 | `git log` · `git status` · 하네스 검사 |

정성 기준: 새 경고(DeprecationWarning)는 0을 목표로 하되, 남으면 이유를 REVIEW_LOG에 적는다.

### 3.2 보존할 것 · 바꿔도 되는 것 · 바꾸지 않을 것

| 구분 | 대상 |
|---|---|
| **보존**(테스트로 고정) | 1.2의 모든 URL과 동작, 메뉴 · 빵 부스러기 · 푸터, 페이지 나눔 규칙, 검색 결과, 문의 폼 제출 · 감사 화면 · 메일, API 응답, 1.3의 데이터 수, ☰ 메뉴 접기 동작 |
| **바꿔도 됨** | 의존성 판, import 경로, 패널 정의, 마이그레이션 추가, 사라진 API의 대체(같은 동작일 때), 설정 |
| **바꾸지 않음** | 테스트 코드 · 기대값 파일 · 기능 명세(통과시키려고 바꾸지 않는다), `bakerydemo/templates/` · `bakerydemo/static/`(D-3 · D-4), 원본 `.venv`, 원본 `bakerydemodb`(복사본으로 작업), 업그레이드와 무관한 리팩터링 · 포맷 |

### 3.3 제약

- 테스트는 **원본(2.16/4.0/3.10)과 목표(8.1/6/3.12) 양쪽에서 고치지 않고 돌아야 한다** → 판마다 다른 import는 테스트 지원 계층(compat)에 처음부터 둘 다 써 둔다. 자세히는 [TEST_DESIGN.md](TEST_DESIGN.md) §2.
- 셋업은 키트 폴더 밖을 바꾸지 않는다. 새 패키지 설치도 키트 안의 가상환경에만 한다.
- 인터넷이 막힌 환경이면 오프라인 묶음 범위 안에서만 설치할 수 있다.

### 3.4 결정 — 2026-12-10 사람이 정함

| ID | 물음 | 결정 | 하네스에 반영한 뜻 |
|---|---|---|---|
| D-1 | 편집자 화면(`/admin/`, modeladmin)도 보존 범위인가? | **보전** | F-ADMIN-001 · 002 테스트를 실행한다(로그인 요구 · 대시보드 · 페이지 탐색기 · 빵 분류 · People · Footer 목록 · 권한) |
| D-2 | API 「그대로」의 뜻 | **원본 그대로** | 원본 응답 JSON과 **완전히 같아야** 한다. 새 키 · 바뀐 형식(날짜 표기 등)도 실패 |
| D-3 | 화면 「원본과 같다」의 뜻 | **화면은 건드리지 않는다** | `templates/` · `static/`은 변경 금지. 화면 회귀(REG)는 정규화한 HTML 구조(태그 · 속성 · 글자) 전체를 원본과 비교한다. 정규화는 CSRF 값 · 렌디션 파일명의 무작위 꼬리 · 공백만 지운다 |
| D-4 | jQuery · bootstrap.js를 이번에 걷어 낼까? | **요구사항에 없는 것은 하지 않는다** | 걷어 내지 않는다. 프런트 JS · CSS는 그대로(P3은 「남은 위험」으로 기록) |
| D-5 | 브라우저 테스트 도구(Playwright) | **UI는 테스트 미실행** | Playwright를 설치하지 않는다. `T-NAV-002-UI-*`는 「미실행(D-5)」으로 보고. ☰ 메뉴는 마크업 테스트 `T-NAV-002-FUNC-001`과, `static/js` · 템플릿 무변경(D-3)으로 지킨다 |
| D-6 | 검색어 기록도 보존 범위인가? | **보존** | 검색하면 그 검색어의 기록 수가 1 늘어난다(DB로 검증) |
