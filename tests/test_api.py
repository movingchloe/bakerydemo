"""API — 외부 연동 (FEATURE_CHECKLIST §3 API). D-2: 원본 응답과 완전히 같아야 한다."""
import pytest

from tests.support.asserts import assert_redirect, assert_same_json, get
from tests.support.cases import case
from tests.support.compat import Image, Page


def _json(client, url, status=200):
    return get(client, url, status=status).json()


# ---------------------------------------------------------------- F-API-001 페이지 목록
@pytest.mark.feature("F-API-001")
@pytest.mark.parametrize("c", [
    case("T-API-001-FUNC-001", url="/api/v2/pages/", expect={"total": 30, "items": 20}, why="실측"),
    case("T-API-001-FUNC-002", url="/api/v2/pages/?limit=20&offset=20", expect={"total": 30, "items": 10},
         why="둘째 쪽"),
    case("T-API-001-FUNC-004", url="/api/v2/pages/?limit=2&offset=30", expect={"total": 30, "items": 0},
         why="offset = total 경계"),
    case("T-API-001-FUNC-006", url="/api/v2/pages/?type=breads.BreadPage", expect={"total": 11, "items": 11}),
    case("T-API-001-FUNC-008", url="/api/v2/pages/?search=bread", expect={"total": 6, "items": 6}),
])
def test_pages_list(c, client):
    # Given: 원본 데이터
    # When:  목록 API를 부른다
    data = _json(client, c.url)
    # Then:  total_count · items 수
    assert {"total": data["meta"]["total_count"], "items": len(data["items"])} == c.expect


@pytest.mark.feature("F-API-001")
@pytest.mark.parametrize("c", [
    case("T-API-001-FUNC-003", url="/api/v2/pages/?limit=21", expect="limit cannot be higher than 20"),
    case("T-API-001-FUNC-005", url="/api/v2/pages/?limit=abc", expect="limit must be a positive integer"),
    case("T-API-001-FUNC-007", url="/api/v2/pages/?type=nope.Nope", expect="type doesn't exist"),
])
def test_pages_list_errors(c, client):
    # Given/When: 잘못된 매개변수
    # Then: 400과 원본 그대로의 메시지
    assert _json(client, c.url, status=400) == {"message": c.expect}


@pytest.mark.feature("F-API-001")
@pytest.mark.parametrize("c", [case("T-API-001-FUNC-009", expect=11, why="child_of=빵 목록")])
def test_pages_child_of(c, client, page_at):
    # Given: 원본 빵 목록 페이지 id
    index_id = page_at("/breads/").id
    # When:  child_of로 부른다
    # Then:  자식 11개
    assert _json(client, f"/api/v2/pages/?child_of={index_id}")["meta"]["total_count"] == c.expect


@pytest.mark.feature("F-API-001", "F-BREAD-001")
@pytest.mark.parametrize("c", [case("T-API-001-FUNC-010", expect=29, why="INT-1")])
def test_pages_list_hides_unpublished(c, client, page_at, unpublish):
    # Given: 빵 하나 비공개
    unpublish(page_at("/breads/anpan/"))
    # When/Then: total 29
    assert _json(client, "/api/v2/pages/")["meta"]["total_count"] == c.expect


@pytest.mark.feature("F-API-001")
@pytest.mark.parametrize("c", [case("T-API-001-REG-001", why="D-2 목록 응답 전체")])
def test_pages_list_json(c, client):
    # Given/When: 목록 API의 모든 쪽과 대표 필터
    urls = ["/api/v2/pages/", "/api/v2/pages/?offset=20", "/api/v2/pages/?type=breads.BreadPage",
            "/api/v2/pages/?type=blog.BlogPage&fields=*", "/api/v2/pages/?search=bread",
            "/api/v2/pages/?limit=21", "/api/v2/pages/?type=nope.Nope"]
    # Then: 응답 JSON 전체가 원본과 같다
    for i, url in enumerate(urls):
        assert_same_json(f"pages_list_{i}", client.get(url))


# ---------------------------------------------------------------- F-API-002 페이지 상세
@pytest.mark.feature("F-API-002")
@pytest.mark.parametrize("c", [
    case("T-API-002-FUNC-001", url="/breads/anpan/", why="실측",
         expect={"keys": ["id", "meta", "title"],
                 "meta": ["alias_of", "detail_url", "first_published_at", "html_url", "locale", "parent",
                          "search_description", "seo_title", "show_in_menus", "slug", "type"]}),
])
def test_page_detail(c, client, page_at):
    # Given: 원본 Anpan
    pid = page_at(c.url).id
    # When:  상세 API
    data = _json(client, f"/api/v2/pages/{pid}/")
    # Then:  키 목록
    assert {"keys": sorted(data), "meta": sorted(data["meta"])} == c.expect


@pytest.mark.feature("F-API-002")
@pytest.mark.parametrize("c", [case("T-API-002-FUNC-002", expect={"message": "No Page matches the given query."})])
def test_page_detail_missing(c, client):
    # Given/When: 없는 id
    # Then: 404 메시지
    assert _json(client, "/api/v2/pages/99999/", status=404) == c.expect


@pytest.mark.feature("F-API-002")
@pytest.mark.parametrize("c", [case("T-API-002-REG-001", why="D-2 상세 30개")])
def test_page_detail_json(c, client):
    # Given/When: 원본 공개 페이지 상세 전부(트리 순)
    pages = Page.objects.live().filter(depth__gt=1).order_by("path")
    # Then: 응답 JSON 전체가 원본과 같다
    for p in pages:
        assert_same_json(f"page_{p.url_path.strip('/').replace('/', '__')}", client.get(f"/api/v2/pages/{p.id}/"))


# ---------------------------------------------------------------- F-API-003 경로로 찾기
@pytest.mark.feature("F-API-003")
@pytest.mark.parametrize("c", [case("T-API-003-FUNC-001", path="/breads/anpan/")])
def test_find(c, client, page_at):
    # Given: 원본 Anpan
    pid = page_at(c.path).id
    # When:  html_path로 찾는다
    # Then:  상세로 302(절대 주소)
    assert_redirect(client.get(f"/api/v2/pages/find/?html_path={c.path}"), 302,
                    f"http://127.0.0.1:8000/api/v2/pages/{pid}/")


@pytest.mark.feature("F-API-003")
@pytest.mark.parametrize("c", [case("T-API-003-FUNC-002", path="/nope/", expect=404)])
def test_find_missing(c, client):
    # Given/When: 없는 경로
    # Then: 404
    assert client.get(f"/api/v2/pages/find/?html_path={c.path}").status_code == c.expect


# ---------------------------------------------------------------- F-API-004 이미지
@pytest.mark.feature("F-API-004")
@pytest.mark.parametrize("c", [
    case("T-API-004-FUNC-001", expect={"total": 37, "first_id": 8,
                                       "meta": ["detail_url", "download_url", "tags", "type"]}, why="실측"),
])
def test_images_list(c, client):
    # Given/When: 이미지 목록 API
    data = _json(client, "/api/v2/images/")
    # Then: 37개, 첫 id 8, meta 키
    assert {"total": data["meta"]["total_count"], "first_id": data["items"][0]["id"],
            "meta": sorted(data["items"][0]["meta"])} == c.expect


@pytest.mark.feature("F-API-004")
@pytest.mark.parametrize("c", [
    case("T-API-004-FUNC-002", url="/api/v2/images/8/", status=200, expect=["height", "id", "meta", "title", "width"]),
    case("T-API-004-FUNC-003", url="/api/v2/images/1/", status=404, expect=["message"]),
])
def test_image_detail(c, client):
    # Given/When: 이미지 상세
    # Then: 상태 · 키
    assert sorted(_json(client, c.url, status=c.status)) == c.expect


@pytest.mark.feature("F-API-004")
@pytest.mark.parametrize("c", [case("T-API-004-REG-001", why="D-2 목록 · 상세 37개")])
def test_images_json(c, client):
    # Given/When: 이미지 목록 두 쪽과 상세 전부
    assert_same_json("images_list_0", client.get("/api/v2/images/"))
    assert_same_json("images_list_1", client.get("/api/v2/images/?offset=20"))
    # Then: 응답 JSON 전체가 원본과 같다
    for image in Image.objects.order_by("id"):
        assert_same_json(f"image_{image.id}", client.get(f"/api/v2/images/{image.id}/"))


# ---------------------------------------------------------------- F-API-005 문서
@pytest.mark.feature("F-API-005")
@pytest.mark.parametrize("c", [case("T-API-005-FUNC-001", expect={"meta": {"total_count": 0}, "items": []})])
def test_documents(c, client):
    # Given/When: 문서 목록 API
    # Then: 빈 목록
    assert _json(client, "/api/v2/documents/") == c.expect
