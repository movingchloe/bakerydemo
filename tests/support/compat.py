"""판 차이를 한 곳에서 흡수한다 — 원본(Wagtail 2.16 · Django 4.0)과 목표(Wagtail 8.1 · Django 6) 모두.

규칙(TEST_DESIGN §2.3): 테스트 · Factory는 Wagtail 모듈을 이 파일을 거쳐서만 쓴다.
기준점(태그 baseline-tests) 뒤에는 사람 승인 없이 고치지 않는다.
"""
import wagtail

try:  # Wagtail 3+
    from wagtail.models import Collection, Page, Site
except ImportError:  # Wagtail 2.x
    from wagtail.core.models import Collection, Page, Site

try:  # Wagtail 5+: 검색어 기록이 contrib.search_promotions로 옮겨졌다
    from wagtail.contrib.search_promotions.models import Query
except ImportError:
    from wagtail.search.models import Query

from wagtail.contrib.forms.models import FormSubmission
from wagtail.documents.models import Document
from wagtail.embeds.embeds import get_embed_hash
from wagtail.embeds.models import Embed
from wagtail.images.models import Image

WAGTAIL_VERSION = tuple(int(x) for x in wagtail.__version__.split(".")[:2])
IS_LEGACY = WAGTAIL_VERSION < (3, 0)

__all__ = [
    "Collection", "Document", "Embed", "FormSubmission", "Image", "Page", "Query", "Site",
    "IS_LEGACY", "WAGTAIL_VERSION", "cache_embed", "query_hits",
]


def cache_embed(url, html, type_="video"):
    """임베드 블록이 외부(oEmbed)를 부르지 않도록 DB 캐시에 미리 넣는다."""
    return Embed.objects.create(
        url=url, max_width=None, hash=get_embed_hash(url), type=type_, html=html,
        title="test embed", provider_name="test",
    )


def query_hits(text):
    """검색어 하나의 누적 기록 수(없으면 0)."""
    q = Query.objects.filter(query_string=text.lower().strip()).first()
    return q.hits if q else 0
