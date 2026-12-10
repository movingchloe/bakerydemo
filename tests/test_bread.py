"""BREAD — 빵 (FEATURE_CHECKLIST §3 BREAD)."""
import pytest

from tests.support import factories as f
from tests.support.asserts import assert_same_html, get, page, public_urls
from tests.support.cases import case
from tests.support.html import text, texts

ORIGINAL_ORDER = ["Bolani", "Black bread", "Bhakri", "Bazin", "Bammy", "Baguette", "Bagel",
                  "Arepa", "Appam", "Anpan", "Anadama"]


# ---------------------------------------------------------------- F-BREAD-001 빵 목록
@pytest.mark.feature("F-BREAD-001")
@pytest.mark.parametrize("c", [case("T-BREAD-001-FUNC-001", expect=ORIGINAL_ORDER, why="실측, 최근 게시순")])
def test_list(c, client):
    # Given/When: 원본 빵 목록
    # Then: 11개, 최근 게시순
    assert texts(page(client, "/breads/"), ".bread-list-item h2") == c.expect


@pytest.mark.feature("F-BREAD-001")
@pytest.mark.parametrize("c", [
    case("T-BREAD-001-FUNC-002", breads=[("Live", True), ("Draft", False)], expect=["Live"], why="live()"),
    case("T-BREAD-001-FUNC-004", breads=[], expect=[], why="빈 목록"),
])
def test_list_states(c, client_b, site_b):
    # Given: B 빵 목록에 (제목, 공개) 빵들
    index = f.BreadsIndexFactory(parent=site_b)
    for title, live in c.breads:
        f.BreadPageFactory(parent=index, title=title, live=live)
    # When:  B 빵 목록을 연다
    # Then:  공개 빵만
    assert texts(page(client_b, "/breads/"), ".bread-list-item h2") == c.expect


@pytest.mark.feature("F-BREAD-001")
@pytest.mark.parametrize("c", [
    case("T-BREAD-001-FUNC-003", origin=None, kind=None, expect=[], why="origin · type 없음"),
])
def test_list_meta_missing(c, client_b, site_b):
    # Given: 원산지 · 종류가 없는 빵
    index = f.BreadsIndexFactory(parent=site_b)
    f.BreadPageFactory(parent=index, title="Plain", origin=c.origin, bread_type=c.kind)
    # When:  B 빵 목록을 연다
    # Then:  카드는 있고 메타 줄은 없다
    doc = page(client_b, "/breads/")
    assert texts(doc, ".bread-list-item h2") == ["Plain"]
    assert texts(doc, ".bread-meta li") == c.expect


@pytest.mark.feature("F-BREAD-001")
@pytest.mark.parametrize("c", [case("T-BREAD-001-REG-001", why="D-3 화면 전체")])
def test_list_html(c, client):
    # Given/When: 원본 빵 목록
    # Then: 화면 전체가 원본과 같다
    assert_same_html("breads", get(client, "/breads/"))


@pytest.mark.feature("F-BREAD-001", "F-HOME-003", "F-SEARCH-001", "F-API-001", "F-SEO-001", "F-NAV-005")
@pytest.mark.parametrize("c", [case("T-BREAD-001-INT-001", why="INT-1: 공개 상태 하나가 여섯 곳에")])
def test_unpublish_everywhere(c, client, page_at, unpublish):
    # Given: 원본 빵 Anpan을 비공개로
    anpan = page_at("/breads/anpan/")
    unpublish(anpan)
    # When:  여섯 곳을 본다
    listing = texts(page(client, "/breads/"), ".bread-list-item h2")
    home = texts(page(client, "/"), ".feature-1 h3")
    search = texts(page(client, "/search/?q=anpan"), "main a")
    api = get(client, "/api/v2/pages/?type=breads.BreadPage").json()
    sitemap = get(client, "/sitemap.xml").content.decode()
    detail = client.get("/breads/anpan/")
    # Then:  어디에도 없다
    assert "Anpan" not in listing
    assert "Anpan" not in home
    assert "Anpan" not in search
    assert api["meta"]["total_count"] == 10
    assert "/breads/anpan/" not in sitemap
    assert detail.status_code == 404


# ---------------------------------------------------------------- F-BREAD-002 쪽 나눔
@pytest.mark.feature("F-BREAD-002")
@pytest.mark.parametrize("c", [
    case("T-BREAD-002-FUNC-001", n=12, page=None, expect=(1, 12), why="경계: 한 쪽 꽉 참"),
    case("T-BREAD-002-FUNC-002", n=13, page="2", expect=(2, 1), why="경계 직후"),
    case("T-BREAD-002-FUNC-003", n=11, page=None, expect=(1, 11), why="경계 직전(원본과 같은 수)"),
    case("T-BREAD-002-FUNC-004", n=13, page="abc", expect=(1, 12), why="PageNotAnInteger"),
    case("T-BREAD-002-FUNC-005", n=13, page="999", expect=(2, 1), why="EmptyPage → 마지막 쪽(Q-2)"),
    case("T-BREAD-002-FUNC-006", n=13, page="0", expect=(2, 1), why="0도 EmptyPage(Q-2)"),
    case("T-BREAD-002-FUNC-007", n=13, page="", expect=(1, 12), why="빈 값 → 1쪽"),
])
def test_pagination(c, client_b, site_b):
    # Given: B 빵 목록에 빵 n개
    index = f.BreadsIndexFactory(parent=site_b)
    for _ in range(c.n):
        f.BreadPageFactory(parent=index)
    # When:  ?page=c.page 로 연다
    url = "/breads/" if c.page is None else f"/breads/?page={c.page}"
    doc = page(client_b, url)
    # Then:  (현재 쪽, 항목 수)
    current = text(doc.select_one(".pagination li.active span"))
    assert (int(current.split()[0]), len(doc.select(".bread-list-item"))) == c.expect


@pytest.mark.feature("F-BREAD-002")
@pytest.mark.parametrize("c", [
    case("T-BREAD-002-FUNC-008", n=1, expect=[], why="paginator.count > 1 일 때만 쪽 줄(Q-6)"),
    case("T-BREAD-002-FUNC-010", n=11, expect=["previous", "1 (current)", "next"], why="쪽 하나여도 쪽 줄(Q-6)"),
])
def test_pagination_bar(c, client_b, site_b):
    # Given: B 빵 목록에 빵 n개
    index = f.BreadsIndexFactory(parent=site_b)
    for _ in range(c.n):
        f.BreadPageFactory(parent=index)
    # When:  빵 목록을 연다
    # Then:  쪽 나눔 줄의 글자
    assert texts(page(client_b, "/breads/"), ".pagination li") == c.expect


@pytest.mark.feature("F-BREAD-002")
@pytest.mark.parametrize("c", [case("T-BREAD-002-FUNC-009", n=13, expect=["?page=&page=2", "?page=2"], why="Q-6 쪽 번호 링크 모양 그대로 + next")])
def test_pagination_link(c, client_b, site_b):
    # Given: 빵 13개
    index = f.BreadsIndexFactory(parent=site_b)
    for _ in range(c.n):
        f.BreadPageFactory(parent=index)
    # When:  1쪽을 연다
    # Then:  2쪽 링크 href
    hrefs = [a.get("href") for a in page(client_b, "/breads/").select(".pagination li.page-item a[href]")]
    assert hrefs == c.expect


# ---------------------------------------------------------------- F-BREAD-003 빵 상세
@pytest.mark.feature("F-BREAD-003")
@pytest.mark.parametrize("c", [
    case("T-BREAD-003-FUNC-001", url="/breads/anpan/", expect=["Origin Japan", "Type Sweet bun"], why="실측"),
])
def test_detail(c, client):
    # Given/When: 원본 빵 상세
    doc = page(client, c.url)
    # Then: 제목 · 메타
    assert texts(doc, "h1") == ["Anpan"]
    assert [text(li) for li in doc.select(".bread-meta li")] == c.expect


@pytest.mark.feature("F-BREAD-003")
@pytest.mark.parametrize("c", [
    case("T-BREAD-003-FUNC-002", origin="Japan", kind="Sweet bun", ingredients=["Flour", "Water"],
         expect=["Origin Japan", "Type Sweet bun", "Ingredients Flour Water"], why="재료(원본엔 0건)"),
    case("T-BREAD-003-FUNC-003", origin=None, kind=None, ingredients=None, expect=[], why="모두 없음"),
])
def test_detail_meta(c, client_b, site_b):
    # Given: B 빵(원산지 · 종류 · 재료)
    index = f.BreadsIndexFactory(parent=site_b)
    f.BreadPageFactory(
        parent=index, title="Meta", slug="meta",
        origin=f.CountryFactory(title=c.origin) if c.origin else None,
        bread_type=f.BreadTypeFactory(title=c.kind) if c.kind else None,
        ingredients=c.ingredients)
    # When:  상세를 연다
    # Then:  메타 줄
    assert [text(li) for li in page(client_b, "/breads/meta/").select(".bread-meta > li")] == c.expect


@pytest.mark.feature("F-BREAD-003")
@pytest.mark.parametrize("c", [
    case("T-BREAD-003-FUNC-004", url="/breads/bhakri/", why="줄바꿈 원산지",
         expect=["Origin India Pakistan", "Type Unleavened Flatbread"]),
])
def test_detail_multiline_origin(c, client):
    # Given/When: 원본 Bhakri(원산지 'India\nPakistan')
    doc = page(client, c.url)
    # Then: 줄바꿈은 공백으로 보인다
    assert [text(li) for li in doc.select(".bread-meta li")] == c.expect


@pytest.mark.feature("F-BREAD-003", "F-PAGE-002")
@pytest.mark.parametrize("c", [case("T-BREAD-003-REG-001", why="D-3 빵 상세 11개")])
def test_detail_html_all(c, client):
    # Given/When: 원본 빵 상세 전부
    # Then: 화면 전체가 원본과 같다
    for url in [u for u in public_urls() if u.startswith("/breads/") and u != "/breads/"]:
        name = url.strip("/").replace("/", "__")
        assert_same_html(name, get(client, url))
