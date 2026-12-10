"""테스트 설정 — 원본 dev 설정을 그대로 쓰고, 바깥 상태만 테스트용으로 돌린다(소스 설정은 건드리지 않는다).

- DB: 원본 `bakerydemodb`의 **복사본**(실행마다 임시 폴더). 복사 · migrate · update_index는 conftest의 django_db_setup.
- 미디어: 원본 `bakerydemo/media`의 복사본.
- 메일: locmem. DEBUG=False(실제 404 화면). 비밀번호 해시: 빠른 것.
"""
import os
import shutil
import tempfile
from pathlib import Path

from bakerydemo.settings.dev import *  # noqa: F401,F403
from bakerydemo.settings.dev import BASE_DIR, PROJECT_DIR

SOURCE_DB = Path(os.environ.get("BAKERY_SOURCE_DB", Path(BASE_DIR) / "bakerydemodb")).resolve()
SOURCE_MEDIA = Path(os.environ.get("BAKERY_SOURCE_MEDIA", Path(PROJECT_DIR) / "media")).resolve()

RUN_DIR = Path(tempfile.mkdtemp(prefix="bakery-test-"))
MEDIA_ROOT = str(RUN_DIR / "media")
shutil.copytree(SOURCE_MEDIA, MEDIA_ROOT)

DATABASES = {
    "default": {
        "ENGINE": "django.db.backends.sqlite3",
        "NAME": str(RUN_DIR / "db.sqlite3"),
        "TEST": {"NAME": str(RUN_DIR / "db.sqlite3")},
    }
}

DEBUG = False
EMAIL_BACKEND = "django.core.mail.backends.locmem.EmailBackend"
PASSWORD_HASHERS = ["django.contrib.auth.hashers.MD5PasswordHasher"]
ALLOWED_HOSTS = ["*"]
