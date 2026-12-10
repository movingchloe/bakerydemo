"""데이터 원천 B — 도메인별 Factory (FEATURE_CHECKLIST §2.2).

규칙(TEST_DESIGN §4.2)
- 페이지는 반드시 부모를 받아 add_child로 트리에 넣는다(`parent=` 필수). 기본값은 「최소한으로 유효한 공개 페이지」.
- 조회용 값(원산지 · 빵 종류 · 재료 · 사람)은 django_get_or_create로 중복 생성을 막는다.
- 새 조건은 Factory를 늘리지 말고 재정의(`title=`, `live=False`, `hours=[…]`, `authors=[…]`, `tags=[…]`)로 만든다.
- 모든 생성은 테스트 트랜잭션 안에서 일어나 테스트가 끝나면 롤백된다.
"""
import datetime
import io
import json

import factory
from django.core.files.images import ImageFile
from django.utils import timezone
from django.utils.text import slugify
from PIL import Image as PILImage

from bakerydemo.base.models import (
    FooterText, FormField, FormPage, GalleryPage, HomePage, People, StandardPage,
)
from bakerydemo.blog.models import BlogIndexPage, BlogPage, BlogPeopleRelationship
from bakerydemo.breads.models import (
    BreadIngredient, BreadPage, BreadsIndexPage, BreadType, Country,
)
from bakerydemo.locations.models import LocationOperatingHours, LocationPage, LocationsIndexPage
from tests.support.compat import Collection, Image

BASE_TIME = datetime.datetime(2030, 1, 1, 12, 0, tzinfo=datetime.timezone.utc)


def stream(*blocks):
    """본문 StreamField 값(원시 JSON). 두 판 모두 문자열 JSON을 받는다.
    blocks: ("heading_block", {...}) · ("paragraph_block", "<p>…</p>") 같은 튜플."""
    return json.dumps([{"type": t, "value": v} for t, v in blocks])


# ---------------------------------------------------------------- 공통
class PageFactory(factory.Factory):
    class Meta:
        abstract = True

    title = factory.Sequence(lambda n: f"Page {n}")
    slug = factory.LazyAttribute(lambda o: slugify(o.title))
    live = True
    first_published_at = factory.Sequence(lambda n: BASE_TIME + datetime.timedelta(minutes=n))

    @classmethod
    def _create(cls, model_class, *args, parent=None, **kwargs):
        if parent is None:
            raise ValueError(f"{model_class.__name__}: parent= 가 필요하다(트리 위치)")
        if not kwargs.get("live", True):
            kwargs["first_published_at"] = None
        page = model_class(**kwargs)
        parent.add_child(instance=page)
        return page


class ImageFactory(factory.django.DjangoModelFactory):
    class Meta:
        model = Image

    title = factory.Sequence(lambda n: f"img {n}")
    file = factory.LazyFunction(lambda: _png_file())

    @classmethod
    def _create(cls, model_class, *args, **kwargs):
        if kwargs.get("collection") is None:
            kwargs["collection"] = Collection.get_first_root_node()
        return super()._create(model_class, *args, **kwargs)


def _png_file(size=(10, 10)):
    buf = io.BytesIO()
    PILImage.new("RGB", size, (200, 150, 100)).save(buf, "PNG")
    buf.seek(0)
    return ImageFile(buf, name="test.png")


def collection(name):
    return Collection.get_first_root_node().add_child(name=name)


class FooterTextFactory(factory.django.DjangoModelFactory):
    class Meta:
        model = FooterText

    body = factory.Sequence(lambda n: f"<p>Footer {n}</p>")


class PeopleFactory(factory.django.DjangoModelFactory):
    class Meta:
        model = People
        django_get_or_create = ("first_name", "last_name")

    first_name = factory.Sequence(lambda n: f"First{n}")
    last_name = "Tester"
    job_title = "Baker"


# ---------------------------------------------------------------- HOME · PAGE
class HomePageFactory(PageFactory):
    class Meta:
        model = HomePage

    title = "B Home"
    hero_text = "Hero text"
    hero_cta = "Hero CTA"


class StandardPageFactory(PageFactory):
    class Meta:
        model = StandardPage

    introduction = "Intro"


class GalleryPageFactory(PageFactory):
    class Meta:
        model = GalleryPage


class FormPageFactory(PageFactory):
    """기본값은 원본 문의 폼과 같은 5필드 · 주소 · 제목."""

    class Meta:
        model = FormPage

    body = factory.LazyFunction(lambda: stream(("paragraph_block", "<p>Contact</p>")))
    to_address = "us@example.com"
    from_address = "you@example.com"
    subject = "Contact message from Wagtail Demo site"
    thank_you_text = "<p>Thanks!</p>"

    @factory.post_generation
    def fields(obj, create, extracted, **kwargs):
        specs = extracted if extracted is not None else [
            ("Subject", "singleline", True, "", ""),
            ("Your Name", "singleline", True, "", ""),
            ("Your Email", "email", True, "", "you@example.com"),
            ("Purpose", "dropdown", True, "Comment, Question, Feedback", ""),
            ("Body", "multiline", True, "", ""),
        ]
        for i, (label, ftype, required, choices, default) in enumerate(specs):
            FormField.objects.create(page=obj, sort_order=i, label=label, field_type=ftype,
                                     required=required, choices=choices, default_value=default)


# ---------------------------------------------------------------- BREAD
class CountryFactory(factory.django.DjangoModelFactory):
    class Meta:
        model = Country
        django_get_or_create = ("title",)

    title = "Testland"


class BreadTypeFactory(factory.django.DjangoModelFactory):
    class Meta:
        model = BreadType
        django_get_or_create = ("title",)

    title = "Test type"


class BreadIngredientFactory(factory.django.DjangoModelFactory):
    class Meta:
        model = BreadIngredient
        django_get_or_create = ("name",)

    name = "Flour"


class BreadsIndexFactory(PageFactory):
    class Meta:
        model = BreadsIndexPage

    title = "Breads"
    introduction = "Breads intro"


class BreadPageFactory(PageFactory):
    """재정의: origin=Country · bread_type=BreadType · ingredients=["Flour", …]"""

    class Meta:
        model = BreadPage

    title = factory.Sequence(lambda n: f"Bread {n:03d}")
    introduction = "Bread intro"

    @factory.post_generation
    def ingredients(obj, create, extracted, **kwargs):
        if extracted:
            obj.ingredients.set([BreadIngredientFactory(name=n) for n in extracted])
            obj.save()


# ---------------------------------------------------------------- LOC
class LocationsIndexFactory(PageFactory):
    class Meta:
        model = LocationsIndexPage

    title = "Locations"


WEEKLY = [("MON", "09:00", "18:00", False), ("TUES", "09:00", "20:00", False),
          ("WED", "06:00", "18:00", False), ("THUR", "09:00", "22:00", False),
          ("FRI", "09:00", "18:00", False), ("SAT", "09:00", "13:00", False),
          ("SUN", None, None, True)]


class LocationPageFactory(PageFactory):
    """재정의: hours=WEEKLY | [(day, "HH:MM"|None, "HH:MM"|None, closed), …]"""

    class Meta:
        model = LocationPage

    title = factory.Sequence(lambda n: f"Location {n}")
    address = "1 Test St"
    lat_long = "64.1,-21.9"

    @factory.post_generation
    def hours(obj, create, extracted, **kwargs):
        for i, (day, opening, closing, closed) in enumerate(extracted or []):
            LocationOperatingHours.objects.create(
                location=obj, sort_order=i, day=day, closed=closed,
                opening_time=_time(opening), closing_time=_time(closing))


def _time(value):
    return datetime.time.fromisoformat(value) if value else None


# ---------------------------------------------------------------- BLOG
class BlogIndexFactory(PageFactory):
    class Meta:
        model = BlogIndexPage

    title = "Blog"
    introduction = "Blog intro"


class BlogPageFactory(PageFactory):
    """재정의: authors=[People…](기본 1명) · tags=["yeast", …] · date_published"""

    class Meta:
        model = BlogPage

    title = factory.Sequence(lambda n: f"Post {n}")
    introduction = "Post intro"
    date_published = datetime.date(2019, 1, 1)

    @factory.post_generation
    def authors(obj, create, extracted, **kwargs):
        people = extracted if extracted is not None else [PeopleFactory()]
        for i, person in enumerate(people):
            BlogPeopleRelationship.objects.create(page=obj, people=person, sort_order=i)

    @factory.post_generation
    def tags(obj, create, extracted, **kwargs):
        if extracted:
            obj.tags.add(*extracted)
            obj.save()


def now():
    return timezone.now()
