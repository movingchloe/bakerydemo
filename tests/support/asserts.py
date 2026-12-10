"""공통 요청 · 검증 도우미. 새 검증 함수를 만들기 전에 여기 것을 먼저 쓴다(TEST_DESIGN §8)."""
from tests.support import golden
from tests.support.compat import Page
from tests.support.html import normalize, soup


def get(client, url, status=200, **extra):
    response = client.get(url, **extra)
    assert response.status_code == status, f"GET {url}: 기대 {status}, 실제 {response.status_code}"
    return response


def page(client, url, **extra):
    """GET 200 → BeautifulSoup."""
    return soup(get(client, url, **extra))


def assert_redirect(response, status, location):
    assert response.status_code == status, f"기대 {status}, 실제 {response.status_code}"
    assert response["Location"] == location, f"기대 위치 {location}, 실제 {response['Location']}"


def public_urls():
    """원본 사이트(A)의 공개 페이지 URL(루트 Page 제외, 트리 순)."""
    pages = Page.objects.live().filter(depth__gt=1, url_path__startswith="/home/").order_by("path")
    return [p.url_path[len("/home"):] for p in pages]


def page_key(url):
    stripped = url.strip("/")
    return stripped.replace("/", "__") if stripped else "home"


def assert_same_html(name, response):
    """화면 회귀(REG, D-3): 정규화한 HTML 전체가 원본과 같다."""
    golden.check(f"pages/{name}", {"status": response.status_code, "html": normalize(response.content)})


def assert_same_json(name, response):
    """API 회귀(D-2): 상태 코드 · JSON 전체가 원본과 같다."""
    golden.check(f"api/{name}", {"status": response.status_code, "json": response.json()})
