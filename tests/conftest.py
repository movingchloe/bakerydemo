"""공통 Fixture (TEST_DESIGN §4.1).

DB는 하나: 원본 DB 복사본(A). 모든 테스트는 트랜잭션 안에서 돌고 롤백된다.
B 데이터는 같은 DB 안의 별도 사이트(b.testserver)에 만든다(site_b).
"""
import shutil

import pytest
from django.conf import settings
from django.core import mail
from django.core.management import call_command
from django.test import Client

from tests.support import factories as f
from tests.support.compat import Page, Site

B_HOST = "b.testserver"


def pytest_configure(config):
    config.addinivalue_line("markers", "feature(*ids): 이 테스트가 검증하는 기능 ID(여럿이면 다대다)")
    config.addinivalue_line("markers", "ui: 실제 브라우저 테스트 — D-5로 미실행")
    config.addinivalue_line("markers", "target_only: 새 판(Wagtail 8.1)에서만 통과해야 하는 테스트")


def pytest_collection_modifyitems(config, items):
    from tests.support.compat import IS_LEGACY
    _dump_collection(items)
    for item in items:
        if item.get_closest_marker("ui"):
            item.add_marker(pytest.mark.skip(reason="미실행(D-5): 브라우저 테스트 도구를 설치하지 않기로 결정"))
        elif item.get_closest_marker("target_only") and IS_LEGACY:
            item.add_marker(pytest.mark.skip(reason="미실행(원본): 새 판에서만 확인하는 테스트"))


def _dump_collection(items):
    """harness.py가 읽는 수집 결과(테스트 ID · 기능 마커 · Given/Then 유무). BAKERY_DUMP_COLLECTION이 있을 때만."""
    import inspect
    import json
    import os
    target = os.environ.get("BAKERY_DUMP_COLLECTION")
    if not target:
        return
    out = []
    for item in items:
        callspec = getattr(item, "callspec", None)
        marker_ids = [fid for m in item.iter_markers("feature") for fid in m.args]
        source = inspect.getsource(item.function)
        out.append({
            "id": callspec.id if callspec else None,
            "node": item.nodeid.split("[")[0],
            "features": sorted(set(marker_ids)),
            "gwt": "Given" in source and "Then" in source,
        })
    with open(target, "w", encoding="utf-8") as fh:
        json.dump(out, fh, ensure_ascii=False)


@pytest.fixture(scope="session")
def django_db_setup(django_db_blocker):
    """원본 DB → 임시 복사본 → migrate → update_index. 원본 파일은 읽기만 한다."""
    target = settings.DATABASES["default"]["NAME"]
    assert str(settings.SOURCE_DB) != str(target), "원본 DB를 직접 쓰려 한다"
    shutil.copyfile(settings.SOURCE_DB, target)
    with django_db_blocker.unblock():
        call_command("migrate", interactive=False, verbosity=0)
        call_command("update_index", verbosity=0, stdout=_Null())


class _Null:
    def write(self, *_):
        pass

    def flush(self):
        pass


@pytest.fixture(autouse=True)
def _db(db):
    """모든 테스트는 DB 트랜잭션 안에서(끝나면 롤백)."""


@pytest.fixture(autouse=True)
def _clean_cache():
    """롤백은 캐시를 되돌리지 않는다(Wagtail은 사이트 목록 등을 캐시한다) → 테스트 앞뒤로 비운다."""
    from django.core.cache import cache
    cache.clear()
    yield
    cache.clear()


@pytest.fixture(autouse=True)
def _clean_media():
    """롤백은 파일을 되돌리지 않는다 → 테스트가 만든 미디어 파일(렌디션 · 업로드)을 지워 다음 테스트가 같은 상태에서
    시작하게 한다. 그러지 않으면 같은 렌디션을 다시 만들 때 저장소가 무작위 꼬리(_abc1234)를 붙인다.
    (2026-12-10 사람 승인, REVIEW_LOG 4단계)"""
    import os
    root = settings.MEDIA_ROOT

    def files():
        return {os.path.join(d, n) for d, _, names in os.walk(root) for n in names}

    before = files()
    yield
    for path in files() - before:
        os.remove(path)


@pytest.fixture(autouse=True)
def mailbox():
    mail.outbox = []
    return mail.outbox


@pytest.fixture
def client():
    return Client()


@pytest.fixture
def site_b():
    """B 데이터용 사이트: 루트 바로 아래 새 홈, 호스트 b.testserver."""
    root = Page.objects.get(depth=1)
    home = f.HomePageFactory(parent=root, title="B Home", slug="b-home")
    Site.objects.create(hostname=B_HOST, port=80, root_page=home, is_default_site=False,
                        site_name="b")
    return home


@pytest.fixture
def client_b(site_b):
    return Client(HTTP_HOST=B_HOST)


@pytest.fixture
def frozen_now():
    """시각 고정: frozen_now("2026-12-07 12:00")."""
    from freezegun import freeze_time
    started = []

    def _freeze(when):
        ctx = freeze_time(when)
        ctx.start()
        started.append(ctx)

    yield _freeze
    for ctx in started:
        ctx.stop()


@pytest.fixture
def page_at():
    """url_path로 원본 페이지 찾기: page_at("/breads/anpan/")."""
    def _get(url):
        return Page.objects.get(url_path="/home" + url).specific
    return _get


@pytest.fixture
def unpublish():
    """원본 페이지 하나를 비공개로(트랜잭션 안이라 롤백된다)."""
    def _do(page):
        page.live = False
        page.save()
        return page
    return _do
