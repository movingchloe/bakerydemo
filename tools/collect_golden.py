"""원본에서 기대값(golden) 수집 — ROADMAP 1단계에서만 쓴다.

    .venv\\Scripts\\python.exe tools/collect_golden.py

원본 환경(Wagtail 2.16)이 아니면 거부한다(tests/support/golden.py). 수집 뒤 같은 환경에서 비교 모드로
한 번 더 돌려 수집 결과가 재현되는지 확인한다. 기준점(baseline-tests) 뒤에 golden을 바꾸면 harness.py check가 실패한다.
"""
import os
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def main():
    py = [sys.executable, "-m", "pytest", "-q", "-p", "no:randomly"]
    print("1/2 수집(BAKERY_UPDATE_GOLDEN=1)", flush=True)
    code = subprocess.run(py, cwd=ROOT, env=dict(os.environ, BAKERY_UPDATE_GOLDEN="1")).returncode
    if code:
        return code
    print("2/2 비교 모드로 재확인", flush=True)
    code = subprocess.run(py, cwd=ROOT, env={k: v for k, v in os.environ.items() if k != "BAKERY_UPDATE_GOLDEN"}).returncode
    print(subprocess.run(["git", "status", "--short", "tests/golden"], cwd=ROOT, capture_output=True, text=True).stdout)
    return code


if __name__ == "__main__":
    sys.exit(main())
