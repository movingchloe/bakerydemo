"""LOC — 매장 (FEATURE_CHECKLIST §3 LOC)."""
import pytest

from tests.support import factories as f
from tests.support.asserts import assert_same_html, get, page, public_urls
from tests.support.cases import case
from tests.support.html import text, texts


# ---------------------------------------------------------------- F-LOC-001 매장 목록
@pytest.mark.feature("F-LOC-001")
@pytest.mark.parametrize("c", [
    case("T-LOC-001-FUNC-001", expect=["Akranes", "Hof", "Höfn", "Reykjavik", "Selfoss", "Vik"], why="제목 순 실측"),
])
def test_list(c, client):
    # Given/When: 원본 매장 목록
    # Then: 제목 순 6개
    assert texts(page(client, "/locations/"), ".location-list-title .title") == c.expect


@pytest.mark.feature("F-LOC-001")
@pytest.mark.parametrize("c", [
    case("T-LOC-001-FUNC-002", expect="https://google.com/maps/?q=64.3214253,-22.0674947", why="Akranes 지도 링크"),
])
def test_map_link(c, client):
    # Given/When: 원본 매장 목록
    # Then: 첫 매장(Akranes)의 Map 링크
    assert page(client, "/locations/").select("a.btn")[0].get("href") == c.expect


@pytest.mark.feature("F-LOC-001")
@pytest.mark.parametrize("c", [case("T-LOC-001-FUNC-003", url="/locations/reykjavik/", why="live()")])
def test_list_hides_unpublished(c, client, page_at, unpublish):
    # Given: Reykjavik을 비공개로
    unpublish(page_at(c.url))
    # When:  매장 목록을 연다
    # Then:  Reykjavik 없음
    assert "Reykjavik" not in texts(page(client, "/locations/"), ".location-list-title .title")


@pytest.mark.feature("F-LOC-001")
@pytest.mark.parametrize("c", [case("T-LOC-001-REG-001", why="D-3 화면 전체")])
def test_list_html(c, client):
    # Given/When: 원본 매장 목록
    # Then: 화면 전체가 원본과 같다
    assert_same_html("locations", get(client, "/locations/"))


# ---------------------------------------------------------------- F-LOC-002 매장 상세
REYKJAVIK_HOURS = ["MON : 9 a.m. - 6 p.m.", "TUES : 9 a.m. - 8 p.m.", "WED : 6 a.m. - 6 p.m.",
                   "THUR : 9 a.m. - 10 p.m.", "FRI : 9 a.m. - 6 p.m.", "SAT : 9 a.m. - 1 p.m.", "SUN : Closed"]


@pytest.mark.feature("F-LOC-002")
@pytest.mark.parametrize("c", [case("T-LOC-002-FUNC-001", url="/locations/reykjavik/", expect=REYKJAVIK_HOURS)])
def test_hours(c, client):
    # Given/When: 원본 Reykjavik 상세
    doc = page(client, c.url)
    # Then: 영업시간 7줄 · 주소
    assert texts(doc, ".location-time") == c.expect
    assert text(doc.select_one("address")) == "Laugavegur 36, 101 Reykjavík, Iceland"


@pytest.mark.feature("F-LOC-002")
@pytest.mark.parametrize("c", [
    case("T-LOC-002-FUNC-002", url="/locations/reykjavik/", expect=[b"lat: 64.144018,", b"lng:  -21.950953"],
         why="split(',') — 쉼표 뒤 공백이 남는다"),
])
def test_map_script(c, client):
    # Given/When: 원본 Reykjavik 상세
    content = get(client, c.url).content
    # Then: 지도 스크립트의 좌표
    for needle in c.expect:
        assert needle in content, needle


@pytest.mark.feature("F-LOC-002")
@pytest.mark.parametrize("c", [
    case("T-LOC-002-FUNC-003", hours=[], expect={"heading": [], "rows": []}, why="영업시간 0행"),
    case("T-LOC-002-FUNC-004", hours=[("MON", "09:00", None, False)],
         expect={"heading": ["Opening hours"], "rows": ["MON : 9 a.m. -"]}, why="닫는 시각 없음"),
])
def test_hours_states(c, client_b, site_b):
    # Given: B 매장(영업시간 c.hours)
    index = f.LocationsIndexFactory(parent=site_b)
    f.LocationPageFactory(parent=index, title="Shop", slug="shop", hours=c.hours)
    # When:  상세를 연다
    doc = page(client_b, "/locations/shop/")
    # Then:  영업시간 제목 · 줄
    assert [h for h in texts(doc, "h3") if h == "Opening hours"] == c.expect["heading"]
    assert texts(doc, ".location-time") == c.expect["rows"]


@pytest.mark.feature("F-LOC-002", "F-LOC-003", "F-PAGE-002")
@pytest.mark.parametrize("c", [case("T-LOC-002-REG-001", now="2026-12-07 12:00", why="D-3 매장 상세 6개(시각 고정)")])
def test_detail_html_all(c, client, frozen_now):
    # Given: 시각 고정(월 12:00)
    frozen_now(c.now)
    # When:  원본 매장 상세 전부를 연다
    # Then:  화면 전체가 원본과 같다
    for url in [u for u in public_urls() if u.startswith("/locations/") and u != "/locations/"]:
        assert_same_html(url.strip("/").replace("/", "__"), get(client, url))


# ---------------------------------------------------------------- F-LOC-003 지금 영업 중
OPEN = "This location is currently open"
CLOSED = "Sorry, this location is currently closed"


@pytest.mark.feature("F-LOC-003")
@pytest.mark.parametrize("c", [
    case("T-LOC-003-FUNC-001", now="2026-12-07 12:00", expect=OPEN, why="월 영업 중"),
    case("T-LOC-003-FUNC-002", now="2026-12-07 09:00", expect=OPEN, why="여는 시각 포함(경계)"),
    case("T-LOC-003-FUNC-003", now="2026-12-07 08:59", expect=CLOSED, why="경계 직전"),
    case("T-LOC-003-FUNC-004", now="2026-12-07 18:00", expect=OPEN, why="닫는 시각 포함(경계)"),
    case("T-LOC-003-FUNC-005", now="2026-12-07 18:01", expect=CLOSED, why="경계 직후"),
    case("T-LOC-003-FUNC-006", now="2026-12-06 12:00", expect=CLOSED, why="일요일 closed 행"),
    case("T-LOC-003-FUNC-007", now="2026-12-08 12:00", expect=CLOSED, why="Q-1: 화요일은 TUES ≠ TUE"),
    case("T-LOC-003-FUNC-008", now="2026-12-10 12:00", expect=CLOSED, why="Q-1: 목요일은 THUR ≠ THU"),
])
def test_open_now(c, client, frozen_now):
    # Given: 서버 시각을 c.now로 고정
    frozen_now(c.now)
    # When:  Reykjavik 상세를 연다
    # Then:  영업 중 문구
    assert text(page(client, "/locations/reykjavik/").select_one("p.stand-first")) == c.expect
