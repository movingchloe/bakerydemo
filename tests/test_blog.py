"""BLOG — 블로그 (FEATURE_CHECKLIST §3 BLOG)."""
import pytest

from tests.support import factories as f
from tests.support.asserts import assert_redirect, assert_same_html, get, page, public_urls
from tests.support.cases import case
from tests.support.html import soup, text, texts

ORIGINAL_POSTS = ["The Great Icelandic Baking Show", "Desserts with Benefits", "Bread and Circuses",
                  "The Joy of (Baking) Soda", "The Greatest Thing Since Sliced Bread", "Tracking Wild Yeast"]
ORIGINAL_TAGS = ["baking", "dessert", "fermentation", "fire", "grain", "sandwich", "soda", "yeast"]


# ---------------------------------------------------------------- F-BLOG-001 블로그 목록
@pytest.mark.feature("F-BLOG-001")
@pytest.mark.parametrize("c", [case("T-BLOG-001-FUNC-001", expect=ORIGINAL_POSTS, why="date_published 최신순")])
def test_list(c, client):
    # Given/When: 원본 블로그 목록
    # Then: 6개, 최신순
    assert texts(page(client, "/blog/"), ".blog-list-title") == c.expect


@pytest.mark.feature("F-BLOG-001")
@pytest.mark.parametrize("c", [
    case("T-BLOG-001-FUNC-002", title="The Joy of (Baking) Soda", expect="Lightnin' Hopkins, Roberta Johnson",
         why="다중 저자"),
])
def test_list_authors(c, client):
    # Given/When: 원본 블로그 목록
    doc = page(client, "/blog/")
    # Then: 그 글 카드에 저자 이름이 쉼표로
    card = next(a for a in doc.select("a") if a.select_one(".blog-list-title")
                and text(a.select_one(".blog-list-title")) == c.title)
    assert c.expect in text(card)


@pytest.mark.feature("F-BLOG-001")
@pytest.mark.parametrize("c", [
    case("T-BLOG-001-FUNC-003", posts=[("Dated", "2019-01-02"), ("Undated", None)], why="날짜 없음"),
])
def test_list_without_date(c, client_b, site_b):
    # Given: 날짜 있는 글과 없는 글
    import datetime
    index = f.BlogIndexFactory(parent=site_b)
    for title, day in c.posts:
        f.BlogPageFactory(parent=index, title=title,
                          date_published=datetime.date.fromisoformat(day) if day else None)
    # When:  B 블로그 목록을 연다
    doc = page(client_b, "/blog/")
    # Then:  두 글 모두 나오고, 날짜 없는 카드엔 ' by ' 없이 저자만
    titles = texts(doc, ".blog-list-title")
    assert sorted(titles) == ["Dated", "Undated"]
    from tests.support import golden
    golden.check("blog/list_without_date_order", titles)


@pytest.mark.feature("F-BLOG-001")
@pytest.mark.parametrize("c", [case("T-BLOG-001-FUNC-004", why="빈 목록 → else 분기")])
def test_list_empty(c, client_b, site_b):
    # Given: 글 없는 B 블로그
    f.BlogIndexFactory(parent=site_b)
    # When:  연다
    doc = page(client_b, "/blog/")
    # Then:  글 0, 화면 200, 「없음」 분기의 글자는 원본과 같다
    assert texts(doc, ".blog-list-title") == []
    from tests.support import golden
    golden.check("blog/list_empty_main_text", text(doc.select_one("main")))


@pytest.mark.feature("F-BLOG-001", "F-BLOG-002")
@pytest.mark.parametrize("c", [case("T-BLOG-001-REG-001", why="D-3 화면 전체")])
def test_list_html(c, client):
    # Given/When: 원본 블로그 목록
    # Then: 화면 전체가 원본과 같다
    assert_same_html("blog", get(client, "/blog/"))


# ---------------------------------------------------------------- F-BLOG-002 태그 모음
@pytest.mark.feature("F-BLOG-002")
@pytest.mark.parametrize("c", [case("T-BLOG-002-FUNC-001", expect=ORIGINAL_TAGS, why="이름순 · 중복 없음")])
def test_tag_cloud(c, client):
    # Given/When: 원본 블로그 목록
    doc = page(client, "/blog/")
    # Then: 태그 8개와 링크(끝 슬래시 없음, Q-8)
    assert texts(doc, ".blog-tags a") == c.expect
    assert [a.get("href") for a in doc.select(".blog-tags a")] == [f"/blog/tags/{t}" for t in c.expect]


@pytest.mark.feature("F-BLOG-002")
@pytest.mark.parametrize("c", [
    case("T-BLOG-002-FUNC-002", tags=[[], []], expect=None, why="태그 없음 → 목록 없음"),
    case("T-BLOG-002-FUNC-003", tags=[["rye"], ["rye", "oat"]], expect=["oat", "rye"], why="set · 정렬"),
])
def test_tag_cloud_states(c, client_b, site_b):
    # Given: B 블로그 글들의 태그
    index = f.BlogIndexFactory(parent=site_b)
    for tags in c.tags:
        f.BlogPageFactory(parent=index, tags=tags)
    # When:  B 블로그 목록을 연다
    doc = page(client_b, "/blog/")
    # Then:  태그 목록
    if c.expect is None:
        assert doc.select(".blog-tags") == []
    else:
        assert texts(doc, ".blog-tags a") == c.expect


@pytest.mark.feature("F-BLOG-002", "F-BLOG-003", "F-BLOG-005")
@pytest.mark.parametrize("c", [case("T-BLOG-002-INT-001", why="INT-3: 글 태그 = 태그 모음 = 태그별 보기")])
def test_tags_consistent(c, client):
    # Given: 원본 블로그
    cloud = texts(page(client, "/blog/"), ".blog-tags a")
    # When:  글마다 태그 버튼을 모으고, 태그마다 태그별 보기를 연다
    from_posts = set()
    for url in [u for u in public_urls() if u.startswith("/blog/") and u != "/blog/"]:
        from_posts |= set(texts(page(client, url), "a.btn-sm"))
    # Then:  세 집합이 같고, 태그별 보기의 글은 모두 그 태그를 단다
    assert set(cloud) == from_posts
    for tag in cloud:
        posts = texts(page(client, f"/blog/tags/{tag}/"), ".blog-list-title")
        assert posts, tag


# ---------------------------------------------------------------- F-BLOG-003 태그별 글 보기
@pytest.mark.feature("F-BLOG-003")
@pytest.mark.parametrize("c", [
    case("T-BLOG-003-FUNC-001", tag="baking",
         expect=("Viewing all blog posts by baking", ["The Greatest Thing Since Sliced Bread"]), why="실측"),
])
def test_tag_archive(c, client):
    # Given/When: 원본 /blog/tags/baking/
    doc = page(client, f"/blog/tags/{c.tag}/")
    # Then: 안내 문구 · 글 목록
    viewing = [t for t in texts(doc, "p") if t.startswith("Viewing")]
    assert (viewing[0], texts(doc, ".blog-list-title")) == c.expect


@pytest.mark.feature("F-BLOG-003")
@pytest.mark.parametrize("c", [case("T-BLOG-003-FUNC-002", tag="yeast", why="정렬 지정 없음 → 트리 순")])
def test_tag_archive_order(c, client):
    # Given/When: 원본 /blog/tags/yeast/
    # Then: 글 목록(순서 포함)이 원본과 같다
    from tests.support import golden
    golden.check("blog/tag_yeast_posts", texts(page(client, f"/blog/tags/{c.tag}/"), ".blog-list-title"))


@pytest.mark.feature("F-BLOG-003")
@pytest.mark.parametrize("c", [case("T-BLOG-003-FUNC-003", url="/blog/tags/baking", expect="/blog/tags/baking/")])
def test_tag_link_redirect(c, client):
    # Given/When: 끝 슬래시 없는 태그 링크
    # Then: 301
    assert_redirect(client.get(c.url), 301, c.expect)


@pytest.mark.feature("F-BLOG-003")
@pytest.mark.parametrize("c", [case("T-BLOG-003-REG-001", why="D-3 화면 전체")])
def test_tag_archive_html(c, client):
    # Given/When: 원본 /blog/tags/yeast/
    # Then: 화면 전체가 원본과 같다
    assert_same_html("blog__tags__yeast", get(client, "/blog/tags/yeast/"))


# ---------------------------------------------------------------- F-BLOG-004 없는 태그
@pytest.mark.feature("F-BLOG-004")
@pytest.mark.parametrize("c", [
    case("T-BLOG-004-FUNC-001", url="/blog/tags/nosuchtag/", expect=(302, "/blog/"), why="실측"),
    case("T-BLOG-004-FUNC-002", url="/blog/tags/", expect=(302, "/blog/"), why="태그 없음"),
    case("T-BLOG-004-FUNC-003", url="/blog/tags/BAKING/", expect=(302, "/blog/"), why="대소문자 구분(Q-8)"),
])
def test_unknown_tag_redirect(c, client):
    # Given/When: 없는 태그 주소
    # Then: 블로그 목록으로 302
    assert_redirect(client.get(c.url), *c.expect)


@pytest.mark.feature("F-BLOG-004")
@pytest.mark.parametrize("c", [case("T-BLOG-004-FUNC-004", url="/blog/tags/a b/", why="라우트 정규식 [\\w-]+")])
def test_tag_bad_chars(c, client):
    # Given/When: 공백이 든 태그 주소
    # Then: 404
    get(client, c.url, status=404)


@pytest.mark.feature("F-BLOG-004", "F-BLOG-001")
@pytest.mark.parametrize("c", [
    case("T-BLOG-004-INT-001", url="/blog/tags/nosuchtag/",
         expect='There are no blog posts tagged with "nosuchtag"', why="INT-5 · Q-9"),
])
def test_unknown_tag_message(c, client):
    # Given: 없는 태그 주소
    # When:  리다이렉트를 따라간다
    doc = soup(client.get(c.url, follow=True))
    # Then:  블로그 목록에 안내 메시지가 한 번
    assert texts(doc, ".messages li") == [c.expect]
    # And:   다음 화면에는 다시 나오지 않는다
    assert texts(page(client, "/blog/"), ".messages li") == []


@pytest.mark.feature("F-BLOG-004", "F-NAV-001")
@pytest.mark.parametrize("c", [case("T-BLOG-004-REG-001", why="D-3 메시지가 있는 화면 전체")])
def test_unknown_tag_message_html(c, client):
    # Given/When: 없는 태그 → 리다이렉트를 따라간 화면
    # Then: 화면 전체가 원본과 같다
    assert_same_html("blog__with_message", client.get("/blog/tags/nosuchtag/", follow=True))


# ---------------------------------------------------------------- F-BLOG-005 글 상세
@pytest.mark.feature("F-BLOG-005")
@pytest.mark.parametrize("c", [
    case("T-BLOG-005-FUNC-001", url="/blog/wild-yeast/",
         expect={"authors": ["Roberta Johnson"], "tags": [("yeast", "/blog/tags/yeast"),
                                                           ("fermentation", "/blog/tags/fermentation")]}),
])
def test_detail(c, client):
    # Given/When: 원본 글 상세
    doc = page(client, c.url)
    # Then: 저자 · 태그 버튼
    assert texts(doc, ".author") == c.expect["authors"]
    assert [(text(a), a.get("href")) for a in doc.select("a.btn-sm")] == c.expect["tags"]


@pytest.mark.feature("F-BLOG-005")
@pytest.mark.parametrize("c", [
    case("T-BLOG-005-FUNC-002", with_image=False, subtitle="Sub", why="그림 없음 → 히어로 없이 h1 · 부제"),
])
def test_detail_without_image(c, client_b, site_b):
    # Given: 그림 없는 B 글
    index = f.BlogIndexFactory(parent=site_b)
    f.BlogPageFactory(parent=index, title="Plain post", slug="plain", subtitle=c.subtitle)
    # When:  상세를 연다
    doc = page(client_b, "/blog/plain/")
    # Then:  히어로 배경 없이 제목 · 부제
    assert doc.select(".hero") == []
    assert texts(doc, "h1") == ["Plain post"]
    assert texts(doc, ".stand-first") == [c.subtitle]


@pytest.mark.feature("F-BLOG-005")
@pytest.mark.parametrize("c", [case("T-BLOG-005-FUNC-003", why="태그 · 날짜 없음")])
def test_detail_without_tags_date(c, client_b, site_b):
    # Given: 태그 · 날짜 없는 B 글
    index = f.BlogIndexFactory(parent=site_b)
    f.BlogPageFactory(parent=index, title="Bare", slug="bare", date_published=None)
    # When:  상세를 연다
    doc = page(client_b, "/blog/bare/")
    # Then:  태그 버튼 · 날짜 줄 없음
    assert doc.select("a.btn-sm") == []
    assert doc.select(".blog-byline") == []


@pytest.mark.feature("F-BLOG-005", "F-PAGE-002")
@pytest.mark.parametrize("c", [case("T-BLOG-005-REG-001", why="D-3 글 상세 6개")])
def test_detail_html_all(c, client):
    # Given/When: 원본 글 상세 전부
    # Then: 화면 전체가 원본과 같다
    for url in [u for u in public_urls() if u.startswith("/blog/") and u != "/blog/"]:
        assert_same_html(url.strip("/").replace("/", "__"), get(client, url))
