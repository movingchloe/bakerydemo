"""`{% load wagtailfontawesome %}{% fontawesome_css %}`를 템플릿 그대로(D-3) 쓰기 위한 호환 태그.

wagtailfontawesome 1.2.1의 태그는 Django 6에서 `format_html()`을 인자 없이 불러 TypeError를 낸다.
같은 HTML을 내는 태그를 여기 두고, settings의 TEMPLATES `libraries`가 이름 `wagtailfontawesome`으로 이 모듈을 가리킨다.
CSS · 글꼴 파일은 그대로 wagtailfontawesome 패키지의 static에서 나온다(settings STATICFILES_DIRS).
"""
from django import template
from django.conf import settings
from django.utils.html import escape
from django.utils.safestring import mark_safe

register = template.Library()


@register.simple_tag
def fontawesome_css():
    """원본 태그와 같은 출력: <link rel="stylesheet" href="{STATIC_URL}wagtailfontawesome/css/fontawesome.css">"""
    href = f"{settings.STATIC_URL}wagtailfontawesome/css/fontawesome.css"
    return mark_safe(f'<link rel="stylesheet" href="{escape(href)}">')
