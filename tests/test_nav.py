"""NAV — 공통 탐색 (FEATURE_CHECKLIST §3 NAV)."""
import pytest

from tests.support import factories as f
from tests.support import golden
from tests.support.asserts import assert_redirect, get, page, public_urls
from tests.support.cases import case
from tests.support.html import soup, text, texts

MENU = "#main-navigation > ul > li > a"


# ---------------------------------------------------------------- F-NAV-001 상단 메뉴
@pytest.mark.feature("F-NAV-001")
@pytest.mark.parametrize("c", [
    case("T-NAV-001-FUNC-001", url="/", why="실측",
         expect=["Breads", "Locations", "Blog", "Gallery", "Contact Us", "About"]),
])
def test_menu_items(c, client):
    # Given: 원본 사이트
    # When:  홈을 연다
    # Then:  메뉴 = 공개 + 메뉴 표시 페이지, 트리 순
    assert texts(page(client, c.url), MENU) == c.expect


@pytest.mark.feature("F-NAV-001")
@pytest.mark.parametrize("c", [
    case("T-NAV-001-FUNC-002", url="/breads/anpan/", expect=["Breads"], why="현재 URL 접두 규칙"),
])
def test_menu_active(c, client):
    # Given: 원본 사이트
    # When:  빵 상세를 연다
    # Then:  그 섹션 메뉴만 active
    assert texts(page(client, c.url), "#main-navigation > ul > li.active > a") == c.expect


@pytest.mark.feature("F-NAV-001")
@pytest.mark.parametrize("c", [
    case("T-NAV-001-FUNC-003", children=[("Shown", True, True), ("Hidden", False, True), ("Draft", True, False)],
         expect=["Shown"], why="live().in_menu()"),
    case("T-NAV-001-FUNC-004", children=[], expect=[], why="빈 목록"),
])
def test_menu_filters(c, client_b, site_b):
    # Given: B 사이트에 (제목, 메뉴 표시, 공개) 페이지들
    for title, in_menu, live in c.children:
        f.StandardPageFactory(parent=site_b, title=title, show_in_menus=in_menu, live=live)
    # When:  B 홈을 연다
    # Then:  메뉴는 공개 + 메뉴 표시 페이지만
    assert texts(page(client_b, "/"), MENU) == c.expect


@pytest.mark.feature("F-NAV-001")
@pytest.mark.parametrize("c", [case("T-NAV-001-REG-001", why="공개 페이지 전체의 메뉴")])
def test_menu_all_pages(c, client):
    # Given: 원본 공개 페이지 전부
    # When:  하나씩 연다
    # Then:  페이지별 메뉴(글자 · active)가 원본과 같다
    result = {}
    for url in public_urls():
        doc = page(client, url)
        result[url] = [(text(a), "active" in (a.parent.get("class") or [])) for a in doc.select(MENU)]
    golden.check("nav/menus", result)


# ---------------------------------------------------------------- F-NAV-002 ☰ 모바일 메뉴
@pytest.mark.feature("F-NAV-002")
@pytest.mark.parametrize("c", [
    case("T-NAV-002-FUNC-001", why="브라우저 없이 도는 최소 보증",
         expect={"type": "button", "data-toggle": "collapse", "data-target": "#main-navigation",
                 "aria-expanded": "false", "nav_class": ["collapse", "navbar-collapse"],
                 "scripts": ["/static/js/jquery-1.12.4.min.js", "/static/js/bootstrap.min.js"]}),
])
def test_mobile_menu_markup(c, client):
    # Given: 원본 홈
    doc = page(client, "/")
    # When:  ☰ 버튼과 대상 메뉴 · 스크립트를 읽는다
    button = doc.select_one(".navbar-toggle")
    # Then:  접기 동작에 필요한 마크업과 JS가 원본 그대로
    assert {k: button.get(k) for k in ("type", "data-toggle", "data-target", "aria-expanded")} == {
        k: c.expect[k] for k in ("type", "data-toggle", "data-target", "aria-expanded")}
    assert doc.select_one("#main-navigation").get("class") == c.expect["nav_class"]
    assert [s.get("src") for s in doc.find_all("script") if s.get("src")] == c.expect["scripts"]


@pytest.mark.ui
@pytest.mark.feature("F-NAV-002")
@pytest.mark.parametrize("c", [
    case("T-NAV-002-UI-001", width=375, clicks=1, expect="보임"),
    case("T-NAV-002-UI-002", width=375, clicks=2, expect="접힘"),
    case("T-NAV-002-UI-003", width=1280, clicks=0, expect="버튼 없음 · 메뉴 늘 보임"),
])
def test_mobile_menu_browser(c):
    # Given: 실제 브라우저(c.width px)
    # When:  ☰를 c.clicks번 누른다
    # Then:  c.expect — D-5로 미실행(conftest가 건너뛴다)
    raise NotImplementedError


# ---------------------------------------------------------------- F-NAV-003 빵 부스러기
@pytest.mark.feature("F-NAV-003")
@pytest.mark.parametrize("c", [
    case("T-NAV-003-FUNC-001", url="/", expect=[], why="depth ≤ 2"),
    case("T-NAV-003-FUNC-002", url="/breads/", expect=[("Home", "/"), ("Breads", None)], why="depth 3"),
    case("T-NAV-003-FUNC-003", url="/breads/anpan/",
         expect=[("Home", "/"), ("Breads", "/breads/"), ("Anpan", None)], why="depth 4"),
    case("T-NAV-003-FUNC-004", url="/search/?q=bread", expect=[], why="페이지가 아닌 뷰"),
])
def test_breadcrumbs(c, client):
    # Given: 원본 사이트
    # When:  c.url을 연다
    doc = page(client, c.url)
    # Then:  (글자, 링크) 목록. 마지막은 링크 없음
    got = []
    for li in doc.select("ol.breadcrumb li"):
        a = li.find("a")
        got.append((text(li), a.get("href") if a else None))
    assert got == c.expect


# ---------------------------------------------------------------- F-NAV-004 푸터
FOOTER_TEXT = ('Copyright The Wagtail Bakery , 2019. All rights reserved. '
               '"If you read a lot you\'re well read / If you eat a lot you\'re well bread."')


@pytest.mark.feature("F-NAV-004")
@pytest.mark.parametrize("c", [case("T-NAV-004-FUNC-001", expect=FOOTER_TEXT, why="실측")])
def test_footer_text(c, client):
    # Given: 원본 FooterText 1건
    # When:  홈을 연다
    # Then:  저작권 문구
    assert text(page(client, "/").select_one(".copyright")) == c.expect


@pytest.mark.feature("F-NAV-004")
@pytest.mark.parametrize("c", [
    case("T-NAV-004-FUNC-002", footers=0, expect="", why="first() is None 분기"),
    case("T-NAV-004-FUNC-003", footers=2, expect="FIRST", why="first()"),
])
def test_footer_text_states(c, client):
    # Given: FooterText를 c.footers건으로 바꾼다(롤백됨)
    from bakerydemo.base.models import FooterText
    FooterText.objects.all().delete()
    for body in ["<p>FIRST</p>", "<p>SECOND</p>"][: c.footers]:
        f.FooterTextFactory(body=body)
    # When:  홈을 연다
    # Then:  문구는 비거나 첫 건
    assert text(page(client, "/").select_one(".copyright")) == c.expect


@pytest.mark.feature("F-NAV-004")
@pytest.mark.parametrize("c", [
    case("T-NAV-004-FUNC-004", why="실측",
         expect=["https://github.com/wagtail/wagtail", "https://twitter.com/wagtailcms", "https://wagtail.org/"]),
])
def test_footer_links(c, client):
    # Given/When: 원본 홈
    # Then: 소셜 링크 3개
    assert [a.get("href") for a in page(client, "/").select("footer ul.list-inline a")] == c.expect


@pytest.mark.feature("F-NAV-004")
@pytest.mark.parametrize("c", [case("T-NAV-004-REG-001", expect=FOOTER_TEXT, why="INT-6")])
def test_footer_all_pages(c, client):
    # Given: 원본 공개 페이지 전부
    # When:  하나씩 연다
    # Then:  모두 같은 푸터 문구
    got = {url: text(page(client, url).select_one(".copyright")) for url in public_urls()}
    assert set(got.values()) == {c.expect}, got


# ---------------------------------------------------------------- F-NAV-005 404
@pytest.mark.feature("F-NAV-005")
@pytest.mark.parametrize("c", [
    case("T-NAV-005-FUNC-001", url="/nope/", why="실측"),
    case("T-NAV-005-FUNC-002", url="/breads/nope/", why="깊은 경로"),
])
def test_not_found(c, client):
    # Given: 없는 주소
    # When:  연다
    response = get(client, c.url, status=404)
    # Then:  404 화면 문구
    doc = soup(response)
    assert texts(doc, "h1") == ["Page not found"]
    assert texts(doc, "h2") == ["Sorry, this page could not be found."]


@pytest.mark.feature("F-NAV-005", "F-BREAD-003")
@pytest.mark.parametrize("c", [case("T-NAV-005-FUNC-003", why="공개 상태")])
def test_not_found_unpublished(c, client, page_at, unpublish):
    # Given: 원본 빵 하나를 비공개로
    unpublish(page_at("/breads/anpan/"))
    # When:  그 상세를 연다
    # Then:  404
    get(client, "/breads/anpan/", status=404)


@pytest.mark.feature("F-NAV-005")
@pytest.mark.parametrize("c", [case("T-NAV-005-REG-001", why="D-3 화면 전체")])
def test_not_found_page_html(c, client):
    # Given/When: 없는 주소
    from tests.support.asserts import assert_same_html
    # Then: 404 화면 전체가 원본과 같다
    assert_same_html("404", get(client, "/nope/", status=404))


# ---------------------------------------------------------------- F-NAV-006 끝 슬래시
@pytest.mark.feature("F-NAV-006")
@pytest.mark.parametrize("c", [
    case("T-NAV-006-FUNC-001", url="/breads", expect="/breads/", why="실측"),
    case("T-NAV-006-FUNC-002", url="/search?q=bread", expect="/search/?q=bread", why="쿼리 유지 · 헤더 검색창"),
])
def test_append_slash(c, client):
    # Given/When: 끝 슬래시 없는 주소
    # Then: 301로 슬래시 붙은 주소
    assert_redirect(client.get(c.url), 301, c.expect)


# ---------------------------------------------------------------- F-NAV-007 문서 제목
@pytest.mark.feature("F-NAV-007")
@pytest.mark.parametrize("c", [case("T-NAV-007-FUNC-001", url="/", expect="Wagtail demo bakery Home", why="실측")])
def test_title(c, client):
    # Given/When: 원본 홈
    # Then: <title>
    assert text(page(client, c.url).title) == c.expect


@pytest.mark.feature("F-NAV-007")
@pytest.mark.parametrize("c", [case("T-NAV-007-FUNC-002", seo_title="SEO X", expect="Wagtail demo bakery SEO X")])
def test_title_seo(c, client_b, site_b):
    # Given: seo_title이 있는 B 페이지
    f.StandardPageFactory(parent=site_b, title="Plain", slug="plain", seo_title=c.seo_title)
    # When:  연다
    # Then:  title 대신 seo_title
    assert text(page(client_b, "/plain/").title) == c.expect


@pytest.mark.feature("F-NAV-007")
@pytest.mark.parametrize("c", [case("T-NAV-007-REG-001")])
def test_title_all_pages(c, client):
    # Given/When: 원본 공개 페이지 전부
    # Then: 제목이 원본과 같다
    golden.check("nav/titles", {url: text(page(client, url).title) for url in public_urls()})
