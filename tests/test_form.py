"""FORM — 문의 폼 (FEATURE_CHECKLIST §3 FORM)."""
import pytest
from django.test import Client

from tests.support.asserts import assert_same_html, get, page
from tests.support.cases import case
from tests.support.compat import FormSubmission
from tests.support.html import soup, text, texts

URL = "/contact-us/"
GOOD = {"subject": "Hi", "your_name": "Kim", "your_email": "kim@example.com", "purpose": "Comment", "body": "hello"}
THANKS = "Thanks! We've received your message and will get back to you shortly."


def _submissions():
    return FormSubmission.objects.count()


# ---------------------------------------------------------------- F-FORM-001 폼 보기
@pytest.mark.feature("F-FORM-001")
@pytest.mark.parametrize("c", [
    case("T-FORM-001-FUNC-001", why="실측: select에는 required 속성이 없다(서버 검증만)", expect=[
        ("subject", "input", "text", True), ("your_name", "input", "text", True),
        ("your_email", "input", "email", True), ("purpose", "select", None, False),
        ("body", "textarea", None, True)]),
])
def test_fields(c, client):
    # Given/When: 원본 문의 폼
    form = page(client, URL).select_one("main form")
    # Then: 필드 이름 · 종류 · 순서 · 필수
    got = [(n.get("name"), n.name, n.get("type"), n.has_attr("required"))
           for n in form.select("[name]") if n.get("name") != "csrfmiddlewaretoken"]
    assert got == c.expect


@pytest.mark.feature("F-FORM-001")
@pytest.mark.parametrize("c", [case("T-FORM-001-FUNC-002", expect=["Comment", "Question", "Feedback"])])
def test_purpose_options(c, client):
    # Given/When: 원본 문의 폼
    # Then: purpose 옵션 3개
    assert [o.get("value") for o in page(client, URL).select("select[name=purpose] option")] == c.expect


@pytest.mark.feature("F-FORM-001")
@pytest.mark.parametrize("c", [case("T-FORM-001-REG-001", why="D-3 화면 전체")])
def test_form_html(c, client):
    # Given/When: 원본 문의 폼
    # Then: 화면 전체가 원본과 같다(CSRF 값만 정규화)
    assert_same_html("contact-us", get(client, URL))


# ---------------------------------------------------------------- F-FORM-002 정상 제출
@pytest.mark.feature("F-FORM-002")
@pytest.mark.parametrize("c", [
    case("T-FORM-002-FUNC-001", data=GOOD, expect=THANKS, why="실측"),
    case("T-FORM-002-FUNC-002", data={**GOOD, "subject": "a", "your_name": "b", "body": "c"}, expect=THANKS,
         why="최소 길이"),
    case("T-FORM-002-FUNC-003", data={**GOOD, "subject": "s" * 255}, expect=THANKS, why="singleline 255자 경계"),
])
def test_submit_ok(c, client):
    # Given: 원본 문의 폼
    before = _submissions()
    # When:  올바른 값으로 보낸다
    doc = soup(client.post(URL, c.data))
    # Then:  감사 화면 · 제출 1건
    assert texts(doc, "h1") == ["Contact Us"]
    assert c.expect in text(doc.select_one("main"))
    assert _submissions() == before + 1


@pytest.mark.feature("F-FORM-002")
@pytest.mark.parametrize("c", [
    case("T-FORM-002-INT-001", data=GOOD, why="INT-4: 화면 ↔ 메일 ↔ 저장",
         expect={"subject": "Contact message from Wagtail Demo site", "to": ["us@example.com"],
                 "from": "you@example.com",
                 "body": "Subject: Hi\nYour Name: Kim\nYour Email: kim@example.com\nPurpose: Comment\nBody: hello"}),
    case("T-FORM-002-FUNC-004", data={**GOOD, "body": "안녕하세요 🍞"}, why="한글 · 이모지",
         expect={"subject": "Contact message from Wagtail Demo site", "to": ["us@example.com"],
                 "from": "you@example.com",
                 "body": "Subject: Hi\nYour Name: Kim\nYour Email: kim@example.com\nPurpose: Comment\nBody: 안녕하세요 🍞"}),
])
def test_submit_mail(c, client, mailbox):
    # Given: 원본 문의 폼
    # When:  보낸다
    client.post(URL, c.data)
    # Then:  메일 1통(제목 · 받는 이 · 보내는 이 · 본문)
    assert len(mailbox) == 1
    m = mailbox[0]
    assert {"subject": m.subject, "to": m.to, "from": m.from_email, "body": m.body} == c.expect


@pytest.mark.feature("F-FORM-002")
@pytest.mark.parametrize("c", [case("T-FORM-002-REG-001", data=GOOD, why="D-3 감사 화면 전체")])
def test_thanks_html(c, client):
    # Given/When: 정상 제출
    # Then: 감사 화면 전체가 원본과 같다
    assert_same_html("contact-us__thanks", client.post(URL, c.data))


# ---------------------------------------------------------------- F-FORM-003 입력 오류
@pytest.mark.feature("F-FORM-003")
@pytest.mark.parametrize("c", [
    case("T-FORM-003-FUNC-001", data={}, expect=["This field is required."], why="Q-5: subject 오류만 보인다"),
    case("T-FORM-003-FUNC-002", data={**GOOD, "your_email": "not-an-email"}, expect=[],
         why="Q-5: 이메일 오류는 안 보인다"),
    case("T-FORM-003-FUNC-003", data={**GOOD, "purpose": "Other"}, expect=[], why="선택지 밖"),
    case("T-FORM-003-FUNC-004", data={**GOOD, "subject": ""}, expect=["This field is required."], why="subject만 빔"),
    case("T-FORM-003-FUNC-006", data={**GOOD, "subject": "s" * 256},
         expect=["Ensure this value has at most 255 characters (it has 256)."], why="singleline 256자 경계+"),
])
def test_submit_invalid(c, client, mailbox):
    # Given: 원본 문의 폼
    before = _submissions()
    # When:  잘못된 값으로 보낸다
    response = client.post(URL, c.data)
    doc = soup(response)
    # Then:  200으로 폼이 다시 나오고, 보이는 오류는 c.expect, 저장 · 메일 없음
    assert response.status_code == 200
    assert doc.select_one("main form") is not None
    assert texts(doc, "main form [role=alert]") == c.expect
    assert (_submissions(), len(mailbox)) == (before, 0)


@pytest.mark.feature("F-FORM-003")
@pytest.mark.parametrize("c", [case("T-FORM-003-FUNC-005", data=GOOD, expect=403, why="Django CSRF")])
def test_csrf_required(c):
    # Given: CSRF를 검사하는 클라이언트
    strict = Client(enforce_csrf_checks=True)
    # When:  토큰 없이 보낸다
    # Then:  403
    assert strict.post(URL, c.data).status_code == c.expect
