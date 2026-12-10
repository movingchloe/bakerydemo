"""하네스 — 매핑 검사 · 영향 분석 · 선별/전체 실행 (TEST_DESIGN §6, ROADMAP §2).

검사할 가상환경의 Python으로 실행한다(그 환경의 pytest가 돈다).
    .venv\\Scripts\\python.exe tools/harness.py check
    .venv\\Scripts\\python.exe tools/harness.py sync                     # 코드 마커 → feature_map.json의 tests
    .venv\\Scripts\\python.exe tools/harness.py affected [--base REF]    # 영향 기능 · 테스트 목록
    .venv\\Scripts\\python.exe tools/harness.py run --all | --affected [--base REF] [-- pytest 인자…]
"""
import argparse
import fnmatch
import json
import os
import re
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
MAP = ROOT / "tests" / "feature_map.json"
CHECKLIST = ROOT / "docs" / "FEATURE_CHECKLIST.md"
BASELINE_TAG = "baseline-tests"
FEATURE_RE = re.compile(r"^F-[A-Z]+-\d{3}$")
TEST_RE = re.compile(r"^T-[A-Z]+-\d{3}-(FUNC|INT|REG|UI)-\d{3}$")
DOMAINS = {"NAV", "HOME", "BREAD", "LOC", "BLOG", "GALLERY", "PAGE", "FORM", "SEARCH", "SEO", "API", "DATA",
           "ADMIN", "ENV"}
# 기준점 뒤에 바뀌면 안 되는 것(CLAUDE.md §2, CONTEXT §3.2, D-3 · D-4)
FROZEN_AFTER_BASELINE = ["tests/golden", "tests/test_*.py", "docs/FEATURE_CHECKLIST.md", "tests/support/html.py",
                         "tests/support/compat.py", "tests/support/cases.py", "tests/support/golden.py",
                         "bakerydemo/templates", "bakerydemo/static"]


def _out(*parts):
    print(*parts, flush=True)


def git(*args):
    return subprocess.run(["git", *args], cwd=ROOT, capture_output=True, text=True, encoding="utf-8").stdout


def load_map():
    return json.loads(MAP.read_text(encoding="utf-8"))


def save_map(data):
    MAP.write_text(json.dumps(data, ensure_ascii=False, indent=1) + "\n", encoding="utf-8", newline="\n")


# ---------------------------------------------------------------- 수집
def collect():
    """pytest 수집 → [{id, node, features, file, function}] (테스트를 실행하지 않는다)."""
    with tempfile.TemporaryDirectory() as tmp:
        dump = Path(tmp) / "collection.json"
        env = dict(os.environ, BAKERY_DUMP_COLLECTION=str(dump))
        proc = subprocess.run([sys.executable, "-m", "pytest", "--collect-only", "-q", "-p", "no:randomly"],
                              cwd=ROOT, env=env, capture_output=True, text=True, encoding="utf-8")
        if not dump.exists():
            sys.stderr.write(proc.stdout[-3000:] + proc.stderr[-3000:])
            raise SystemExit("수집 실패")
        return json.loads(dump.read_text(encoding="utf-8"))


# ---------------------------------------------------------------- check
def cmd_check(_args):
    data = load_map()
    items = collect()
    errors = []
    features = data["features"]
    retired = set(data.get("retired", []))

    # 1. ID 형식 · 사전
    for fid in features:
        if not FEATURE_RE.match(fid) or fid.split("-")[1] not in DOMAINS:
            errors.append(f"기능 ID 형식/사전 위반: {fid}")
    for it in items:
        if not it["id"] or not TEST_RE.match(it["id"]) or it["id"].split("-")[1] not in DOMAINS:
            errors.append(f"테스트 ID 형식/사전 위반: {it['node']} → {it['id']!r}")
        if it["id"] and f"F-{it['id'].split('-')[1]}-{it['id'].split('-')[2]}" not in it["features"]:
            errors.append(f"테스트 ID의 주 기능이 마커에 없다: {it['id']} 마커 {it['features']}")
    # 2. 중복 · 재사용
    seen = {}
    for it in items:
        if it["id"] in seen:
            errors.append(f"테스트 ID 중복: {it['id']} ({seen[it['id']]} / {it['node']})")
        seen[it["id"]] = it["node"]
    for rid in retired:
        if rid in features or rid in seen:
            errors.append(f"폐기한 ID 재사용: {rid}")
    # 3. 마커 ↔ 매핑 ↔ 기능
    mapped = data.get("tests", {})
    for it in items:
        m = mapped.get(it["id"])
        if m is None:
            errors.append(f"매핑에 없는 테스트: {it['id']} — `harness.py sync`")
        elif sorted(m["features"]) != sorted(it["features"]) or m["node"] != it["node"]:
            errors.append(f"매핑과 마커가 다르다: {it['id']} 매핑 {m} / 코드 {it['features']} {it['node']}")
        for fid in it["features"]:
            if fid not in features:
                errors.append(f"없는 기능을 가리킨다: {it['id']} → {fid}")
        if not it["features"]:
            errors.append(f"기능 마커 없음: {it['node']}")
    for tid in mapped:
        if tid not in seen:
            errors.append(f"코드에 없는 매핑(끊어진 참조): {tid}")
    for fid in features:
        if not any(fid in it["features"] for it in items):
            errors.append(f"테스트가 없는 기능: {fid}")
        for dep in features[fid].get("depends_on", []):
            if dep not in features:
                errors.append(f"없는 기능에 의존: {fid} → {dep}")
    # 4. 소스 경로가 실제로 있나
    tracked = git("ls-files").split("\n")
    for fid, feat in features.items():
        for pattern in feat["sources"]:
            if pattern.startswith("bakerydemo/media/"):
                continue  # 미디어는 git 밖(셋업이 만든다)
            if not any(fnmatch.fnmatch(p, pattern) for p in tracked) and not (ROOT / pattern).exists():
                errors.append(f"없는 소스 경로: {fid} → {pattern}")
    # 5. 기능 명세(FEATURE_CHECKLIST) ↔ 코드
    doc = CHECKLIST.read_text(encoding="utf-8")
    doc_features = set(re.findall(r"^\| (F-[A-Z]+-\d{3}) \|", doc, re.M))
    doc_tests = set(re.findall(r"\bT-[A-Z]+-\d{3}-(?:FUNC|INT|REG|UI)-\d{3}\b", doc))
    if doc_features != set(features):
        errors.append(f"명세 §1 기능 지도와 매핑이 다르다: 명세만 {sorted(doc_features - set(features))}, "
                      f"매핑만 {sorted(set(features) - doc_features)}")
    code_tests = set(seen)
    if doc_tests - code_tests:
        errors.append(f"명세에만 있는 테스트 ID: {sorted(doc_tests - code_tests)}")
    if code_tests - doc_tests:
        errors.append(f"코드에만 있는 테스트 ID(명세에 추가): {sorted(code_tests - doc_tests)}")
    # 6. Given/When/Then
    for it in items:
        if not it.get("gwt"):
            errors.append(f"Given/Then 주석 없음: {it['node']}")
    # 7. 기준점 뒤 금지 변경
    if git("tag", "--list", BASELINE_TAG).strip():
        changed = set(git("diff", "--name-only", BASELINE_TAG, "--", *FROZEN_AFTER_BASELINE).split())
        changed |= {p for p in git("ls-files", "--others", "--exclude-standard", "--", *FROZEN_AFTER_BASELINE).split()}
        for path in sorted(changed):
            errors.append(f"기준점({BASELINE_TAG}) 뒤 금지 변경: {path} — 사람 승인 없이 바꾸지 않는다")

    _out(f"기능 {len(features)} · 테스트 {len(items)} · 매핑 {len(mapped)} · 명세 테스트 ID {len(doc_tests)}")
    if errors:
        _out(f"check 실패: {len(errors)}건")
        for e in errors:
            _out("  - " + e)
        return 1
    _out("check 통과")
    return 0


# ---------------------------------------------------------------- sync
def cmd_sync(_args):
    data = load_map()
    items = collect()
    data["tests"] = {it["id"]: {"features": it["features"], "node": it["node"]}
                     for it in sorted(items, key=lambda x: x["id"] or "")}
    save_map(data)
    _out(f"tests {len(data['tests'])}개를 매핑에 썼다")
    return 0


# ---------------------------------------------------------------- affected
def changed_files(base):
    files = set(git("diff", "--name-only", base).split())
    files |= set(git("ls-files", "--others", "--exclude-standard").split())
    return sorted(files)


def analyse(base):
    data = load_map()
    files = changed_files(base)
    reasons, feats, direct_tests = [], set(), set()
    for path in files:
        if any(fnmatch.fnmatch(path, g) for g in data.get("ignored_sources", [])):
            continue
        if any(fnmatch.fnmatch(path, g) for g in data["global_sources"]):
            reasons.append(f"공통 소스 변경: {path}")
            continue
        if fnmatch.fnmatch(path, "tests/test_*.py"):
            direct_tests |= {tid for tid, t in data["tests"].items() if t["node"].startswith(path + "::")}
            continue
        hit = {fid for fid, ft in data["features"].items() if any(fnmatch.fnmatch(path, s) for s in ft["sources"])}
        if not hit:
            reasons.append(f"매핑에 없는 파일: {path}")
        feats |= hit
    # 간접 의존: 바뀐 기능에 기대는 기능도 포함(반복)
    grew = True
    while grew:
        grew = False
        for fid, ft in data["features"].items():
            if fid not in feats and set(ft.get("depends_on", [])) & feats:
                feats.add(fid)
                grew = True
    tests = {tid for tid, t in data["tests"].items() if set(t["features"]) & feats} | direct_tests
    nodes = sorted({data["tests"][t]["node"] for t in tests})
    return {"base": base, "files": files, "full_run_reasons": reasons, "features": sorted(feats),
            "tests": sorted(tests), "nodes": nodes}


def cmd_affected(args):
    result = analyse(args.base)
    _out(f"기준 {result['base']} 이후 바뀐 파일 {len(result['files'])}개")
    for p in result["files"]:
        _out("  · " + p)
    if result["full_run_reasons"]:
        _out("전체 실행 필요:")
        for r in result["full_run_reasons"]:
            _out("  - " + r)
    _out(f"영향 기능 {len(result['features'])}: {' '.join(result['features'])}")
    _out(f"영향 테스트 {len(result['tests'])}개 · 노드 {len(result['nodes'])}개")
    return 0


# ---------------------------------------------------------------- run
def cmd_run(args):
    extra = args.pytest_args or []
    if args.all:
        targets = []
        _out("전체 회귀 실행")
    else:
        result = analyse(args.base)
        if result["full_run_reasons"]:
            _out("영향 범위를 확정할 수 없다 → 전체 회귀:")
            for r in result["full_run_reasons"]:
                _out("  - " + r)
            targets = []
        elif not result["nodes"]:
            _out("영향받는 테스트 없음 — 실행할 것이 없다")
            return 0
        else:
            targets = result["nodes"]
            _out(f"선별 실행: 기능 {len(result['features'])}개 · 노드 {len(targets)}개")
    cmd = [sys.executable, "-m", "pytest", "-rA", *targets, *extra]
    return subprocess.run(cmd, cwd=ROOT).returncode


def main():
    try:
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")  # type: ignore[attr-defined]
    except AttributeError:
        pass
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = parser.add_subparsers(dest="cmd", required=True)
    sub.add_parser("check")
    sub.add_parser("sync")
    p = sub.add_parser("affected")
    p.add_argument("--base", default="HEAD")
    p = sub.add_parser("run")
    g = p.add_mutually_exclusive_group(required=True)
    g.add_argument("--all", action="store_true")
    g.add_argument("--affected", action="store_true")
    p.add_argument("--base", default="HEAD")
    p.add_argument("pytest_args", nargs=argparse.REMAINDER)
    args = parser.parse_args()
    if getattr(args, "pytest_args", None) and args.pytest_args[0] == "--":
        args.pytest_args = args.pytest_args[1:]
    return {"check": cmd_check, "sync": cmd_sync, "affected": cmd_affected, "run": cmd_run}[args.cmd](args)


if __name__ == "__main__":
    sys.exit(main())
