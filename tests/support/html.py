"""HTML 정규화 · 추출 — 화면 회귀(REG)와 기능 테스트가 같이 쓴다.

정규화 규칙(D-3, TEST_DESIGN §7): 문서 전체를 태그 · 속성 · 글자 토큰 목록으로 바꾼다.
지우는 것은 아래 네 가지뿐이다. 기준점 뒤에는 사람 승인 없이 규칙을 바꾸지 않는다.
  1. CSRF 토큰 값
  2. 렌디션 · 업로드 파일명의 무작위 꼬리(`_abc1234`) — 저장소가 이름 충돌 때 붙인다
  3. 글자 안 공백의 양(연속 공백 → 한 칸, 앞뒤 공백 제거, 빈 글자 토큰 제거)
  4. 속성 순서(이름순 정렬), HTML 주석
파서는 표준 라이브러리 html.parser만 쓴다(판마다 다른 BeautifulSoup 정규화의 영향을 받지 않게).
"""
import re
from html.parser import HTMLParser

from bs4 import BeautifulSoup

_WS = re.compile(r"\s+")
_RANDOM_TAIL = re.compile(r"(/media/[^\"'\s)]*?)_[A-Za-z0-9]{7}(\.[A-Za-z0-9]+)(?=[\"'\s)]|$)")


def _norm_ws(text):
    return _WS.sub(" ", text).strip()


def _norm_url_text(value):
    return _RANDOM_TAIL.sub(r"\1\2", value)


class _Tokenizer(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.tokens = []
        self._csrf_input = False

    def _attrs(self, tag, attrs):
        items = []
        is_csrf = tag == "input" and ("name", "csrfmiddlewaretoken") in attrs
        for name, value in sorted(attrs, key=lambda kv: kv[0]):
            if value is None:
                items.append(name)
                continue
            if is_csrf and name == "value":
                value = "<csrf>"
            value = _norm_url_text(_norm_ws(value))
            items.append(f'{name}="{value}"')
        return items

    def handle_starttag(self, tag, attrs):
        self.tokens.append("<" + " ".join([tag] + self._attrs(tag, attrs)) + ">")

    def handle_startendtag(self, tag, attrs):
        self.handle_starttag(tag, attrs)

    def handle_endtag(self, tag):
        self.tokens.append(f"</{tag}>")

    def handle_data(self, data):
        text = _norm_url_text(_norm_ws(data))
        if text:
            self.tokens.append(text)

    def handle_decl(self, decl):
        self.tokens.append(f"<!{_norm_ws(decl)}>")


def normalize(html):
    """HTML 문자열 → 정규화한 토큰 목록(list[str]). 원본과 그대로 == 비교한다."""
    if isinstance(html, bytes):
        html = html.decode("utf-8")
    tokenizer = _Tokenizer()
    tokenizer.feed(html)
    tokenizer.close()
    return tokenizer.tokens


def soup(response_or_html):
    """기능 테스트용 선택기(BeautifulSoup). 판 차이에 둔감한 select · get_text만 쓴다."""
    content = getattr(response_or_html, "content", response_or_html)
    return BeautifulSoup(content, "html.parser")


def text(node):
    return _norm_ws(node.get_text(" ")) if node is not None else None


def texts(page, selector):
    return [text(n) for n in page.select(selector)]


def attrs(page, selector, name):
    return [n.get(name) for n in page.select(selector)]
