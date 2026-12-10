"""HOME — 홈 `/` (FEATURE_CHECKLIST §3 HOME)."""
import pytest

from tests.support import factories as f
from tests.support.asserts import assert_same_html, get, page
from tests.support.cases import case
from tests.support.html import text, texts


# ---------------------------------------------------------------- F-HOME-001 히어로
@pytest.mark.feature("F-HOME-001")
@pytest.mark.parametrize("c", [
    case("T-HOME-001-FUNC-001", why="실측",
         expect={"h1": ["Welcome to the Wagtail Bakery!"], "cta": [("Learn more about Wagtail", "/about/")]}),
])
def test_hero(c, client):
    # Given/When: 원본 홈
    doc = page(client, "/")
    # Then: 제목 · CTA 링크
    assert texts(doc, ".home-hero h1") == c.expect["h1"]
    assert [(text(a), a.get("href")) for a in doc.select(".hero-cta-link")] == c.expect["cta"]
    assert text(doc.select_one(".home-hero p.lead")).startswith("A sample site designed to demonstrate")


@pytest.mark.feature("F-HOME-001")
@pytest.mark.parametrize("c", [
    case("T-HOME-001-FUNC-002", with_image=True, why="CTA 링크 없음 → 글자만"),
    case("T-HOME-001-FUNC-003", with_image=False, why="그림 없음 → 화면 200"),
])
def test_hero_without_link(c, client_b, site_b):
    # Given: B 홈. CTA 링크 없음, 그림은 c.with_image
    site_b.hero_cta = "Just text"
    site_b.hero_cta_link = None
    site_b.image = f.ImageFactory() if c.with_image else None
    site_b.save()
    # When:  B 홈을 연다
    doc = page(client_b, "/")
    # Then:  CTA 링크 없이 글자만
    assert doc.select(".hero-cta-link") == []
    assert "Just text" in text(doc.select_one(".home-hero"))


@pytest.mark.feature("F-HOME-001", "F-HOME-002", "F-HOME-003")
@pytest.mark.parametrize("c", [case("T-HOME-001-REG-001", why="D-3 화면 전체")])
def test_home_html(c, client):
    # Given/When: 원본 홈
    # Then: 화면 전체가 원본과 같다
    assert_same_html("home", get(client, "/"))


# ---------------------------------------------------------------- F-HOME-002 프로모
@pytest.mark.feature("F-HOME-002")
@pytest.mark.parametrize("c", [case("T-HOME-002-FUNC-001", expect=["Our most excellent bread"], why="실측")])
def test_promo(c, client):
    # Given/When: 원본 홈
    # Then: 프로모 제목
    assert texts(page(client, "/"), ".promo h3") == c.expect


@pytest.mark.feature("F-HOME-002")
@pytest.mark.parametrize("c", [
    case("T-HOME-002-FUNC-002", title="", promo_text="", expect=[], why="셋 다 없음"),
    case("T-HOME-002-FUNC-003", title="Only title", promo_text="", expect=["Only title"], why="부분 입력"),
])
def test_promo_states(c, client_b, site_b):
    # Given: B 홈의 프로모 값
    site_b.promo_image = None
    site_b.promo_title = c.title
    site_b.promo_text = c.promo_text
    site_b.save()
    # When:  B 홈을 연다
    doc = page(client_b, "/")
    # Then:  값이 있을 때만 프로모가 나온다
    assert texts(doc, ".promo h3") == c.expect
    if not c.expect:
        assert doc.select_one(".promo").find_all(True) == []


# ---------------------------------------------------------------- F-HOME-003 추천 섹션
ORIGINAL_SECTIONS = {
    "feature-1": ["Breads", "Anadama", "Anpan", "Appam", "Arepa"],
    "feature-2": ["Locations", "Hof", "Reykjavik", "Vik"],
    "feature-3": ["Blog", "Tracking Wild Yeast", "Bread and Circuses", "The Great Icelandic Baking Show",
                  "The Joy of (Baking) Soda", "The Greatest Thing Since Sliced Bread", "Desserts with Benefits"],
}


@pytest.mark.feature("F-HOME-003")
@pytest.mark.parametrize("c", [case("T-HOME-003-FUNC-001", expect=ORIGINAL_SECTIONS, why="실측")])
def test_featured_sections(c, client):
    # Given/When: 원본 홈
    doc = page(client, "/")
    # Then: 섹션 제목과 항목(트리 순, 최대 4 · 3 · 6)
    for section, expected in c.expect.items():
        assert texts(doc, f".{section} h2, .{section} h3") == expected, section


@pytest.mark.feature("F-HOME-003")
@pytest.mark.parametrize("c", [
    case("T-HOME-003-FUNC-002", slot=1, n=4, hidden=0, expect=4, why="slice 4 경계"),
    case("T-HOME-003-FUNC-003", slot=1, n=5, hidden=0, expect=4, why="slice 4 경계+"),
    case("T-HOME-003-FUNC-004", slot=3, n=5, hidden=0, expect=5, why="slice 6 경계−"),
    case("T-HOME-003-FUNC-005", slot=1, n=3, hidden=1, expect=2, why="비공개 제외"),
])
def test_featured_limits(c, client_b, site_b):
    # Given: B 홈의 섹션 c.slot에 자식 n개(그중 hidden개 비공개)인 빵 목록
    index = f.BreadsIndexFactory(parent=site_b)
    for i in range(c.n):
        f.BreadPageFactory(parent=index, title=f"Item {i}", live=i >= c.hidden)
    setattr(site_b, f"featured_section_{c.slot}", index)
    setattr(site_b, f"featured_section_{c.slot}_title", "Section")
    site_b.save()
    # When:  B 홈을 연다
    doc = page(client_b, "/")
    # Then:  항목 수
    assert len(doc.select(f".feature-{c.slot} h3")) == c.expect


@pytest.mark.feature("F-HOME-003")
@pytest.mark.parametrize("c", [case("T-HOME-003-FUNC-006", why="섹션 미지정")])
def test_featured_unset(c, client_b, site_b):
    # Given: B 홈에 추천 섹션이 하나도 없다
    # When:  B 홈을 연다
    doc = page(client_b, "/")
    # Then:  섹션 제목 없음
    assert doc.select(".feature-1 h2, .feature-2 h2, .feature-3 h2") == []


@pytest.mark.feature("F-HOME-003")
@pytest.mark.parametrize("c", [
    case("T-HOME-003-FUNC-007", words=20,
         expect="w0 w1 w2 w3 w4 w5 w6 w7 w8 w9 w10 w11 w12 w13 w14 …", why="truncatewords:15"),
])
def test_featured_intro_truncated(c, client_b, site_b):
    # Given: 섹션 2에 소개가 20단어인 매장 하나
    index = f.LocationsIndexFactory(parent=site_b)
    f.LocationPageFactory(parent=index, introduction=" ".join(f"w{i}" for i in range(c.words)))
    site_b.featured_section_2 = index
    site_b.save()
    # When:  B 홈을 연다
    # Then:  소개는 15단어 + …
    assert texts(page(client_b, "/"), ".feature-2-text p") == [c.expect]


@pytest.mark.feature("F-HOME-003", "F-BREAD-001", "F-LOC-001", "F-BLOG-001")
@pytest.mark.parametrize("c", [case("T-HOME-003-INT-001", why="INT-2: 홈 추천은 인덱스의 자식 순서를 따른다")])
def test_featured_follows_index_order(c, client_b, site_b):
    # Given: 빵 목록에 B, A 순서로 자식을 넣고 섹션 1로 지정
    index = f.BreadsIndexFactory(parent=site_b)
    f.BreadPageFactory(parent=index, title="Zeta")
    f.BreadPageFactory(parent=index, title="Alpha")
    site_b.featured_section_1 = index
    site_b.save()
    # When:  B 홈과 빵 목록을 연다
    home = texts(page(client_b, "/"), ".feature-1 h3")
    # Then:  홈은 트리 순(넣은 순), 빵 목록은 최근 게시순 — 두 화면이 같은 자식 집합
    listing = texts(page(client_b, "/breads/"), ".bread-list-item h2")
    assert home == ["Zeta", "Alpha"]
    assert sorted(home) == sorted(listing)
