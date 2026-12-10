"""GALLERY · PAGE — 갤러리 · 일반 페이지 · 본문 블록 (FEATURE_CHECKLIST §3 GALLERY · PAGE)."""
import pytest

from tests.support import factories as f
from tests.support.asserts import assert_same_html, get, page
from tests.support.cases import case
from tests.support.compat import cache_embed
from tests.support.html import text, texts


# ---------------------------------------------------------------- F-GALLERY-001 갤러리
@pytest.mark.feature("F-GALLERY-001")
@pytest.mark.parametrize("c", [case("T-GALLERY-001-FUNC-001", expect=11, why="컬렉션 Bakeries 실측")])
def test_gallery(c, client):
    # Given/When: 원본 갤러리
    captions = texts(page(client, "/gallery/"), "figcaption")
    # Then: 11장, 캡션은 그림 제목
    assert len(captions) == c.expect
    assert captions[:3] == ["Breads 1", "Breads 2", "Breads 3"]


@pytest.mark.feature("F-GALLERY-001")
@pytest.mark.parametrize("c", [
    case("T-GALLERY-001-FUNC-002", images=None, expect=0, why="컬렉션 미지정"),
    case("T-GALLERY-001-FUNC-003", images=0, expect=0, why="빈 컬렉션"),
    case("T-GALLERY-001-FUNC-004", images=2, expect=2, why="정상(B)"),
])
def test_gallery_states(c, client_b, site_b):
    # Given: B 갤러리(컬렉션 없음 | 그림 n장인 컬렉션)
    col = None
    if c.images is not None:
        col = f.collection("B gallery")
        for i in range(c.images):
            f.ImageFactory(title=f"B img {i}", collection=col)
    f.GalleryPageFactory(parent=site_b, title="Gallery", slug="gallery", collection=col)
    # When:  연다
    # Then:  그림 수
    assert len(page(client_b, "/gallery/").select("figcaption")) == c.expect


@pytest.mark.feature("F-GALLERY-001")
@pytest.mark.parametrize("c", [case("T-GALLERY-001-REG-001", why="D-3 화면 전체")])
def test_gallery_html(c, client):
    # Given/When: 원본 갤러리
    # Then: 화면 전체가 원본과 같다
    assert_same_html("gallery", get(client, "/gallery/"))


# ---------------------------------------------------------------- F-PAGE-001 일반 페이지
@pytest.mark.feature("F-PAGE-001")
@pytest.mark.parametrize("c", [case("T-PAGE-001-FUNC-001", url="/about/", expect=["About"])])
def test_about(c, client):
    # Given/When: 원본 About
    # Then: 200 · 제목
    assert texts(page(client, c.url), "h1") == c.expect


@pytest.mark.feature("F-PAGE-001", "F-PAGE-002")
@pytest.mark.parametrize("c", [case("T-PAGE-001-REG-001", why="D-3 화면 전체")])
def test_about_html(c, client):
    # Given/When: 원본 About
    # Then: 화면 전체가 원본과 같다
    assert_same_html("about", get(client, "/about/"))


# ---------------------------------------------------------------- F-PAGE-002 본문 블록
def _render(client_b, site_b, *blocks):
    f.StandardPageFactory(parent=site_b, title="Blocks", slug="blocks", body=f.stream(*blocks))
    return page(client_b, "/blocks/")


@pytest.mark.feature("F-PAGE-002")
@pytest.mark.parametrize("c", [
    case("T-PAGE-002-FUNC-001", size="h2", expect=["h2"], why="크기 선택"),
    case("T-PAGE-002-FUNC-008", size="h3", expect=["h3"], why="크기 선택"),
    case("T-PAGE-002-FUNC-009", size="h4", expect=["h4"], why="크기 선택"),
    case("T-PAGE-002-FUNC-002", size="", expect=[], why="크기 없음 → 아무 태그도 없음"),
])
def test_heading_block(c, client_b, site_b):
    # Given: 제목 블록(size=c.size)
    doc = _render(client_b, site_b, ("heading_block", {"heading_text": "Block heading", "size": c.size}))
    # When/Then: 그 글자를 담은 태그
    assert [n.name for n in doc.find_all(["h2", "h3", "h4"]) if text(n) == "Block heading"] == c.expect


@pytest.mark.feature("F-PAGE-002")
@pytest.mark.parametrize("c", [case("T-PAGE-002-FUNC-003", html="<p><b>bold</b> rest</p>", expect="bold")])
def test_paragraph_block(c, client_b, site_b):
    # Given: 문단 블록(리치텍스트)
    doc = _render(client_b, site_b, ("paragraph_block", c.html))
    # When/Then: 굵은 글자가 그대로
    assert [text(b) for b in doc.select("main b")] == [c.expect]


@pytest.mark.feature("F-PAGE-002")
@pytest.mark.parametrize("c", [
    case("T-PAGE-002-FUNC-004", caption="Cap", attribution="Attr", expect="Cap - Attr"),
    case("T-PAGE-002-FUNC-005", caption="", attribution="", expect="-", why="캡션 없음 → 구분자만 남는다"),
])
def test_image_block(c, client_b, site_b):
    # Given: 그림 블록
    image = f.ImageFactory(title="Block image")
    doc = _render(client_b, site_b, ("image_block", {"image": image.id, "caption": c.caption,
                                                     "attribution": c.attribution}))
    # When/Then: 그림 1장 · 캡션 줄
    figure = doc.select_one("main figure")
    assert len(figure.select("img")) == 1
    assert text(figure.select_one("figcaption")) == c.expect


@pytest.mark.feature("F-PAGE-002")
@pytest.mark.parametrize("c", [case("T-PAGE-002-FUNC-006", expect=("Quote text", "Someone"))])
def test_quote_block(c, client_b, site_b):
    # Given: 인용 블록
    doc = _render(client_b, site_b, ("block_quote", {"text": c.expect[0], "attribute_name": c.expect[1]}))
    # When/Then: 인용문 · 인용자
    assert (text(doc.select_one("blockquote p.text")), text(doc.select_one("blockquote p.attribute_name"))) == c.expect


@pytest.mark.feature("F-PAGE-002")
@pytest.mark.parametrize("c", [
    case("T-PAGE-002-FUNC-007", url="https://www.youtube.com/watch?v=test",
         html='<iframe src="https://example.com/embed/test"></iframe>', why="외부 호출 금지(DB 캐시)"),
])
def test_embed_block(c, client_b, site_b):
    # Given: 임베드 블록과 미리 넣은 임베드 캐시
    cache_embed(c.url, c.html)
    doc = _render(client_b, site_b, ("embed_block", c.url))
    # When/Then: 임베드 HTML이 들어 있다
    assert [i.get("src") for i in doc.select("main iframe")] == ["https://example.com/embed/test"]
