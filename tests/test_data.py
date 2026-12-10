"""DATA · ADMIN · ENV — 데이터 보존 · 편집자 화면 · 실행 환경 (FEATURE_CHECKLIST §3 DATA · ADMIN · ENV)."""
import json
import os
import sys

import pytest
from django.conf import settings
from django.contrib.auth import get_user_model
from django.core.management import call_command
from django.db import connection
from django.db.migrations.executor import MigrationExecutor

from bakerydemo.base.models import FooterText, FormField, People
from bakerydemo.blog.models import BlogPageTag, BlogPeopleRelationship
from bakerydemo.breads.models import BreadIngredient, BreadType, Country
from bakerydemo.locations.models import LocationOperatingHours
from tests.support import golden
from tests.support.asserts import assert_redirect, get
from tests.support.cases import case
from tests.support.compat import Collection, Document, Image, Page, Query, Site


# ---------------------------------------------------------------- F-DATA-001 테이블별 수
def _counts():
    return {
        "pages": Page.objects.count(), "pages_live": Page.objects.live().count(),
        "images": Image.objects.count(), "documents": Document.objects.count(), "sites": Site.objects.count(),
        "countries": Country.objects.count(), "bread_types": BreadType.objects.count(),
        "ingredients": BreadIngredient.objects.count(), "people": People.objects.count(),
        "footer_texts": FooterText.objects.count(), "blog_authors": BlogPeopleRelationship.objects.count(),
        "blog_tags": BlogPageTag.objects.count(), "opening_hours": LocationOperatingHours.objects.count(),
        "form_fields": FormField.objects.count(),
        "images_by_collection": {c.name: Image.objects.filter(collection=c).count()
                                 for c in Collection.objects.order_by("path")},
        "queries": {q.query_string: q.hits for q in Query.objects.order_by("query_string")},
    }


@pytest.mark.feature("F-DATA-001")
@pytest.mark.parametrize("c", [
    case("T-DATA-001-REG-001", why="CONTEXT §1.3 · C3", expect={"pages": 31, "pages_live": 31, "images": 37,
                                                                 "documents": 0}),
])
def test_counts(c, client):
    # Given/When: 이관된 원본 DB 복사본
    counts = _counts()
    # Then: 완료 조건 C3의 수 · 테이블별 수가 원본과 같다
    assert {k: counts[k] for k in c.expect} == c.expect
    golden.check("data/counts", counts)


# ---------------------------------------------------------------- F-DATA-002 트리 · 본문 블록
@pytest.mark.feature("F-DATA-002")
@pytest.mark.parametrize("c", [case("T-DATA-002-REG-001", why="url_path · 종류 · 공개 · 메뉴 · 깊이")])
def test_page_tree(c):
    # Given/When: 페이지 트리
    tree = [[p.url_path, p.specific_class.__name__, p.live, p.show_in_menus, p.depth]
            for p in Page.objects.order_by("path")]
    # Then: 원본과 같다
    golden.check("data/page_tree", tree)


@pytest.mark.feature("F-DATA-002", "F-PAGE-002")
@pytest.mark.parametrize("c", [case("T-DATA-002-REG-002", why="StreamField 이관 검증")])
def test_stream_blocks(c):
    # Given/When: 본문이 있는 페이지마다 블록 종류 · 값
    result = {}
    for p in Page.objects.order_by("path"):
        body = getattr(p.specific, "body", None)
        if body is None:
            continue
        result[p.url_path] = [[block.block_type, _block_value(block.value)] for block in body]
    # Then: 원본과 같다
    golden.check("data/stream_blocks", result)


def _block_value(value):
    if hasattr(value, "source"):  # RichText
        return value.source
    if hasattr(value, "items"):  # StructValue
        return {k: _block_value(v) for k, v in value.items()}
    if hasattr(value, "pk"):  # Image 등 모델
        return f"{type(value).__name__}:{value.pk}"
    return value if isinstance(value, (str, int, float, bool, type(None))) else str(value)


@pytest.mark.feature("F-DATA-002", "F-NAV-001", "F-NAV-003", "F-SEO-001", "F-API-001")
@pytest.mark.parametrize("c", [case("T-DATA-002-INT-001", why="INT-8: API html_url 집합 = 사이트맵 loc 집합")])
def test_api_urls_match_sitemap(c, client):
    # Given: 원본 사이트
    import re
    locs = set(re.findall(r"<loc>([^<]+)</loc>", get(client, "/sitemap.xml").content.decode()))
    # When:  API 페이지 목록 두 쪽의 html_url을 모은다
    html_urls = set()
    for offset in (0, 20):
        for item in client.get(f"/api/v2/pages/?offset={offset}").json()["items"]:
            html_urls.add(item["meta"]["html_url"])
    # Then:  두 집합이 같다
    assert html_urls == locs


# ---------------------------------------------------------------- F-DATA-003 이미지 원본 파일
@pytest.mark.feature("F-DATA-003")
@pytest.mark.parametrize("c", [case("T-DATA-003-FUNC-001", expect=37)])
def test_image_files_exist(c):
    # Given/When: 이미지 37개의 원본 파일 경로
    present = [img for img in Image.objects.all() if os.path.exists(os.path.join(settings.MEDIA_ROOT, img.file.name))]
    # Then: 모두 MEDIA_ROOT에 있다
    assert len(present) == c.expect


@pytest.mark.feature("F-DATA-003", "F-API-004")
@pytest.mark.parametrize("c", [case("T-DATA-003-FUNC-002", why="download_url이 가리키는 파일이 있다")])
def test_download_urls_point_to_files(c, client):
    # Given: API의 이미지 download_url
    urls = [item["meta"]["download_url"] for offset in (0, 20)
            for item in client.get(f"/api/v2/images/?offset={offset}").json()["items"]]
    # When:  MEDIA_URL 뒤 경로를 MEDIA_ROOT에서 찾는다
    missing = [u for u in urls if not os.path.exists(os.path.join(settings.MEDIA_ROOT, u.split(settings.MEDIA_URL, 1)[1]))]
    # Then:  37개 모두 파일이 있다
    assert (len(urls), missing) == (37, [])


# ---------------------------------------------------------------- F-ADMIN-001 · 002 편집자 화면 (D-1 보전)
@pytest.mark.feature("F-ADMIN-001")
@pytest.mark.parametrize("c", [
    case("T-ADMIN-001-FUNC-001", url="/admin/", expect="/admin/login/?next=/admin/"),
    case("T-ADMIN-001-FUNC-002", url="/django-admin/", expect="/django-admin/login/?next=/django-admin/"),
])
def test_admin_requires_login(c, client):
    # Given/When: 로그인 없이
    # Then: 로그인 화면으로 302
    assert_redirect(client.get(c.url), 302, c.expect)


@pytest.fixture
def editor(client):
    user = get_user_model().objects.create_superuser("editor", "editor@example.com", "pw")
    client.force_login(user)
    return client


@pytest.mark.feature("F-ADMIN-002")
@pytest.mark.parametrize("c", [
    case("T-ADMIN-002-FUNC-001", url="/admin/", expect=[], why="대시보드"),
    case("T-ADMIN-002-FUNC-005", url="/admin/breads/country/", expect=["Japan", "France"], why="빵 원산지 목록"),
    case("T-ADMIN-002-FUNC-006", url="/admin/breads/breadtype/", expect=["Sweet bun", "Flatbread"], why="빵 종류 목록"),
    case("T-ADMIN-002-FUNC-007", url="/admin/breads/breadingredient/", expect=[], why="재료 목록"),
    case("T-ADMIN-002-FUNC-008", url="/admin/base/people/", expect=["Roberta", "Olivia"], why="People 목록"),
    case("T-ADMIN-002-FUNC-009", url="/admin/base/footertext/", expect=[], why="Footer 목록"),
])
def test_admin_screens(c, editor):
    # Given: 슈퍼유저 로그인
    # When:  편집자 화면을 연다
    content = get(editor, c.url).content.decode()
    # Then:  200, 원본 데이터 일부가 보인다
    for word in c.expect:
        assert word in content, word


@pytest.mark.feature("F-ADMIN-002", "F-DATA-002")
@pytest.mark.parametrize("c", [
    case("T-ADMIN-002-FUNC-002", expect=["Breads", "Locations", "Blog", "Gallery", "Contact Us", "About"],
         why="페이지 탐색기: 홈의 자식 6개"),
])
def test_admin_explorer(c, editor, page_at):
    # Given: 슈퍼유저 로그인
    home = page_at("/")
    # When:  홈의 페이지 탐색기를 연다
    content = get(editor, f"/admin/pages/{home.id}/").content.decode()
    # Then:  자식 6개의 제목이 보인다
    for title in c.expect:
        assert title in content, title


@pytest.mark.feature("F-ADMIN-002")
@pytest.mark.parametrize("c", [case("T-ADMIN-002-FUNC-003", why="빵 상세 편집 화면")])
def test_admin_edit_page(c, editor, page_at):
    # Given: 슈퍼유저 로그인
    # When:  Anpan 편집 화면
    content = get(editor, f"/admin/pages/{page_at('/breads/anpan/').id}/edit/").content.decode()
    # Then:  200, 제목 값이 들어 있다
    assert 'value="Anpan"' in content


@pytest.mark.feature("F-ADMIN-002")
@pytest.mark.parametrize("c", [case("T-ADMIN-002-FUNC-004", why="관리 권한 없는 사용자는 못 들어간다")])
def test_admin_denies_plain_user(c, client):
    # Given: 관리 권한 없는 사용자로 로그인
    user = get_user_model().objects.create_user("plain", "plain@example.com", "pw")
    client.force_login(user)
    # When:  /admin/을 연다
    response = client.get("/admin/")
    # Then:  대시보드(200)가 아니다 — 상태 · 이동 위치는 원본과 같다
    golden.check("admin/plain_user", {"status": response.status_code, "location": response.get("Location")})


# ---------------------------------------------------------------- F-ENV-001 · 002 실행 환경
@pytest.mark.target_only
@pytest.mark.feature("F-ENV-001")
@pytest.mark.parametrize("c", [case("T-ENV-001-FUNC-001", expect=("3.12", "8.1", "6"), why="완료 조건 C1")])
def test_target_versions(c):
    # Given/When: 지금 환경의 판
    import django
    import wagtail
    got = (f"{sys.version_info.major}.{sys.version_info.minor}", ".".join(wagtail.__version__.split(".")[:2]),
           django.__version__.split(".")[0])
    # Then: Python 3.12 · Wagtail 8.1 · Django 6
    assert got == c.expect


@pytest.mark.feature("F-ENV-002")
@pytest.mark.parametrize("c", [case("T-ENV-002-FUNC-001", why="manage.py check 오류 0")])
def test_system_check(c):
    # Given/When: Django 시스템 검사
    # Then: 오류 없이 끝난다(오류가 있으면 SystemCheckError)
    call_command("check", verbosity=0)


@pytest.mark.target_only  # Q-11: 원본은 blog.BlogPageTag.tag 마이그레이션이 빠져 있다(taggit 2.x) — 새 판에서 맞춘다
@pytest.mark.feature("F-ENV-002")
@pytest.mark.parametrize("c", [case("T-ENV-002-FUNC-002", why="모델 ↔ 마이그레이션 일치")])
def test_no_missing_migrations(c):
    # Given/When: makemigrations --check --dry-run
    # Then: 만들 마이그레이션이 없다
    call_command("makemigrations", check=True, dry_run=True, verbosity=0)


@pytest.mark.feature("F-ENV-002", "F-DATA-001")
@pytest.mark.parametrize("c", [case("T-ENV-002-FUNC-003", why="원본 DB 복사본 이관 완료")])
def test_db_fully_migrated(c):
    # Given: 세션 시작 때 migrate한 원본 DB 복사본
    executor = MigrationExecutor(connection)
    # When:  남은 마이그레이션 계획
    plan = executor.migration_plan(executor.loader.graph.leaf_nodes())
    # Then:  없다
    assert plan == []
