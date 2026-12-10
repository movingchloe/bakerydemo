"""SEARCH · SEO — 검색 · 사이트맵 (FEATURE_CHECKLIST §3 SEARCH · SEO)."""
import re
from urllib.parse import quote

import pytest

from tests.support import factories as f
from tests.support import golden
from tests.support.asserts import assert_same_html, get, page
from tests.support.cases import case
from tests.support.compat import Query, query_hits
from tests.support.html import text, texts

RESULTS = "main li a"


def _search(client, q, page_no=None, **extra):
    url = f"/search/?q={quote(q)}" + (f"&page={page_no}" if page_no is not None else "")
    return page(client, url, **extra)


# ---------------------------------------------------------------- F-SEARCH-001 사이트 검색
@pytest.mark.feature("F-SEARCH-001")
@pytest.mark.parametrize("c", [
    case("T-SEARCH-001-FUNC-001", q="bread", why="실측(블로그 · 빵, 트리 순)",
         expect=["Bagel", "Black bread", "Bread and Circuses", "The Great Icelandic Baking Show",
                 "The Joy of (Baking) Soda", "The Greatest Thing Since Sliced Bread"]),
    case("T-SEARCH-001-FUNC-002", q="Reykjavik", expect=["Reykjavik"], why="매장"),
    case("T-SEARCH-001-FUNC-003", q="anpan", expect=["Anpan"], why="대소문자 무시"),
    case("T-SEARCH-001-FUNC-004", q="gallery", expect=[], why="Q-3: 갤러리 · 소개 · 문의는 검색 안 됨"),
])
def test_search_results(c, client):
    # Given: 원본 사이트(색인 포함)
    # When:  c.q로 검색한다
    doc = _search(client, c.q)
    # Then:  결과 제목 목록
    assert texts(doc, RESULTS) == c.expect


@pytest.mark.feature("F-SEARCH-001", "F-BREAD-001")
@pytest.mark.parametrize("c", [case("T-SEARCH-001-FUNC-005", q="anpan", expect=[], why="비공개는 검색 안 됨")])
def test_search_hides_unpublished(c, client, page_at, unpublish):
    # Given: Anpan을 비공개로
    unpublish(page_at("/breads/anpan/"))
    # When:  anpan으로 검색한다
    # Then:  결과 없음
    assert texts(_search(client, c.q), RESULTS) == c.expect


@pytest.mark.feature("F-SEARCH-001")
@pytest.mark.parametrize("c", [
    case("T-SEARCH-001-FUNC-006", q="<script>alert(1)</script>",
         why="검색어가 날 HTML로 나오지 않는다(결과가 없으면 검색어 자체를 안 보인다 — 실측)"),
])
def test_search_escapes(c, client):
    # Given/When: 태그가 든 검색어
    content = get(client, f"/search/?q={quote(c.q)}").content.decode()
    # Then: 날 태그가 화면에 없다
    assert c.q not in content


@pytest.mark.feature("F-SEARCH-001", "F-BREAD-003")
@pytest.mark.parametrize("c", [case("T-SEARCH-001-INT-001", old="Oldzyx", new="Newzyx", why="INT-7: 고치면 색인 반영")])
def test_search_follows_edit(c, client, client_b, site_b):
    # Given: B 빵(제목 Oldzyx)
    index = f.BreadsIndexFactory(parent=site_b)
    bread = f.BreadPageFactory(parent=index, title=c.old)
    # When:  제목을 Newzyx로 바꿔 저장한다
    bread.title = c.new
    bread.save()
    # Then:  새 제목으로 검색된다
    assert texts(_search(client, c.new.lower()), RESULTS) == [c.new]


SEARCH_TERMS = ["bread", "Reykjavik", "anpan", "about", "gallery", "zzzzqqq", "yeast", "london", "chocolate",
                "circus", "rye", "bun", "flatbread", "baking soda", "Iceland", "sweet", "Höfn", "new york", "japan",
                "dessert"]


@pytest.mark.feature("F-SEARCH-001", "F-SEARCH-002")
@pytest.mark.parametrize("c", [case("T-SEARCH-001-REG-001", why="D-3 · 검색어 20개의 결과 화면 전체")])
def test_search_html(c, client):
    # Given/When: 원본에서 검색어 20개
    # Then: 결과 화면 전체가 원본과 같다
    for i, term in enumerate(SEARCH_TERMS):
        assert_same_html(f"search__{i:02d}", get(client, f"/search/?q={quote(term)}"))


# ---------------------------------------------------------------- F-SEARCH-002 빈 검색어 · 결과 없음
@pytest.mark.feature("F-SEARCH-002")
@pytest.mark.parametrize("c", [
    case("T-SEARCH-002-FUNC-001", url="/search/", why="검색어 없음"),
    case("T-SEARCH-002-FUNC-002", url="/search/?q=", why="빈 검색어"),
])
def test_search_empty(c, client):
    # Given: 검색어 기록 수
    before = Query.objects.count()
    # When:  검색어 없이 연다
    doc = page(client, c.url)
    # Then:  결과 없음, 기록 변화 없음
    assert texts(doc, "h1") == ["Search results"]
    assert texts(doc, RESULTS) == []
    assert Query.objects.count() == before


@pytest.mark.feature("F-SEARCH-002")
@pytest.mark.parametrize("c", [case("T-SEARCH-002-FUNC-003", q="zzzzqqq", why="결과 없음 분기")])
def test_search_no_results(c, client):
    # Given/When: 맞는 것이 없는 검색어
    doc = _search(client, c.q)
    # Then: 결과 없음 — 본문 글자는 원본과 같다
    assert texts(doc, RESULTS) == []
    golden.check("search/no_results_main_text", text(doc.select_one("main")))


# ---------------------------------------------------------------- F-SEARCH-003 결과 쪽 나눔
@pytest.mark.feature("F-SEARCH-003")
@pytest.mark.parametrize("c", [
    case("T-SEARCH-003-FUNC-001", n=10, page=None, expect=10, why="경계: 한 쪽 꽉 참"),
    case("T-SEARCH-003-FUNC-002", n=11, page="2", expect=1, why="경계 직후"),
    case("T-SEARCH-003-FUNC-003", n=21, page="x", expect=10, why="PageNotAnInteger → 1쪽"),
    case("T-SEARCH-003-FUNC-004", n=21, page="99", expect=1, why="EmptyPage → 마지막 쪽"),
    case("T-SEARCH-003-FUNC-005", n=0, page="2", expect=0, why="결과 0 · 2쪽 → 빈 쪽"),
])
def test_search_pagination(c, client, client_b, site_b):
    # Given: 이름에 zyxrye가 든 B 빵 n개
    index = f.BreadsIndexFactory(parent=site_b)
    for i in range(c.n):
        f.BreadPageFactory(parent=index, title=f"Zyxrye {i:02d}")
    # When:  zyxrye로 검색하고 c.page 쪽을 연다
    doc = _search(client, "zyxrye", c.page)
    # Then:  그 쪽의 결과 수
    assert len(doc.select(RESULTS)) == c.expect


@pytest.mark.feature("F-SEARCH-003")
@pytest.mark.parametrize("c", [case("T-SEARCH-003-FUNC-006", n=11, expect=[], why="Q-7: 쪽 링크 없음")])
def test_search_no_page_links(c, client, client_b, site_b):
    # Given: 결과 11개
    index = f.BreadsIndexFactory(parent=site_b)
    for i in range(c.n):
        f.BreadPageFactory(parent=index, title=f"Zyxrye {i:02d}")
    # When:  1쪽을 연다
    # Then:  page= 링크가 없다
    hrefs = [a.get("href") or "" for a in _search(client, "zyxrye").select("a")]
    assert [h for h in hrefs if "page=" in h] == c.expect


# ---------------------------------------------------------------- F-SEARCH-004 검색어 기록
@pytest.mark.feature("F-SEARCH-004")
@pytest.mark.parametrize("c", [
    case("T-SEARCH-004-FUNC-001", q="london", expect=1, why="D-6 보존"),
    case("T-SEARCH-004-FUNC-003", q="Brand New Term", expect=1, why="처음 검색어도 기록(소문자로)"),
])
def test_query_recorded(c, client):
    # Given: 그 검색어의 기록 수
    before = query_hits(c.q)
    # When:  검색한다
    _search(client, c.q)
    # Then:  1 늘어난다
    assert query_hits(c.q) - before == c.expect


@pytest.mark.feature("F-SEARCH-004")
@pytest.mark.parametrize("c", [case("T-SEARCH-004-FUNC-002", why="빈 검색어는 기록 안 함")])
def test_query_not_recorded_for_empty(c, client):
    # Given: 기록 전체 수
    before = sum(q.hits for q in Query.objects.all())
    # When:  빈 검색어
    page(client, "/search/?q=")
    # Then:  변화 없음
    assert sum(q.hits for q in Query.objects.all()) == before


# ---------------------------------------------------------------- F-SEO-001 사이트맵
def _locs(response):
    return re.findall(r"<loc>([^<]+)</loc>", response.content.decode())


@pytest.mark.feature("F-SEO-001")
@pytest.mark.parametrize("c", [case("T-SEO-001-FUNC-001", expect=(30, "http://127.0.0.1:8000/"), why="실측")])
def test_sitemap(c, client):
    # Given/When: 원본 사이트맵
    locs = _locs(get(client, "/sitemap.xml"))
    # Then: 30개, 첫 항목은 홈(절대 주소)
    assert (len(locs), locs[0]) == c.expect


@pytest.mark.feature("F-SEO-001")
@pytest.mark.parametrize("c", [case("T-SEO-001-FUNC-002", why="비공개 제외")])
def test_sitemap_excludes_unpublished(c, client_b, site_b):
    # Given: B 사이트에 공개 · 비공개 페이지
    f.StandardPageFactory(parent=site_b, title="Shown", slug="shown")
    f.StandardPageFactory(parent=site_b, title="Draft", slug="draft", live=False)
    # When:  B 사이트맵
    locs = _locs(get(client_b, "/sitemap.xml"))
    # Then:  공개만
    assert any(u.endswith("/shown/") for u in locs)
    assert not any(u.endswith("/draft/") for u in locs)


@pytest.mark.feature("F-SEO-001")
@pytest.mark.parametrize("c", [case("T-SEO-001-REG-001", why="lastmod 제외 loc 목록")])
def test_sitemap_locs(c, client):
    # Given/When: 원본 사이트맵
    # Then: loc 목록이 원본과 같다
    golden.check("seo/sitemap_locs", _locs(get(client, "/sitemap.xml")))
