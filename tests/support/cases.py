"""케이스 표 자료형 — 모든 테스트는 케이스(테스트 ID · 입력 · 기대 · 근거)로 parametrize한다.

    CASES = [case("T-BREAD-002-FUNC-001", n=12, page=None, expect=(1, 12), why="경계: 한 쪽 꽉 참")]
    @pytest.mark.feature("F-BREAD-002")
    @pytest.mark.parametrize("c", CASES)
    def test_...(c): ...

노드 ID가 `test_...[T-BREAD-002-FUNC-001]`이 되어 harness.py가 테스트 ID를 읽는다.
"""
import re
from dataclasses import dataclass, field

import pytest

TEST_ID = re.compile(r"^T-[A-Z]+-\d{3}-(FUNC|INT|REG|UI)-\d{3}$")


@dataclass(frozen=True)
class Case:
    id: str
    expect: object = None
    why: str = ""
    given: dict = field(default_factory=dict)

    def __getattr__(self, name):
        given = object.__getattribute__(self, "given")
        if name in given:
            return given[name]
        raise AttributeError(name)


def case(test_id, *, expect=None, why="", marks=(), **given):
    if not TEST_ID.match(test_id):
        raise ValueError(f"테스트 ID 형식 위반: {test_id}")
    return pytest.param(Case(test_id, expect, why, given), id=test_id, marks=marks)
