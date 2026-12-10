# 기능 명세 체크리스트 — 지금 사이트가 하는 일 전부

> 목적: 유저 · 외부 시스템 · 편집자가 쓰는 기능을 빠짐없이 기능 ID로 고정하고, 기능마다 검증 목적 · 데이터 구축 흐름 · 커버리지 케이스를 정한다. 테스트는 이 문서를 그대로 코드로 옮긴다.
> 기준: 커밋 `e6ce35a`(`legacy-start`) · 원본 `.venv` · 원본 DB **복사본**에 Django 테스트 클라이언트로 요청해 실측(2026-12-10). 원본 DB · 소스는 건드리지 않았다.
> 상태: 확정(2차, 2026-12-10 ROADMAP 1단계에서 테스트로 옮기며 [미확인]을 실측값으로 확정). 테스트 199개 · `tests/feature_map.json` · golden이 이 문서와 맞춰져 있다(`harness.py check`). ID 규칙은 [CLAUDE.md](../CLAUDE.md) §4, 테스트 기준은 [TEST_DESIGN.md](TEST_DESIGN.md), 의심 동작 Q-n · 결정 D-n은 [CONTEXT.md](CONTEXT.md)가 원본이다.

---

## 0. 읽는 법

- 기능 하나 = 「누가 무엇을 하면 무엇이 보이는가」 하나. 내부 함수가 아니라 화면 · 응답 단위로 나눴다.
- 각 기능은 **요약 표**(목적 · 사전 조건 · 입력 · 실행 행동 · 기대 결과 · 데이터 · 구축 흐름 · 코드 · 연계 · 표시)와 **커버리지 표**(예정 테스트 ID · 종류 · 입력 → 기대 · 근거)로 되어 있다.
- 데이터 원천: **A** = 원본 DB 복사본(원본과 비교), **B** = 빈 DB + Factory(원본에 없는 조건). TEST_DESIGN §3.
- 커버리지 종류 약어: 정상 · 경계 · 경계−(직전) · 경계+(직후) · 비정상 · 누락 · 권한 · 상태(비공개 · 빈 목록 · 연결 없음).
- 표시: **[확인]** 실측 · 코드로 확인 / **[버그의심]** 원본 그대로 고정하고 고치지 않음. (1단계에서 [미확인]은 모두 실측으로 바꿨다)
- 「공개 페이지」는 서비스되는 30개(트리 루트 Page 1개는 URL이 없어 제외)다. DB의 페이지 수 31은 루트를 포함한 값이다.
- 「기대」가 golden이면 기준점 전에 `tools/collect_golden.py`가 원본에서 뽑은 값이다. 이 문서에 적은 값은 그 값의 실측 예시다.

## 1. 기능 지도

| 기능 ID | 기능 | 누가 · 어디서 | TYPE | 데이터 | 표시 |
|---|---|---|---|---|---|
| F-NAV-001 | 상단 메뉴 | 유저 · 모든 화면 | FUNC · REG | A · B | [확인] |
| F-NAV-002 | ☰ 모바일 메뉴 접기 · 펴기 | 유저 · 좁은 창 | FUNC · UI | A | [확인] 마크업 / 브라우저는 미실행(D-5) |
| F-NAV-003 | 빵 부스러기 | 유저 · 홈 아닌 화면 | FUNC · REG | A | [확인] |
| F-NAV-004 | 푸터(소셜 링크 · 푸터 문구) | 유저 · 모든 화면 | FUNC · REG | A · B | [확인] |
| F-NAV-005 | 없는 주소 → 404 화면 | 유저 | FUNC | A | [확인] |
| F-NAV-006 | 끝 슬래시 없는 주소 → 301 보정 | 유저 | FUNC | A | [확인] |
| F-NAV-007 | 문서 제목(`<title>`) | 유저 · 검색엔진 | FUNC · REG | A · B | [확인] |
| F-HOME-001 | 히어로(제목 · 소개 · CTA) | 유저 · `/` | FUNC · REG | A · B | [확인] |
| F-HOME-002 | 프로모 영역 | 유저 · `/` | FUNC · REG | A · B | [확인] |
| F-HOME-003 | 추천 섹션 1 · 2 · 3 | 유저 · `/` | FUNC · REG | A · B | [확인] |
| F-BREAD-001 | 빵 목록 | 유저 · `/breads/` | FUNC · REG | A · B | [확인] |
| F-BREAD-002 | 빵 목록 쪽 나눔 | 유저 · `/breads/?page=` | FUNC | B | [확인] · Q-2 · Q-6 |
| F-BREAD-003 | 빵 상세 | 유저 · `/breads/<slug>/` | FUNC · REG | A · B | [확인] |
| F-LOC-001 | 매장 목록 | 유저 · `/locations/` | FUNC · REG | A | [확인] |
| F-LOC-002 | 매장 상세(영업시간 · 주소 · 지도) | 유저 · `/locations/<slug>/` | FUNC · REG | A | [확인] |
| F-LOC-003 | 「지금 영업 중」 표시 | 유저 · 매장 상세 | FUNC | A | [확인] · Q-1 |
| F-BLOG-001 | 블로그 목록 | 유저 · `/blog/` | FUNC · REG | A · B | [확인] |
| F-BLOG-002 | 태그 모음 | 유저 · `/blog/` | FUNC | A · B | [확인] · Q-8 |
| F-BLOG-003 | 태그별 글 보기 | 유저 · `/blog/tags/<tag>/` | FUNC | A | [확인] |
| F-BLOG-004 | 없는 태그 · 빈 태그 주소 처리 | 유저 · `/blog/tags/…` | FUNC · INT | A | [확인] · Q-9 |
| F-BLOG-005 | 블로그 글 상세 | 유저 · `/blog/<slug>/` | FUNC · REG | A · B | [확인] |
| F-GALLERY-001 | 갤러리 | 유저 · `/gallery/` | FUNC · REG | A · B | [확인] |
| F-PAGE-001 | 일반 페이지(About) | 유저 · `/about/` | FUNC · REG | A | [확인] |
| F-PAGE-002 | 본문 블록 렌더링(제목 · 문단 · 그림 · 인용 · 임베드) | 유저 · 본문 있는 모든 화면 | FUNC | B | [확인] 코드 / 임베드는 데이터에 없음 |
| F-FORM-001 | 문의 폼 보기 | 유저 · `/contact-us/` | FUNC · REG | A | [확인] |
| F-FORM-002 | 문의 보내기(정상) | 유저 · `/contact-us/` POST | FUNC · INT | A | [확인] |
| F-FORM-003 | 문의 보내기(입력 오류) | 유저 · `/contact-us/` POST | FUNC | A | [확인] · Q-5 |
| F-SEARCH-001 | 사이트 검색 | 유저 · 헤더 검색창 · `/search/?q=` | FUNC · REG | A | [확인] · Q-3 |
| F-SEARCH-002 | 빈 검색어 · 결과 없음 | 유저 · `/search/` | FUNC | A | [확인] |
| F-SEARCH-003 | 검색 결과 쪽 나눔(10개) | 유저 · `/search/?q=&page=` | FUNC | B | [확인] 코드 · Q-2 · Q-7 |
| F-SEARCH-004 | 검색어 기록 | 시스템 · DB | FUNC | A | [확인] · D-6 |
| F-SEO-001 | 사이트맵 | 검색엔진 · `/sitemap.xml` | FUNC · REG | A · B | [확인] |
| F-API-001 | 페이지 목록 API | 외부 시스템 · `/api/v2/pages/` | FUNC · REG | A | [확인] |
| F-API-002 | 페이지 상세 API | 외부 시스템 · `/api/v2/pages/<id>/` | FUNC · REG | A | [확인] |
| F-API-003 | 경로로 페이지 찾기 API | 외부 시스템 · `/api/v2/pages/find/` | FUNC | A | [확인] |
| F-API-004 | 이미지 API | 외부 시스템 · `/api/v2/images/` | FUNC · REG | A | [확인] |
| F-API-005 | 문서 API | 외부 시스템 · `/api/v2/documents/` | FUNC · REG | A | [확인] |
| F-DATA-001 | 테이블별 데이터 수 보존 | 시스템 · DB | REG | A | [확인] |
| F-DATA-002 | 페이지 트리 · URL · 공개 상태 보존 | 시스템 · DB | REG | A | [확인] |
| F-DATA-003 | 이미지 원본 파일 제공 | 유저 · 외부 · `/media/…` | FUNC | A | [확인] |
| F-ADMIN-001 | 편집자 화면 로그인 요구 | 편집자 · `/admin/` | FUNC | A | [확인] |
| F-ADMIN-002 | 편집자 화면 기본 진입(스모크) | 편집자 · `/admin/…` | FUNC | A · B | [확인] · D-1 보전 |
| F-ENV-001 | 목표 판 설치 | 시스템 | FUNC | - | 업그레이드 후에만 통과 |
| F-ENV-002 | 설정 검사 · 마이그레이션 무오류 | 시스템 | FUNC | A | [확인] · Q-11 |

합계 44개(유저 화면 31 · 외부 API 5 · 데이터 3 · 편집자 2 · 환경 2 · 시스템 1).

## 2. 공통 데이터 구축

### 2.1 원천 A — 원본 데이터(실측 요약)

| 대상 | 값 |
|---|---|
| 사이트 | `127.0.0.1:8000`, 기본 사이트, 루트 `/home/` (HomePage) |
| 메뉴에 나오는 페이지(`show_in_menus`) | `/breads/ · /locations/ · /blog/ · /gallery/ · /contact-us/ · /about/` (6개, 트리 순) |
| 빵 11 | 게시 시각 모두 2019-02-10 13:00:21.882 ~ 23.169로 서로 다름 → 최신순 정렬이 흔들리지 않는다. 재료 연결 0건 |
| 매장 6 | slug와 제목이 다르다(예: `new-york` → 「Hof」, `london` → 「Vik」, `wellington` → 「Selfoss」). 영업시간 행 42, 요일 코드 `MON TUES WED THUR FRI SAT SUN` |
| 블로그 6 | 태그 8종(baking dessert fermentation fire grain sandwich soda yeast), 저자 4명 |
| 이미지 37 | 컬렉션 Root 6 · Bakeries 11 · BreadPage Images 13 · Other 7. API 이미지 ID는 8부터 |
| 문의 폼 | 받는 이 `us@example.com`, 보내는 이 `you@example.com`, 제목 `Contact message from Wagtail Demo site`, 필드 5 |
| 검색어 기록 | 3건(chocolate · london · circus) |
| 본문 블록(fixture 기준) | paragraph 24 · image 9 · heading 3 · block_quote 1 · embed 0 |

A 구축 흐름: 원본 `bakerydemodb` → 복사 → `migrate`(원본 판에선 할 일 없음) → 미디어 폴더 복사본을 `MEDIA_ROOT`로 → `update_index`. 모든 테스트가 트랜잭션 안에서 돌고 롤백된다.

### 2.2 원천 B — Factory 목록과 의존 관계

```
site_b (Fixture: 루트 Page → 새 HomePage → 사이트 b.testserver — A와 같은 DB, 롤백)
 ├─ BreadsIndexFactory ── BreadPageFactory ─┬─ CountryFactory      (get_or_create: name)
 │                                          ├─ BreadTypeFactory    (get_or_create: title)
 │                                          └─ BreadIngredientFactory* (옵션: ingredients=[…])
 ├─ LocationsIndexFactory ── LocationPageFactory ── 옵션 hours="weekly"(7행) | hours=[(day, open, close, closed)…]
 ├─ BlogIndexFactory ── BlogPageFactory ─┬─ PeopleFactory (authors=[…], 최소 1명)
 │                                       └─ 옵션 tags=["yeast", …]
 ├─ GalleryPageFactory ── CollectionFactory ── ImageFactory* (Pillow로 만든 작은 PNG)
 ├─ StandardPageFactory
 ├─ FormPageFactory ── FormFieldFactory* (기본: 원본과 같은 5필드)
 └─ FooterTextFactory (스니펫, 사이트 공통)
```

| Factory | 기본값(최소한으로 유효한 공개 페이지) | 자주 쓰는 재정의 | 제약 |
|---|---|---|---|
| 모든 페이지 Factory | `title="<종류> n"`, slug 자동, `live=True`, 부모에 `add_child` 후 publish | `live=False`(비공개), `show_in_menus`, `first_published_at`, `title`, `seo_title` | 부모 종류 제약(`parent_page_types`)을 지킨다 |
| BreadPageFactory | 이미지 없음, origin · bread_type 없음 | `origin__name`, `bread_type__title`, `ingredients`, `body` | - |
| LocationPageFactory | `address="1 Test St"`, `lat_long="64.1,-21.9"`, 영업시간 없음 | `hours`, `lat_long`, `title` | `lat_long`은 「숫자,숫자」 정규식 |
| BlogPageFactory | 저자 1명, 태그 없음, `date_published` 2019-01-01 | `authors`, `tags`, `date_published`, `subtitle` | 저자 최소 1명(InlinePanel `min_num=1`) |
| ImageFactory | 10×10 PNG, `title="img n"` | `collection`, `title` | 파일은 tmp `MEDIA_ROOT`에만 |
| FormPageFactory | 원본과 같은 5필드 · 주소 · 제목 | `form_fields` | - |

\* 표시는 다른 Factory 안에서만 쓰는 보조 Factory. 새 조건은 Factory를 늘리지 말고 재정의로 만든다(TEST_DESIGN §4.2).

### 2.3 공통 데이터 구축 흐름

```
① 초기 상태: tests/settings.py(메일 locmem · MEDIA 복사본 · DEBUG=False) + DB 복사본 + (B면 site_b)
② 사전 데이터: A면 없음 | B면 인덱스 → 자식 페이지 → 연관(원산지 · 저자 · 태그 · 영업시간 · 이미지)
③ 입력 구성: 케이스 표의 URL · 쿼리 · 폼 값 · 고정 시각
④ 기대 결과: A면 golden 파일 | B면 케이스 표의 기대값
```

---

## 3. 기능별 체크리스트

### NAV — 공통 탐색

#### F-NAV-001 상단 메뉴

| 항목 | 내용 |
|---|---|
| 목적 | 어느 화면에서든 주요 섹션으로 간다 |
| 사전 조건 | 기본 사이트의 루트 페이지가 있다 |
| 입력 | 아무 화면 GET |
| 실행 행동 | 화면을 연다 |
| 기대 결과 | `#main-navigation > ul > li`에 루트의 자식 중 **공개 + 메뉴 표시** 페이지가 트리 순으로 나온다. 지금 섹션(현재 URL이 그 페이지 URL로 시작)에 `active` 클래스 |
| 데이터 | Page(`live`, `show_in_menus`, `url_path`), Site.root_page |
| 구축 흐름 | A: 그대로 / B: empty_site → 섹션 페이지 3개(메뉴 표시 2 · 숨김 1 · 비공개 1) |
| 코드 | `base/templatetags/navigation_tags.py:41-57` · `templates/tags/top_menu.html` · `includes/header.html` |
| 연계 | F-DATA-002(트리), INT-1(공개 상태) |
| 표시 | [확인] · 하위 메뉴 마크업은 Q-10 |

| 예정 테스트 ID | 종류 | 입력 → 기대 | 근거 |
|---|---|---|---|
| T-NAV-001-FUNC-001 | 정상(A) | `/` → `Breads · Locations · Blog · Gallery · Contact Us · About` | 실측 |
| T-NAV-001-FUNC-002 | 정상(A) | `/breads/anpan/` → 「Breads」 항목만 `active` | 현재 URL 접두 규칙 |
| T-NAV-001-FUNC-003 | 상태(B) | 메뉴 숨김 · 비공개 페이지 → 메뉴에 없다 | `live().in_menu()` |
| T-NAV-001-FUNC-004 | 경계(B) | 메뉴 표시 페이지 0개 → `<ul>`이 비어 있고 화면은 200 | 빈 목록 |
| T-NAV-001-REG-001 | 회귀(A) | 공개 페이지 30개에서 메뉴(글자 · active) = golden | 화면 전체 |

#### F-NAV-002 ☰ 모바일 메뉴 접기 · 펴기

| 항목 | 내용 |
|---|---|
| 목적 | 좁은 창에서 메뉴를 접었다 편다 |
| 사전 조건 | 창 너비 < 768px(Bootstrap 3 기준) — 브라우저 확인은 미실행(D-5) |
| 입력 | ☰ 버튼(`.navbar-toggle`, `data-target="#main-navigation"`) 클릭 |
| 실행 행동 | 처음 열기 → 클릭 → 다시 클릭 |
| 기대 결과 | 처음엔 메뉴가 안 보인다 → 클릭하면 보이고 `aria-expanded="true"` → 다시 클릭하면 접힌다 |
| 데이터 | A |
| 구축 흐름 | 브라우저 테스트는 미실행(D-5). 마크업(`T-NAV-002-FUNC-001`)과 템플릿 · `static/js` 무변경(D-3 · D-4)으로 지킨다 |
| 코드 | `includes/header.html` · `base.html:42-43`(jQuery · bootstrap.js) · `static/js/` |
| 연계 | D-4(JS 교체 여부) |
| 표시 | [확인] 마크업 · JS 파일 / 브라우저 동작은 미실행(D-5) |

| 예정 테스트 ID | 종류 | 입력 → 기대 | 근거 |
|---|---|---|---|
| T-NAV-002-UI-001 | 정상 | 375px 창, 클릭 1회 → 메뉴 6항목 보임 | 교안 「유지할 기능」 |
| T-NAV-002-UI-002 | 정상 | 클릭 2회 → 다시 접힘 | 토글 |
| T-NAV-002-UI-003 | 경계 | 1280px 창 → 버튼 안 보이고 메뉴는 늘 보임 | 반응형 |
| T-NAV-002-FUNC-001 | 정상(HTML) | `/` 마크업에 버튼 · 대상 id · `aria-expanded="false"` 가 있다 | 브라우저 없이도 도는 최소 보증 |

#### F-NAV-003 빵 부스러기

| 항목 | 내용 |
|---|---|
| 목적 | 지금 위치와 상위 경로를 보여 준다 |
| 사전 조건 | 홈보다 깊은 페이지 |
| 입력 | 페이지 GET |
| 기대 결과 | 깊이 2(홈) 이하는 목록 없음. 그 밖은 `Home` + 상위들(링크) + 마지막은 링크 없는 `active` |
| 데이터 · 구축 | A |
| 코드 | `navigation_tags.py:80-92` · `templates/tags/breadcrumbs.html` |
| 표시 | [확인] |

| 예정 테스트 ID | 종류 | 입력 → 기대 | 근거 |
|---|---|---|---|
| T-NAV-003-FUNC-001 | 경계 | `/` → 빵 부스러기 없음 | depth ≤ 2 |
| T-NAV-003-FUNC-002 | 경계+ | `/breads/` → `Home · Breads`(Breads는 링크 없음) | depth 3 |
| T-NAV-003-FUNC-003 | 정상 | `/breads/anpan/` → `Home · Breads · Anpan`, Breads만 링크 | depth 4 |
| T-NAV-003-FUNC-004 | 상태 | `/search/?q=bread` → 빵 부스러기 없음(페이지가 아닌 뷰) | `self` 없음 |

#### F-NAV-004 푸터

| 항목 | 내용 |
|---|---|
| 목적 | 소셜 링크와 저작권 문구를 모든 화면에 보여 준다 |
| 기대 결과 | 링크 3개(`github.com/wagtail/wagtail` · `twitter.com/wagtailcms` · `wagtail.org`), `.copyright`에 첫 FooterText 본문 |
| 데이터 | FooterText(스니펫, 1건, 리치텍스트) |
| 구축 흐름 | A / B: FooterTextFactory 0건 · 2건 |
| 코드 | `includes/footer.html` · `navigation_tags.py:95-101` · `base/include/footer_text.html` |
| 표시 | [확인] |

| 예정 테스트 ID | 종류 | 입력 → 기대 | 근거 |
|---|---|---|---|
| T-NAV-004-FUNC-001 | 정상(A) | `/` → 문구 `Copyright The Wagtail Bakery , 2019. All rights reserved. "If you read a lot you're well read / If you eat a lot you're well bread."` | 실측 |
| T-NAV-004-FUNC-002 | 누락(B) | FooterText 0건 → `.copyright` 빈 문자열, 화면 200 | `first() is None` 분기 |
| T-NAV-004-FUNC-003 | 경계+(B) | 2건 → 첫 건(id 순)만 | `first()` |
| T-NAV-004-FUNC-004 | 정상(A) | 소셜 링크 3개 href | 실측 |
| T-NAV-004-REG-001 | 회귀(A) | 공개 페이지 30개 모두 같은 푸터 문구 | INT-6 |

#### F-NAV-005 없는 주소 → 404

| 항목 | 내용 |
|---|---|
| 기대 결과 | 상태 404, `h1 Page not found`, `h2 Sorry, this page could not be found.`, 제목 `Wagtail demo bakery`. DEBUG=False에서만(테스트 환경) |
| 코드 | `templates/404.html` · Wagtail serve |
| 표시 | [확인] |

| 예정 테스트 ID | 종류 | 입력 → 기대 | 근거 |
|---|---|---|---|
| T-NAV-005-FUNC-001 | 비정상 | `/nope/` → 404 + 문구 | 실측 |
| T-NAV-005-FUNC-002 | 비정상 | `/breads/nope/` → 404 | 실측(깊은 경로) |
| T-NAV-005-FUNC-003 | 상태(A) | 비공개로 바꾼 빵 상세 → 404 | 공개 상태 |
| T-NAV-005-REG-001 | 회귀(A) | 404 화면 전체 = golden | D-3 |

#### F-NAV-006 끝 슬래시 보정

| 예정 테스트 ID | 종류 | 입력 → 기대 | 근거 |
|---|---|---|---|
| T-NAV-006-FUNC-001 | 정상 | `/breads` → 301 `/breads/` | 실측 |
| T-NAV-006-FUNC-002 | 정상 | `/search?q=bread` → 301 `/search/?q=bread`(쿼리 유지) | 실측. 헤더 검색창이 `/search`로 보낸다 |

코드: Django `APPEND_SLASH`(CommonMiddleware) · `includes/header.html`(검색 폼 action). 표시 [확인].

#### F-NAV-007 문서 제목

| 항목 | 내용 |
|---|---|
| 기대 결과 | `<title>` 안 글자(공백 정리 후) = `Wagtail demo bakery` + (`seo_title`이 있으면 그것, 없으면 `title`). 검색 화면 제목은 `T-SEARCH-001-REG-001`(화면 전체)이 지킨다 |
| 코드 | `includes/head.html:11-22` · `search/search_results.html:3` |
| 구축 흐름 | A / B: `seo_title` 있는 페이지 1개 |

| 예정 테스트 ID | 종류 | 입력 → 기대 | 근거 |
|---|---|---|---|
| T-NAV-007-FUNC-001 | 정상(A) | `/` → `Wagtail demo bakery Home` | 실측 |
| T-NAV-007-FUNC-002 | 정상(B) | `seo_title="SEO X"` → 제목에 `SEO X`, `title` 아님 | 분기 |
| T-NAV-007-REG-001 | 회귀(A) | 공개 페이지 30개 제목 = golden | |

### HOME — 홈 `/`

#### F-HOME-001 히어로

| 항목 | 내용 |
|---|---|
| 기대 결과 | `h1 Welcome to the Wagtail Bakery!`, 소개 문구(`.home-hero p.lead`), CTA `Learn more about Wagtail` → `/about/`. CTA 링크가 비면 링크 없이 글자만. 배경 그림은 `fill-1920x600` 렌디션 |
| 데이터 | HomePage(`hero_text` 필수, `hero_cta` 필수, `hero_cta_link` 선택, `image` 선택) |
| 구축 흐름 | A / B: `site_b`의 HomePage 값 재정의 |
| 코드 | `base/models.py:134-283` · `templates/base/home_page.html` |

| 예정 테스트 ID | 종류 | 입력 → 기대 | 근거 |
|---|---|---|---|
| T-HOME-001-FUNC-001 | 정상(A) | `/` → h1 · CTA href `/about/` | 실측 |
| T-HOME-001-FUNC-002 | 누락(B) | `hero_cta_link=None` → CTA 글자만, `<a class=hero-cta-link>` 없음 | 템플릿 분기 |
| T-HOME-001-FUNC-003 | 누락(B) | `image=None` → 화면 200, CTA 글자만 | [확인] 회귀 위험 지점 |
| T-HOME-001-REG-001 | 회귀(A) | 홈 화면 전체 = golden(히어로 · 프로모 · 추천 섹션) | D-3 |

#### F-HOME-002 프로모

| 항목 | 내용 |
|---|---|
| 기대 결과 | 그림 · 제목 · 글 중 하나라도 있으면 `.promo`에 `h3`(지금 `Our most excellent bread`)와 글. 셋 다 없으면 `.promo` 비어 있음 |
| 코드 | `home_page.html` promo 블록 |

| 예정 테스트 ID | 종류 | 입력 → 기대 | 근거 |
|---|---|---|---|
| T-HOME-002-FUNC-001 | 정상(A) | `h3 Our most excellent bread` | 실측 |
| T-HOME-002-FUNC-002 | 누락(B) | 셋 다 빈 값 → `.promo` 안에 요소 없음 | `if` 분기 |
| T-HOME-002-FUNC-003 | 경계(B) | 제목만 있음 → `h3` 나오고 화면 200(그림 없음) | 부분 입력 |

#### F-HOME-003 추천 섹션 1 · 2 · 3

| 항목 | 내용 |
|---|---|
| 기대 결과 | 섹션 n이 지정되면 제목 `h2`와 그 페이지의 **공개 자식**을 트리 순으로 섹션1 최대 4 · 섹션2 최대 3(소개 15단어) · 섹션3 최대 6개 |
| 실측 | 1 `Breads`: Anadama · Anpan · Appam · Arepa / 2 `Locations`: Hof · Reykjavik · Vik / 3 `Blog`: Tracking Wild Yeast · Bread and Circuses · The Great Icelandic Baking Show · The Joy of (Baking) Soda · The Greatest Thing Since Sliced Bread · Desserts with Benefits |
| 구축 흐름 | A / B: 인덱스 + 자식 n개(경계용) |
| 코드 | `home_page.html` · 각 인덱스의 `children()` |
| 연계 | INT-1 · INT-2 |

| 예정 테스트 ID | 종류 | 입력 → 기대 | 근거 |
|---|---|---|---|
| T-HOME-003-FUNC-001 | 정상(A) | 세 섹션 제목 · 항목 = 실측 | parametrize(섹션, 기대 목록) |
| T-HOME-003-FUNC-002 | 경계(B) | 섹션1 자식 4개 → 4개 | slice 4 |
| T-HOME-003-FUNC-003 | 경계+(B) | 섹션1 자식 5개 → 앞 4개 | |
| T-HOME-003-FUNC-004 | 경계−(B) | 섹션3 자식 5개 → 5개 | slice 6 |
| T-HOME-003-FUNC-005 | 상태(B) | 자식 중 비공개 1개 → 빠짐 | `live()` |
| T-HOME-003-FUNC-006 | 누락(B) | 섹션 미지정 → 그 섹션 `h2` 없음 | `if` |
| T-HOME-003-FUNC-007 | 정상(B) | 섹션2 소개 20단어 → 15단어 + `…` | `truncatewords:15` |

### BREAD — 빵

#### F-BREAD-001 빵 목록

| 항목 | 내용 |
|---|---|
| 기대 결과 | `h1 Breads`, 소개, 카드마다 그림(180×180) · 이름 · `Origin` · `Type`. 공개 빵만 **최근 게시순** |
| 실측 순서 | Bolani · Black bread · Bhakri · Bazin · Bammy · Baguette · Bagel · Arepa · Appam · Anpan · Anadama |
| 데이터 | BreadPage(`first_published_at`, origin FK, bread_type FK) |
| 코드 | `breads/models.py:150-215` · `breads/breads_index_page.html` |

| 예정 테스트 ID | 종류 | 입력 → 기대 | 근거 |
|---|---|---|---|
| T-BREAD-001-FUNC-001 | 정상(A) | `/breads/` → 11개, 순서 = 실측 | |
| T-BREAD-001-FUNC-002 | 상태(B) | 비공개 1개 → 목록에 없다 | `live()` |
| T-BREAD-001-FUNC-003 | 누락(B) | origin · type 없음 → 그 줄 없이 카드만 | `if` |
| T-BREAD-001-FUNC-004 | 경계(B) | 빵 0개 → 카드 0, 화면 200 | 빈 목록 |
| T-BREAD-001-REG-001 | 회귀(A) | 빵 목록 화면 전체 = golden | D-3 |

#### F-BREAD-002 빵 목록 쪽 나눔

| 항목 | 내용 |
|---|---|
| 기대 결과 | 한 쪽 12개. `?page=`가 숫자가 아니거나 비면 1쪽, 범위 밖(`0` · `-1` · `999`)은 마지막 쪽(Q-2). 쪽 나눔 줄은 항목이 2개 이상이면 나온다(Q-6) |
| 구축 흐름 | B: BreadsIndex + 빵 n개(게시 시각을 1분씩 다르게) |
| 코드 | `breads/models.py:195-206` · `includes/pagination.html` |

| 예정 테스트 ID | 종류 | 빵 수 · `?page=` → 쪽 · 항목 수 | 근거 |
|---|---|---|---|
| T-BREAD-002-FUNC-001 | 경계 | 12 · 없음 → 1쪽 · 12 | 한 쪽 꽉 참 |
| T-BREAD-002-FUNC-002 | 경계+ | 13 · `2` → 2쪽 · 1 | 경계 직후 |
| T-BREAD-002-FUNC-003 | 경계− | 11 · 없음 → 1쪽 · 11, 쪽 줄 `previous · 1 (current) · next` | 실측(A와 같은 모양) |
| T-BREAD-002-FUNC-004 | 비정상 | 13 · `abc` → 1쪽 · 12 | PageNotAnInteger |
| T-BREAD-002-FUNC-005 | 비정상 | 13 · `999` → 2쪽 · 1 | EmptyPage |
| T-BREAD-002-FUNC-006 | 경계 | 13 · `0` → 2쪽 · 1 | 0은 EmptyPage [확인: 원본 A에서 `0` → 마지막 쪽] |
| T-BREAD-002-FUNC-007 | 누락 | 13 · `` → 1쪽 · 12 | 빈 값 |
| T-BREAD-002-FUNC-008 | 경계 | 1 · 없음 → 쪽 줄 없음 | `paginator.count > 1` (Q-6) |
| T-BREAD-002-FUNC-009 | 정상 | 13 · 1쪽 → 쪽 링크 href `?page=&page=2` + next `?page=2` | Q-6 원본 그대로 |
| T-BREAD-002-FUNC-010 | 경계 | 11 · 없음 → 쪽 줄 `previous · 1 (current) · next` | Q-6: 쪽이 하나여도 나온다 |

#### F-BREAD-003 빵 상세

| 항목 | 내용 |
|---|---|
| 기대 결과 | `h1` 이름, 그림(width-500), 소개, 본문, `Origin` · `Type` · `Ingredients`(있을 때만) |
| 실측 | `/breads/anpan/` → Origin `Japan`, Type `Sweet bun`, 재료 없음 |
| 코드 | `breads/models.py:86-147` · `breads/bread_page.html` |
| 연계 | F-PAGE-002 |

| 예정 테스트 ID | 종류 | 입력 → 기대 | 근거 |
|---|---|---|---|
| T-BREAD-003-FUNC-001 | 정상(A) | `/breads/anpan/` → 위 실측 | |
| T-BREAD-003-FUNC-002 | 정상(B) | 재료 2개 → `Ingredients` 아래 2개 | 원본 데이터엔 재료 0건 |
| T-BREAD-003-FUNC-003 | 누락(B) | 재료 · 원산지 · 종류 없음 → 세 제목 모두 없음 | `if` |
| T-BREAD-003-FUNC-004 | 정상(A) | 줄바꿈 들어간 원산지(`Bhakri`: `India\nPakistan`) 표시 = golden | 데이터 특이값 |
| T-BREAD-003-REG-001 | 회귀(A) | 빵 11개 상세 추출 = golden | |

### LOC — 매장

#### F-LOC-001 매장 목록

| 항목 | 내용 |
|---|---|
| 기대 결과 | 공개 매장을 **제목 순**: Akranes · Hof · Höfn · Reykjavik · Selfoss · Vik. 카드마다 그림 · 제목 · 주소 · `Map` 링크 `https://google.com/maps/?q=<lat_long>` |
| 코드 | `locations/models.py:86-124` · `locations/locations_index_page.html` |

| 예정 테스트 ID | 종류 | 입력 → 기대 | 근거 |
|---|---|---|---|
| T-LOC-001-FUNC-001 | 정상(A) | 순서 · 6개 = 실측 | 비ASCII 제목(Höfn) 정렬 포함 |
| T-LOC-001-FUNC-002 | 정상(A) | Akranes의 Map href `…?q=64.3214253,-22.0674947` | 실측 |
| T-LOC-001-FUNC-003 | 상태 | 비공개 매장 → 목록에 없다 | `live()` (A 복사본에서 하나 unpublish, 롤백) |
| T-LOC-001-REG-001 | 회귀(A) | 매장 목록 화면 전체 = golden | D-3 |

#### F-LOC-002 매장 상세

| 항목 | 내용 |
|---|---|
| 기대 결과 | `h1` 제목, 소개, `Opening hours` 아래 7줄 `요일 : 여는 시각 - 닫는 시각` 또는 `요일 : Closed`, `Address`(줄바꿈 → `<br>`/`<p>`), 본문, 지도 스크립트에 lat · lng |
| 실측 | Reykjavik: `MON : 9 a.m. - 6 p.m.` · `TUES : 9 a.m. - 8 p.m.` · `WED : 6 a.m. - 6 p.m.` · `THUR : 9 a.m. - 10 p.m.` · `FRI : 9 a.m. - 6 p.m.` · `SAT : 9 a.m. - 1 p.m.` · `SUN : Closed`, 주소 `Laugavegur 36, 101 Reykjavík, Iceland` |
| 데이터 | LocationOperatingHours(day 4자 이하 코드, opening/closing 선택, closed bool), `lat_long` 정규식 |
| 코드 | `locations/models.py:19-83, 127-209` · `locations/location_page.html` |

| 예정 테스트 ID | 종류 | 입력 → 기대 | 근거 |
|---|---|---|---|
| T-LOC-002-FUNC-001 | 정상(A) | Reykjavik 영업시간 7줄 = 실측(공백 정리 후) | |
| T-LOC-002-FUNC-002 | 정상(A) | 지도 스크립트 `lat: 64.144018`, `lng:  -21.950953`(쉼표 뒤 공백이 그대로 남는다) | `split(",")` [확인] 데이터 |
| T-LOC-002-FUNC-003 | 누락(B) | 영업시간 0행 → `Opening hours` 제목 없음 | `if` |
| T-LOC-002-FUNC-004 | 경계(B) | 여는 시각만 있고 닫는 시각 없음 → `9 a.m. -` | 템플릿 분기 |
| T-LOC-002-REG-001 | 회귀(A) | 매장 6개 상세 = golden | |

#### F-LOC-003 「지금 영업 중」 표시

| 항목 | 내용 |
|---|---|
| 목적 | 방문 시각 기준으로 열었는지 알려 준다 |
| 입력 | 서버 시각(테스트에서 고정), 매장 |
| 기대 결과 | 오늘 요일 행이 있고 `여는 시각 ≤ 지금 ≤ 닫는 시각`이면 `This location is currently open`, 아니면 `Sorry, this location is currently closed`. **화 · 목은 늘 closed**(Q-1) |
| 구축 흐름 | A + `frozen_now`(시각 고정). 매장 Reykjavik |
| 코드 | `locations/models.py:185-197` · `location_page.html:20-27` |
| 표시 | [확인] [버그의심] Q-1 — 고치지 않는다 |

| 예정 테스트 ID | 종류 | 고정 시각(Reykjavik) → 기대 | 근거 |
|---|---|---|---|
| T-LOC-003-FUNC-001 | 정상 | 2026-12-07(월) 12:00 → open | 실측 |
| T-LOC-003-FUNC-002 | 경계 | 월 09:00 → open | `opening_time__lte` 포함 |
| T-LOC-003-FUNC-003 | 경계− | 월 08:59 → closed | 실측 |
| T-LOC-003-FUNC-004 | 경계 | 월 18:00 → open | `closing_time__gte` 포함 |
| T-LOC-003-FUNC-005 | 경계+ | 월 18:01 → closed | 실측 |
| T-LOC-003-FUNC-006 | 상태 | 일 12:00(`closed` 행) → closed | 실측 |
| T-LOC-003-FUNC-007 | 버그의심 고정 | 화 12:00 → closed | Q-1 실측 |
| T-LOC-003-FUNC-008 | 버그의심 고정 | 목 12:00 → closed | Q-1 실측 |

### BLOG — 블로그

#### F-BLOG-001 블로그 목록

| 항목 | 내용 |
|---|---|
| 기대 결과 | 공개 글을 `date_published` 최신순. 카드마다 그림 · 제목 · 소개 15단어 · 날짜 · 저자(쉼표) |
| 실측 순서 | The Great Icelandic Baking Show(2019-03-21) · Desserts with Benefits(02-24) · Bread and Circuses(02-14) · The Joy of (Baking) Soda(02-08) · The Greatest Thing Since Sliced Bread(02-02) · Tracking Wild Yeast(01-12) |
| 코드 | `blog/models.py:133-216` · `blog/blog_index_page.html` |

| 예정 테스트 ID | 종류 | 입력 → 기대 | 근거 |
|---|---|---|---|
| T-BLOG-001-FUNC-001 | 정상(A) | 순서 = 실측 | |
| T-BLOG-001-FUNC-002 | 정상(A) | 「The Joy of (Baking) Soda」 저자 `Lightnin' Hopkins, Roberta Johnson` | 다중 저자 |
| T-BLOG-001-FUNC-003 | 누락(B) | `date_published=None` → 두 글 모두 나오고, 정렬 위치 = golden(SQLite 기준) | NULL 정렬 |
| T-BLOG-001-FUNC-004 | 경계(B) | 글 0개 → 「없음」 분기 문구 = golden, 화면 200 | `{% else %}` |
| T-BLOG-001-REG-001 | 회귀(A) | 블로그 목록 화면 전체 = golden | D-3 |

#### F-BLOG-002 태그 모음

| 항목 | 내용 |
|---|---|
| 기대 결과 | 블로그 목록 위에 자식 글들의 태그를 중복 없이 이름순, 링크 `/blog/tags/<slug>`(끝 슬래시 없음, Q-8) |
| 실측 | baking · dessert · fermentation · fire · grain · sandwich · soda · yeast |
| 코드 | `blog/models.py:110-121, 213-216` |

| 예정 테스트 ID | 종류 | 입력 → 기대 | 근거 |
|---|---|---|---|
| T-BLOG-002-FUNC-001 | 정상(A) | 8개 · 순서 · href = 실측 | |
| T-BLOG-002-FUNC-002 | 경계(B) | 태그 없는 글만 → 태그 목록 `<ul>` 없음 | `if` |
| T-BLOG-002-FUNC-003 | 정상(B) | 두 글이 같은 태그 → 한 번만 | `set` |

#### F-BLOG-003 태그별 글 보기

| 예정 테스트 ID | 종류 | 입력 → 기대 | 근거 |
|---|---|---|---|
| T-BLOG-003-FUNC-001 | 정상(A) | `/blog/tags/baking/` → 200, `Viewing all blog posts by baking`, 글 1개(The Greatest Thing Since Sliced Bread) | 실측 |
| T-BLOG-003-FUNC-002 | 정상(A) | `/blog/tags/yeast/` → 3개, 트리 순 = golden | 정렬 지정 없음 → 트리 순 |
| T-BLOG-003-FUNC-003 | 정상(A) | `/blog/tags/baking` → 301 `/blog/tags/baking/` | Q-8 실측 |
| T-BLOG-003-REG-001 | 회귀(A) | `/blog/tags/yeast/` 화면 전체 = golden | D-3 |

코드 `blog/models.py:181-198`(RoutablePage 라우트). 표시 [확인].

#### F-BLOG-004 없는 태그 · 빈 태그 주소

| 예정 테스트 ID | 종류 | 입력 → 기대 | 근거 |
|---|---|---|---|
| T-BLOG-004-FUNC-001 | 비정상 | `/blog/tags/nosuchtag/` → 302 `/blog/` | 실측 |
| T-BLOG-004-INT-001 | 비정상 | 위를 따라가면 블로그 목록에 `There are no blog posts tagged with "nosuchtag"` | Q-9: 메시지는 다음 화면에 |
| T-BLOG-004-FUNC-002 | 누락 | `/blog/tags/` → 302 `/blog/`, 메시지 없음 | 실측 |
| T-BLOG-004-FUNC-003 | 비정상 | `/blog/tags/BAKING/` → 302 + 메시지(대소문자 구분) | 실측 |
| T-BLOG-004-FUNC-004 | 비정상 | `/blog/tags/a b/` → 404 | 라우트 정규식 `[\w-]+` 실측 |
| T-BLOG-004-REG-001 | 회귀(A) | 안내 메시지가 있는 블로그 목록 화면 전체 = golden | D-3 |

#### F-BLOG-005 블로그 글 상세

| 항목 | 내용 |
|---|---|
| 기대 결과 | 히어로(그림 있으면 배경) + `h1` · 부제, 소개, 저자(아바타 50×50 · 이름), 날짜, 본문, 태그 버튼(`/blog/tags/<slug>`) |
| 실측 | `/blog/wild-yeast/` → 저자 `Roberta Johnson`, 태그 `yeast` · `fermentation` |
| 코드 | `blog/models.py:51-131` · `blog/blog_page.html` · `base/include/header-hero.html` |

| 예정 테스트 ID | 종류 | 입력 → 기대 | 근거 |
|---|---|---|---|
| T-BLOG-005-FUNC-001 | 정상(A) | 위 실측 | |
| T-BLOG-005-FUNC-002 | 누락(B) | 그림 없음 → 히어로 없이 `h1` · 부제 | `header-hero.html` 분기 |
| T-BLOG-005-FUNC-003 | 누락(B) | 태그 · 날짜 없음 → 그 부분 없음 | |
| T-BLOG-005-REG-001 | 회귀(A) | 글 6개 상세 = golden | |

### GALLERY — 갤러리

#### F-GALLERY-001 갤러리

| 항목 | 내용 |
|---|---|
| 기대 결과 | 지정 컬렉션의 그림을 285×200 렌디션으로, 그림마다 캡션 = 그림 제목 |
| 실측 | 컬렉션 `Bakeries`, 11장, 캡션 `Breads 1` · `Breads 2` · `Breads 3` … |
| 코드 | `base/models.py:286-327` · `base/templatetags/gallery_tags.py` · `templates/tags/gallery.html`(정의 안 된 `{{ image.title }}`은 빈 글자) |

| 예정 테스트 ID | 종류 | 입력 → 기대 | 근거 |
|---|---|---|---|
| T-GALLERY-001-FUNC-001 | 정상(A) | 11장 · 캡션 = golden | 실측 |
| T-GALLERY-001-FUNC-002 | 누락(B) | 컬렉션 미지정 → 그림 0, 화면 200 | [확인] |
| T-GALLERY-001-FUNC-003 | 경계(B) | 빈 컬렉션 → 그림 0, 화면 200 | |
| T-GALLERY-001-FUNC-004 | 정상(B) | 그림 2장인 컬렉션 → 2장 | |
| T-GALLERY-001-REG-001 | 회귀(A) | 갤러리 화면 전체 = golden | D-3 |

### PAGE — 일반 페이지 · 본문 블록

#### F-PAGE-001 일반 페이지(About)

| 예정 테스트 ID | 종류 | 입력 → 기대 | 근거 |
|---|---|---|---|
| T-PAGE-001-FUNC-001 | 정상(A) | `/about/` → 200, `h1 About` | 실측 |
| T-PAGE-001-REG-001 | 회귀(A) | About 화면 전체(본문 블록 포함) = golden | D-3 |

코드 `base/models.py:106-131` · `base/standard_page.html` · `base/include/header.html`.

#### F-PAGE-002 본문 블록 렌더링

| 항목 | 내용 |
|---|---|
| 기대 결과 | 블록 종류마다 정해진 마크업: 제목(h2/h3/h4 크기 선택), 문단(리치텍스트), 그림(렌디션 + 캡션 + 출처), 인용(글 + 인용자), 임베드(외부 HTML) |
| 데이터 | 원본 데이터엔 임베드 0 → B에서 만든다. 임베드는 **외부 호출을 막고** 가짜 응답을 쓴다 |
| 코드 | `base/blocks.py` · `templates/blocks/*.html` |
| 연계 | HOME · BREAD · LOC · BLOG · GALLERY · PAGE · FORM 상세 화면 전부 |

| 예정 테스트 ID | 종류 | 입력(StandardPage body) → 기대 | 근거 |
|---|---|---|---|
| T-PAGE-002-FUNC-001 | 정상 | heading `size=h2` → `h2` | |
| T-PAGE-002-FUNC-008 | 정상 | heading `size=h3` → `h3` | |
| T-PAGE-002-FUNC-009 | 정상 | heading `size=h4` → `h4` | |
| T-PAGE-002-FUNC-002 | 누락 | heading `size` 빈 값 → 아무 태그도 그리지 않는다 | [확인] 템플릿에 else 없음 |
| T-PAGE-002-FUNC-003 | 정상 | paragraph `<p><b>x</b></p>` → 굵은 글자 그대로 | |
| T-PAGE-002-FUNC-004 | 정상 | image + caption + attribution → 그림 · 두 글자 | |
| T-PAGE-002-FUNC-005 | 누락 | image만(캡션 없음) → 그림 + 캡션 줄은 구분자 `-`만 | [확인] `{{caption}} - {{attribution}}` |
| T-PAGE-002-FUNC-006 | 정상 | block_quote(text, attribute_name) → 인용문 · 인용자 | |
| T-PAGE-002-FUNC-007 | 정상 | embed(가짜 oEmbed) → 임베드 HTML | 외부 호출 금지 |

### FORM — 문의

#### F-FORM-001 문의 폼 보기

| 항목 | 내용 |
|---|---|
| 기대 결과 | 필드 5개를 순서대로: `subject`(text, 필수) · `your_name`(text, 필수) · `your_email`(email, 필수, 기본값 `you@example.com`) · `purpose`(select: Comment · Question · Feedback, 필수) · `body`(textarea, 필수). 필수 표시 `*`, CSRF 토큰, 제출 버튼 |
| 코드 | `base/models.py:330-377` · `base/form_page.html` |

| 예정 테스트 ID | 종류 | 입력 → 기대 | 근거 |
|---|---|---|---|
| T-FORM-001-FUNC-001 | 정상(A) | 필드 이름 · 종류 · 순서 · `required` 속성 = 위. 단 `purpose`(select)에는 `required` 속성이 없다(서버 검증만) | 실측 |
| T-FORM-001-FUNC-002 | 정상(A) | purpose 옵션 3개 | 실측 |
| T-FORM-001-REG-001 | 회귀(A) | 문의 폼 화면 전체 = golden(CSRF 값만 정규화) | D-3 |

#### F-FORM-002 문의 보내기(정상)

| 항목 | 내용 |
|---|---|
| 입력 | `subject=Hi, your_name=Kim, your_email=kim@example.com, purpose=Comment, body=hello` |
| 기대 결과 | 200, 감사 화면 `h1 Contact Us` + `Thanks! We've received your message and will get back to you shortly.`, 제출 1건 저장, 메일 1통: 제목 `Contact message from Wagtail Demo site`, 받는 이 `us@example.com`, 보내는 이 `you@example.com`, 본문 `Subject: Hi\nYour Name: Kim\nYour Email: kim@example.com\nPurpose: Comment\nBody: hello` |
| 구축 흐름 | A + 롤백 + 메일 locmem |
| 코드 | Wagtail `AbstractEmailForm` · `base/form_page_landing.html` |
| 표시 | [확인] |

| 예정 테스트 ID | 종류 | 입력 → 기대 | 근거 |
|---|---|---|---|
| T-FORM-002-FUNC-001 | 정상 | 위 입력 → 감사 화면 문구 | 실측 |
| T-FORM-002-INT-001 | 정상 | 같은 제출 → 제출 저장 +1 · 메일 1통 내용 = 위 | 화면 ↔ 메일 ↔ 저장 |
| T-FORM-002-FUNC-002 | 경계 | 각 필드 1글자 → 정상 처리 | 최소 길이 |
| T-FORM-002-FUNC-003 | 경계 | subject 255자 → 정상 | singleline 최대 255 [확인] |
| T-FORM-002-FUNC-004 | 정상 | 한글 · 이모지 본문 → 메일 본문에 그대로 | 인코딩 |
| T-FORM-002-REG-001 | 회귀(A) | 감사 화면 전체 = golden | D-3 |

#### F-FORM-003 문의 보내기(입력 오류)

| 예정 테스트 ID | 종류 | 입력 → 기대 | 근거 |
|---|---|---|---|
| T-FORM-003-FUNC-001 | 누락 | 빈 POST → 200, 폼 다시, `This field is required.` **1개**(subject만), 저장 0 · 메일 0 | Q-5 실측 |
| T-FORM-003-FUNC-002 | 비정상 | `your_email=not-an-email`(나머지 정상) → 200, 오류 문구 **없음**, 저장 0 · 메일 0 | Q-5 실측 |
| T-FORM-003-FUNC-003 | 비정상 | `purpose=Other`(목록 밖) → 저장 0 · 메일 0 | 선택지 검증 |
| T-FORM-003-FUNC-004 | 누락 | subject만 빈 값 → 오류 문구 1개 | Q-5 |
| T-FORM-003-FUNC-005 | 권한 | CSRF 토큰 없이 POST(`enforce_csrf_checks=True`) → 403 | Django CSRF |
| T-FORM-003-FUNC-006 | 경계+ | subject 256자 → 저장 0, `Ensure this value has at most 255 characters (it has 256).` 보임 | subject 오류는 보인다(Q-5) |

### SEARCH — 검색

#### F-SEARCH-001 사이트 검색

| 항목 | 내용 |
|---|---|
| 입력 | 헤더 검색창(`/search` GET `q`) 또는 `/search/?q=` |
| 기대 결과 | 공개된 블로그 · 빵 · 매장 중 검색어와 맞는 페이지를 목록으로(그 밖 종류는 안 나온다, Q-3). `You searched for “q”`, 결과마다 링크 · `search_description` |
| 실측 | `bread` → Bagel · Black bread · Bread and Circuses · The Great Icelandic Baking Show · The Joy of (Baking) Soda · The Greatest Thing Since Sliced Bread / `Reykjavik` → Reykjavik / `anpan` → Anpan / `about` → Tracking Wild Yeast / `gallery` → 0 |
| 구축 흐름 | A + `search_index`(update_index) |
| 코드 | `search/views.py` · `search/search_results.html` · 각 모델 `search_fields` |

| 예정 테스트 ID | 종류 | `q` → 기대 결과 제목 목록 | 근거 |
|---|---|---|---|
| T-SEARCH-001-FUNC-001 | 정상 | `bread` → 위 6개(순서 포함) | parametrize 케이스 표 |
| T-SEARCH-001-FUNC-002 | 정상 | `Reykjavik` → 1개 | 매장 |
| T-SEARCH-001-FUNC-003 | 정상 | `anpan`(소문자) → Anpan | 대소문자 무시 |
| T-SEARCH-001-FUNC-004 | 상태 | `gallery` · `contact` → 0개 | Q-3 |
| T-SEARCH-001-FUNC-005 | 상태 | 빵 하나 unpublish 후 그 이름 → 0개 | INT-1 |
| T-SEARCH-001-FUNC-006 | 비정상 | `<script>alert(1)</script>` → 날 태그가 화면에 없다(결과가 없으면 검색어 자체를 안 보인다) | [확인] |
| T-SEARCH-001-REG-001 | 회귀 | 검색어 20개 표(golden)의 결과 목록 | 판 올림 뒤 검색 엔진 차이 감지 |

#### F-SEARCH-002 빈 검색어 · 결과 없음

| 예정 테스트 ID | 종류 | 입력 → 기대 | 근거 |
|---|---|---|---|
| T-SEARCH-002-FUNC-001 | 누락 | `/search/` → 200, `h1 Search results`, 결과 없음 | 실측 |
| T-SEARCH-002-FUNC-002 | 누락 | `?q=` → 위와 같음, 검색어 기록 안 함 | `if search_query` |
| T-SEARCH-002-FUNC-003 | 상태 | `?q=zzzzqqq` → 결과 없음 문구(= golden) | `elif search_query` 분기 |

#### F-SEARCH-003 검색 결과 쪽 나눔

| 항목 | 내용 |
|---|---|
| 기대 결과 | 한 쪽 10개. 숫자 아님 → 1쪽, 범위 밖 → 마지막 쪽. 화면에 쪽 링크 없음(Q-7) |
| 구축 흐름 | B: 이름에 `rye`가 든 빵 21개 → `update_index` |

| 예정 테스트 ID | 종류 | 결과 수 · `page` → 항목 수 | 근거 |
|---|---|---|---|
| T-SEARCH-003-FUNC-001 | 경계 | 10 · 없음 → 10 | |
| T-SEARCH-003-FUNC-002 | 경계+ | 11 · `2` → 1 | |
| T-SEARCH-003-FUNC-003 | 비정상 | 21 · `x` → 10(1쪽) | PageNotAnInteger |
| T-SEARCH-003-FUNC-004 | 비정상 | 21 · `99` → 1(3쪽) | EmptyPage |
| T-SEARCH-003-FUNC-005 | 경계 | 0 · `2` → 0, 200 | 빈 결과 쪽 [확인] |
| T-SEARCH-003-FUNC-006 | 상태 | 결과 11개 → 화면에 `page=` 링크 없음 | Q-7 |

#### F-SEARCH-004 검색어 기록 (D-6)

| 예정 테스트 ID | 종류 | 입력 → 기대 | 근거 |
|---|---|---|---|
| T-SEARCH-004-FUNC-001 | 정상 | `?q=london` → 검색어 `london`의 오늘 조회 수 +1 | `Query.get().add_hit()` |
| T-SEARCH-004-FUNC-002 | 누락 | `?q=` → 기록 변화 없음 | |
| T-SEARCH-004-FUNC-003 | 정상 | 처음 쓰는 검색어 `Brand New Term` → 소문자로 기록 1 | |

판 올림 뒤 위치가 `wagtail.contrib.search_promotions`로 바뀐다 → 테스트는 compat을 거쳐 조회한다.

### SEO — 사이트맵

#### F-SEO-001 사이트맵

| 예정 테스트 ID | 종류 | 입력 → 기대 | 근거 |
|---|---|---|---|
| T-SEO-001-FUNC-001 | 정상(A) | `/sitemap.xml` → 200 XML, `<loc>` 30개, 첫 항목 `http://127.0.0.1:8000/` | 실측(루트 제외 공개 페이지) |
| T-SEO-001-FUNC-002 | 상태(B) | 비공개 페이지 → `<loc>`에 없다 | INT-1 |
| T-SEO-001-REG-001 | 회귀(A) | `<loc>` 목록 = golden(`lastmod` 제외) | |

### API — 외부 연동

공통: JSON, 원본 응답과 완전히 같다(D-2: 새 키 · 형식 변화도 실패). 목록 기본 20개, 최대 20.

#### F-API-001 페이지 목록

| 예정 테스트 ID | 종류 | 입력 → 기대 | 근거 |
|---|---|---|---|
| T-API-001-FUNC-001 | 정상 | `/api/v2/pages/` → 200, `meta.total_count=30`, items 20개, item 키 `id · meta · title`, meta 키 `type · detail_url · html_url · slug · first_published_at · locale` 포함 | 실측 |
| T-API-001-FUNC-002 | 경계 | `?limit=20&offset=20` → 10개 | 실측 |
| T-API-001-FUNC-003 | 경계+ | `?limit=21` → 400 `{"message": "limit cannot be higher than 20"}` | 실측 |
| T-API-001-FUNC-004 | 경계 | `?limit=2&offset=30` → items 0, total 30 | 실측 |
| T-API-001-FUNC-005 | 비정상 | `?limit=abc` → 400 `limit must be a positive integer` | 실측 |
| T-API-001-FUNC-006 | 정상 | `?type=breads.BreadPage` → total 11 | 실측 |
| T-API-001-FUNC-007 | 비정상 | `?type=nope.Nope` → 400 `type doesn't exist` | 실측 |
| T-API-001-FUNC-008 | 정상 | `?search=bread` → total 6 | 실측 |
| T-API-001-FUNC-009 | 정상 | `?child_of=<빵 목록 id>` → total 11 | 실측(id 3) |
| T-API-001-FUNC-010 | 상태 | 빵 하나 unpublish → total 29 | INT-1 |
| T-API-001-REG-001 | 회귀 | 모든 쪽의 items(id · title · meta) = golden/api | |

#### F-API-002 페이지 상세

| 예정 테스트 ID | 종류 | 입력 → 기대 | 근거 |
|---|---|---|---|
| T-API-002-FUNC-001 | 정상 | Anpan(id 35) → 200, 키 `id · meta · title`, meta 키 `type · detail_url · html_url · slug · show_in_menus · seo_title · search_description · first_published_at · alias_of · parent · locale` | 실측 |
| T-API-002-FUNC-002 | 비정상 | `/api/v2/pages/99999/` → 404 `{"message": "No Page matches the given query."}` | 실측 |
| T-API-002-REG-001 | 회귀 | 공개 페이지 30개 상세 = golden/api | |

`api_fields`를 정의한 모델이 없어서 `?fields=*`에도 추가 필드가 없다 [확인].

#### F-API-003 경로로 찾기

| 예정 테스트 ID | 종류 | 입력 → 기대 | 근거 |
|---|---|---|---|
| T-API-003-FUNC-001 | 정상 | `/api/v2/pages/find/?html_path=/breads/anpan/` → 302 `http://127.0.0.1:8000/api/v2/pages/35/` | 실측 |
| T-API-003-FUNC-002 | 비정상 | 없는 경로 → 404 | [확인] |

#### F-API-004 이미지

| 예정 테스트 ID | 종류 | 입력 → 기대 | 근거 |
|---|---|---|---|
| T-API-004-FUNC-001 | 정상 | `/api/v2/images/` → total 37, 첫 id 8, item meta 키 `type · detail_url · tags · download_url` | 실측 |
| T-API-004-FUNC-002 | 정상 | `/api/v2/images/8/` → 키 `id · meta · title · width · height` | 실측 |
| T-API-004-FUNC-003 | 비정상 | `/api/v2/images/1/` → 404 | 실측 |
| T-API-004-REG-001 | 회귀 | 37개 id · title · width · height = golden | |

#### F-API-005 문서

| 예정 테스트 ID | 종류 | 입력 → 기대 | 근거 |
|---|---|---|---|
| T-API-005-FUNC-001 | 경계 | `/api/v2/documents/` → 200, total 0, items `[]` | 실측(빈 목록) |

### DATA — 데이터 보존

#### F-DATA-001 테이블별 수

| 예정 테스트 ID | 종류 | 기대 | 근거 |
|---|---|---|---|
| T-DATA-001-REG-001 | 회귀 | 페이지 31(공개 31) · 이미지 37 · 문서 0 · 사이트 1 · 원산지 25 · 빵 종류 18 · 재료 5 · People 4 · FooterText 1 · 저자 연결 8 · 태그 연결 12 · 영업시간 42 · 폼 필드 5 · 컬렉션별 이미지(Root 6 · Bakeries 11 · BreadPage Images 13 · Other 7) · 검색어 기록 3 | CONTEXT §1.3 · 실측. 업그레이드 뒤 「migrate한 복사본」이 이 수와 같아야 한다(C3) |

#### F-DATA-002 페이지 트리 · URL · 공개 상태

| 예정 테스트 ID | 종류 | 기대 | 근거 |
|---|---|---|---|
| T-DATA-002-REG-001 | 회귀 | 페이지 31개(루트 포함) `(url_path, 종류, live, show_in_menus, depth)` = golden | CONTEXT §1.2 · 실측 |
| T-DATA-002-REG-002 | 회귀 | 페이지별 본문 블록 종류 · 순서 = golden | StreamField 이관 검증 |

#### F-DATA-003 이미지 원본 파일 제공

| 예정 테스트 ID | 종류 | 입력 → 기대 | 근거 |
|---|---|---|---|
| T-DATA-003-FUNC-001 | 정상 | 이미지 37개의 원본 파일이 `MEDIA_ROOT`에 있다 | [확인] |
| T-DATA-003-FUNC-002 | 정상 | API `download_url` 37개가 가리키는 파일이 `MEDIA_ROOT`에 있다 | 미디어 제공은 DEBUG 전용이라 HTTP 대신 파일로 확인 |

### ADMIN — 편집자 화면 (D-1)

| 예정 테스트 ID | 기능 | 종류 | 입력 → 기대 | 근거 |
|---|---|---|---|---|
| T-ADMIN-001-FUNC-001 | F-ADMIN-001 | 권한 | 로그인 없이 `/admin/` → 302 `/admin/login/?next=/admin/` | 실측 |
| T-ADMIN-001-FUNC-002 | F-ADMIN-001 | 권한 | 로그인 없이 `/django-admin/` → 302 `/django-admin/login/?next=/django-admin/` | [확인] |
| T-ADMIN-002-FUNC-001 | F-ADMIN-002 | 정상 | 슈퍼유저 로그인 → `/admin/` 200 | D-1 보전 |
| T-ADMIN-002-FUNC-002 | F-ADMIN-002 | 정상 | 페이지 탐색기(홈 하위) 200, 자식 6개 표시 | D-1 |
| T-ADMIN-002-FUNC-003 | F-ADMIN-002 | 정상 | Anpan 편집 화면 200, 제목 값 `Anpan` | 패널 정의 변경 지점 |
| T-ADMIN-002-FUNC-005 | F-ADMIN-002 | 정상 | `/admin/breads/country/` 200, Japan · France 보임 | modeladmin(판 올림 뒤에도 같은 주소) |
| T-ADMIN-002-FUNC-006 | F-ADMIN-002 | 정상 | `/admin/breads/breadtype/` 200, Sweet bun · Flatbread 보임 | 〃 |
| T-ADMIN-002-FUNC-007 | F-ADMIN-002 | 정상 | `/admin/breads/breadingredient/` 200 | 〃 |
| T-ADMIN-002-FUNC-008 | F-ADMIN-002 | 정상 | `/admin/base/people/` 200, Roberta · Olivia 보임 | 〃 |
| T-ADMIN-002-FUNC-009 | F-ADMIN-002 | 정상 | `/admin/base/footertext/` 200 | 〃 |
| T-ADMIN-002-FUNC-004 | F-ADMIN-002 | 권한 | 일반 사용자(관리 권한 없음) 로그인 → 302 `/admin/login/?next=/admin/` | [확인] golden |

### ENV — 실행 환경

| 예정 테스트 ID | 기능 | 입력 → 기대 | 근거 |
|---|---|---|---|
| T-ENV-001-FUNC-001 | F-ENV-001 | 파이썬 `3.12.*`, `wagtail 8.1.*`, `Django 6.*` | C1. **업그레이드 전에는 실패가 정상** → 마커 `target_only`로 원본 실행에서 제외하고 보고서에 「미실행(원본)」으로 적는다 |
| T-ENV-002-FUNC-001 | F-ENV-002 | `manage.py check` 오류 0 | 두 판 공통 |
| T-ENV-002-FUNC-002 | F-ENV-002 | `makemigrations --check --dry-run` 변경 없음 | 원본은 실패(Q-11) → `target_only`, 새 판에서 맞춘다 |
| T-ENV-002-FUNC-003 | F-ENV-002 | 원본 DB 복사본에 `migrate` 성공 | 업그레이드 경로 |

---

## 4. 연계 동작 · 데이터 정합성

| ID | 연계 | 관련 기능 | 검증 테스트 | 근거 |
|---|---|---|---|---|
| INT-1 | **공개 상태 하나가 여섯 곳에 동시에 반영**: 빵 하나를 unpublish하면 빵 목록 · 홈 추천 · 검색 · API 목록 · 사이트맵에서 빠지고 상세는 404 | F-BREAD-001 · F-HOME-003 · F-SEARCH-001 · F-API-001 · F-SEO-001 · F-NAV-005 | `T-BREAD-001-INT-001`(다대다 마커 6개, parametrize로 6곳 확인) | 모든 목록이 `live()` |
| INT-2 | 홈 추천 섹션은 인덱스 페이지의 `children()`을 그대로 쓴다: 인덱스 자식 순서가 바뀌면 홈도 바뀐다 | F-HOME-003 · F-BREAD-001 · F-LOC-001 · F-BLOG-001 | `T-HOME-003-INT-001` | `home_page.html` · 각 `children()` |
| INT-3 | 글의 태그 → 블로그 목록 태그 모음 → 태그별 보기가 같은 집합 | F-BLOG-002 · F-BLOG-003 · F-BLOG-005 | `T-BLOG-002-INT-001` | `get_tags` · `get_child_tags` · `get_posts` |
| INT-4 | 문의 제출 → 감사 화면 + 저장 + 메일이 한 번에 | F-FORM-002 | `T-FORM-002-INT-001` | AbstractEmailForm |
| INT-5 | 안내 메시지는 다음에 그려지는 화면에 한 번 나온다 | F-BLOG-004 · 모든 화면(`includes/messages.html`) | `T-BLOG-004-INT-001` | Q-9 |
| INT-6 | 푸터 문구(스니펫) 하나가 모든 화면에 | F-NAV-004 | `T-NAV-004-REG-001`(30개 화면) | `get_footer_text` |
| INT-7 | 콘텐츠를 고치면 검색 결과에 반영(색인 신호) | F-SEARCH-001 · F-BREAD-003 | `T-SEARCH-001-INT-001`: B에서 빵 제목 변경 + publish → 새 제목으로 검색됨 | Wagtail 색인 신호 [확인] 저장만으로 반영 |
| INT-8 | 메뉴 · 빵 부스러기 · 사이트맵 · API `html_url`이 모두 같은 페이지 트리 · 사이트 설정에서 나온다 | F-NAV-001 · F-NAV-003 · F-SEO-001 · F-API-001 · F-DATA-002 | `T-DATA-002-INT-001`: API `html_url` 집합 = 사이트맵 `<loc>` 집합 | Site · Page 트리 |

INT 테스트 ID는 각 연계의 **주 기능** 아래 번호를 쓰고, 마커에는 관련 기능을 모두 적는다(CLAUDE.md §4.1).

## 5. 의심 동작 · 확인 안 된 동작

- 의심 동작 Q-1 ~ Q-10의 원본은 [CONTEXT.md §2.2](CONTEXT.md). 이 문서의 테스트는 **원본 동작 그대로** 고정한다(Q-1 화 · 목 closed, Q-5 오류 문구 없음, Q-6 쪽 줄 · 링크 모양 등).
- 1단계에서 [미확인]을 모두 원본으로 실행해 확정했다(REVIEW_LOG 1단계). 기준점(`baseline-tests`) 뒤에는 이 문서를 바꾸지 않는다(`harness.py check`가 막는다).

## 6. 최종 검토

| 점검 | 결과 |
|---|---|
| 누락 | `urls.py`의 모든 경로(`django-admin/` · `admin/` · `documents/` · `search/` · `sitemap.xml` · `api/v2/` · `__debug__/` · Wagtail 페이지)와 페이지 종류 10개(Home · Standard · Gallery · Form · BreadsIndex · Bread · LocationsIndex · Location · BlogIndex · Blog), 템플릿 태그 6개(`get_site_root` · `top_menu` · `top_menu_children` · `breadcrumbs` · `get_footer_text` · `gallery`), 블로그 라우트 2개를 기능에 대응시켰다. 대응 안 한 것: `/documents/<id>/`(문서 0건 → F-API-005로 「없음」만 고정), `__debug__` · `test404/500` · `favicon`(DEBUG 전용, Q-4), `load_initial_data` 명령(개발 도구) |
| 중복 | 기능 ID 44개, 같은 동작을 두 기능이 갖지 않는다. 공통 동작(공개 상태 · 본문 블록)은 F-PAGE-002 · INT-1로 한 곳에 모았다 |
| ID 규칙 | 모든 ID가 `^F-[A-Z]+-\d{3}$` · `^T-[A-Z]+-\d{3}-(FUNC|INT|REG|UI)-\d{3}$`를 따르고, DOMAIN은 CLAUDE.md §4.2 사전 안에 있다. 테스트 ID의 앞 번호는 주 기능 번호와 같다 |
| 데이터 구축 가능성 | A는 원본 DB 복사본으로 모두 가능. B 조건(빵 13 · 검색 결과 21 · 임베드 · 영업시간 일부 누락 · 저자 없음 금지)은 §2.2 Factory 재정의로 모두 만들 수 있다. 외부 의존(임베드 oEmbed · Google 지도)은 호출하지 않고 HTML만 본다 |
| 커버리지 | 쪽 나눔 · 영업 시각 · 메뉴/추천 개수 · API limit에 경계 · 경계± 케이스, 폼 · API · 태그에 비정상 · 누락, 비공개 상태는 INT-1로 6곳 일괄, 권한은 CSRF · 편집자 로그인. 성능(PERF)은 이번 목표(동작 보존)에 넣지 않았다 |
| 결정 반영 | D-1 보전 → F-ADMIN-002 실행, D-2 원본 그대로 → API 완전 일치, D-3 화면 무변경 → REG 전체 구조 비교 · 템플릿 변경 금지, D-4 → 프런트 그대로, D-5 → UI 미실행, D-6 보존 → F-SEARCH-004 (CONTEXT §3.4) |
