"""기대값(golden) 읽기 · 비교. 쓰기는 원본 환경 + 수집 명령에서만 된다(tools/collect_golden.py).

tests/golden/ 아래 파일은 기준점(태그 baseline-tests) 뒤에 바뀌면 harness.py check가 실패시킨다.
"""
import json
import os
from pathlib import Path

from tests.support.compat import IS_LEGACY

GOLDEN_DIR = Path(__file__).resolve().parents[1] / "golden"
UPDATE_ENV = "BAKERY_UPDATE_GOLDEN"


def updating():
    if os.environ.get(UPDATE_ENV) != "1":
        return False
    if not IS_LEGACY:
        raise RuntimeError("golden은 원본 환경(Wagtail 2.16)에서만 쓸 수 있다 — 새 판에서 기대값을 바꾸지 않는다")
    return True


def _dump(value):
    return json.dumps(value, ensure_ascii=False, indent=1, sort_keys=True) + "\n"


def check(name, actual):
    """golden/<name>.json 과 actual이 같아야 한다. 수집 중이면 파일을 쓴다."""
    path = GOLDEN_DIR / f"{name}.json"
    if updating():
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(_dump(actual), encoding="utf-8", newline="\n")
        return
    assert path.exists(), f"golden 없음: {path.relative_to(GOLDEN_DIR.parent.parent)} — 원본 환경에서 tools/collect_golden.py로 수집"
    expected = json.loads(path.read_text(encoding="utf-8"))
    actual = json.loads(_dump(actual))  # 같은 직렬화를 거쳐 비교(튜플 → 리스트 등)
    if actual != expected:
        raise AssertionError(_diff(name, expected, actual))


def load(name):
    return json.loads((GOLDEN_DIR / f"{name}.json").read_text(encoding="utf-8"))


def _diff(name, expected, actual):
    import difflib
    lines = difflib.unified_diff(
        _dump(expected).splitlines(), _dump(actual).splitlines(),
        fromfile=f"golden/{name} (원본)", tofile="지금", lineterm="", n=2,
    )
    out = list(lines)
    head = "\n".join(out[:80])
    more = f"\n… ({len(out) - 80}줄 더)" if len(out) > 80 else ""
    return f"원본과 다르다: {name}\n{head}{more}"
