# ROADMAP — 기능을 고정하고, 한 번에 올리고, 증명한다

> 목적: bakerydemo를 Wagtail 2.16.3 · Django 4.0.10 · Python 3.10.22에서 Wagtail 8.1 · Django 6 · Python 3.12로 올리는 작업을 독립적으로 검증 가능한 5단계로 나누고, 단계마다 무엇을 하고 무엇으로 끝났다고 판단하는지 정한다.
> 기준: 커밋 `e6ce35a`(`legacy-start`) · 2026-12-10 · [CONTEXT.md](CONTEXT.md) · [FEATURE_CHECKLIST.md](FEATURE_CHECKLIST.md) · [TEST_DESIGN.md](TEST_DESIGN.md)
> 상태: 계획 확정(1차). **아직 어떤 단계도 시작하지 않았다.** 진행 기록은 `docs/REVIEW_LOG.md`(1단계 시작 때 §9 양식으로 만든다)에 쌓는다.

---

## 0. 한눈에

```
 1단계 기능 고정        2단계 기준점          3단계 새 판 기동        4단계 기능 복원        5단계 최종 검증
 (원본 환경)            (원본 환경)           (새 환경)               (새 환경)              (새 환경)
 테스트 · golden ─────▶ 커밋 · 태그 ────────▶ 설치 · import ───────▶ 실패 0까지 ─────────▶ C1–C4 · 보안
 · 매핑 · 하네스         DB · 미디어 복사       · migrate               코드만 고친다           재측정 · 문서
 원본에서 전부 통과      원본 회귀 결과 박제    ENV · DATA 통과          전체 회귀 통과          REVIEW_LOG 마감
                                    ▲                                   │
                                    └──── 막히면 돌아온다(§8 나눠 올리기) ┘
```

| 단계 | 해결 대상(CONTEXT) | 변경 위험 | 끝의 증거 |
|---|---|---|---|
| 1 기능 고정 | P4 | 낮음(소스 안 건드림) | 원본 환경에서 테스트 전부 통과 · `harness.py check` 통과 |
| 2 기준점 | P4 · C4 | 낮음 | 태그 `baseline-tests` · 복사본 해시 · 원본 회귀 결과 기록 |
| 3 새 판 기동 | P2 · P1 | **높음**(의존성 · import · 마이그레이션) | 새 venv에서 `check` 0 · 복사본 `migrate` 성공 · ENV · DATA 통과 |
| 4 기능 복원 | P2 · P3 | 중간(화면 · API 동작) | 새 venv에서 전체 회귀 실패 0 · 건너뜀 0 |
| 5 최종 검증 | P1 – P4 전부 | 낮음 | 완료 조건 C1 – C4 모두 참 |

순서의 근거: 테스트가 없으면 3 · 4단계에서 무엇이 깨졌는지 모른다(P4가 P1 · P2를 막는다). 판은 사슬로 묶여 있어(P2) 하나씩 올릴 수 없으므로 3단계에서 한 번에 바꾸되, **기동(3)과 동작 복원(4)을 나눠** 한 단계의 실패 원인을 좁힌다.

## 1. 맥락 구축 — 어느 단계든 시작 전에 이 순서로

| 순서 | 읽거나 실행할 것 | 얻는 것 |
|---|---|---|
| 1 | `CLAUDE.md` | 지키는 규칙 · ID 규칙 · 보고 양식 · MD 규칙 |
| 2 | `docs/CONTEXT.md` | 문제 P-n · 완료 조건 C-n · 보존 범위 · 의심 동작 Q-n · 열린 결정 D-n |
| 3 | `docs/FEATURE_CHECKLIST.md` §1 · §4 | 기능 44개의 지도 · 연계 INT-1 ~ 8 |
| 4 | `docs/TEST_DESIGN.md` §4 · §5 · §6 | Fixture · Factory · 케이스 표 · 매핑 · 하네스 명령 |
| 5 | 이 문서 §2 공통 흐름 + §3 – §7에서 지금 단계 | 할 일 · 완료 조건 |
| 6 | `docs/REVIEW_LOG.md` 마지막 항목 | 지금 어디까지 왔나 · 남은 위험 |
| 7 | `git status` · `git log --oneline -5` · `git tag` | 작업 트리 상태 · 마지막 기준점 |
| 8 | (2단계 이후) `python tools/harness.py check` | 매핑이 깨지지 않았는지 |

1 – 7에서 서로 어긋나는 것이 보이면(예: REVIEW_LOG는 3단계 완료인데 태그가 없다) 작업하지 않고 막힘 보고(CLAUDE.md §5.1)를 한다.

## 2. 모든 단계에 공통인 작업 흐름

```
[시작] 맥락 구축(§1) → 선행 조건 확인 → REVIEW_LOG에 「시작」 항목
  → [작업 전 영향 분석]  계획한 변경 파일 → feature_map → 영향 기능 · 테스트 목록을 REVIEW_LOG에 적는다
  → [작업]               작은 변경 하나 → harness.py run --affected → 통과하면 다음 변경
  → [실패하면]           §2.1 실패 처리
  → [작업 후 영향 분석]  git diff --name-only <단계 시작 ref> → harness.py affected → 계획과 다른 영향이 있으면 기록
  → [단계 끝]            harness.py run --all → 단계 완료 조건 확인 → 리뷰(§2.2) → REVIEW_LOG 「완료」 항목 → 커밋 · 태그
  → 완료 조건이 모두 참일 때만 다음 단계
```

- **선별 실행**: `python tools/harness.py affected --base <ref>`가 `git diff`의 파일 → `feature_map.json`의 `sources`(+`depends_on` 역추적) → 테스트 노드를 낸다. `run --affected`는 그 노드만 돈다.
- **전체 실행으로 넘어가는 조건**(TEST_DESIGN §6): `global_sources`(의존성 파일 · settings · `base.html` · `includes/` · static · `urls.py` · `tests/support/`)에 걸림, 매핑에 없는 파일, 마이그레이션, 매핑 파일 자체 변경. 단계 끝 · 병합 전에는 항상 `--all`.
- 이 프로젝트에서는 3단계 변경 대부분이 `global_sources`에 걸린다 → 3단계는 사실상 매번 `--all`. 선별 실행이 힘을 쓰는 곳은 4단계의 도메인별 수정이다.

### 2.1 테스트가 실패하면

1. 실패한 테스트 ID · 기대 · 실제 · 첫 오류 줄을 기록한다.
2. 원인을 좁힌다: 같은 테스트를 원본 venv에서 돌려 본다 → 원본에서도 실패하면 **테스트 쪽 문제**(1단계로 돌아가 고친다. 2단계 이후라면 막힘 보고), 원본에서 통과하면 **새 판의 동작 차이**다.
3. 새 판의 동작 차이면 공식 업그레이드 문서(Wagtail 「Upgrading Wagtail」 · 판별 릴리스 노트, Django 릴리스 노트)에서 해당 변경을 찾고, **코드(소스 · 템플릿 · 설정 · 마이그레이션)만** 고친다.
4. 고친 뒤 그 테스트 → 영향 테스트(`--affected`) 순으로 다시 돈다.
5. 같은 실패를 두 번 고쳐도 남거나, 「기대값이 틀렸다」는 결론이 나면 멈추고 사람에게 묻는다. **테스트 · golden · 기능 명세를 통과시키려고 바꾸지 않는다**(CLAUDE.md §2-1).
6. 원본 버그(Q-n)를 새 판에서 「저절로 고쳐지는」 경우(예: 새 템플릿 기본값 때문에 오류 문구가 보임)도 실패다 → 원본 동작을 지키도록 코드를 맞추고, 고칠지는 사람이 따로 정한다.

### 2.2 단계 리뷰 — 무엇을 보는가

| 항목 | 확인 방법 |
|---|---|
| 테스트 실행 현황 | 통과 · 실패 · 건너뜀 · 미실행 수와 ID(`pytest -rA` 요약). 미실행 · 건너뜀은 이유를 단다 |
| Git Diff | `git diff --stat <단계 시작>..HEAD` · 파일마다 변경 사유 한 줄 |
| 금지 변경 | `git diff --name-only <단계 시작>..HEAD -- tests/golden tests/test_*.py docs/FEATURE_CHECKLIST.md` 결과가 비어 있다(1단계 제외) |
| 기능 보존 | 영향 기능 ID → 그 기능의 테스트 결과 |
| 공통 기준 | TEST_DESIGN §8 체크리스트(1단계 · 테스트를 추가한 단계) |
| 잔여 위험 | 남은 [미확인] · 경고 · 우회한 것 |
| 다음 단계 진입 | 이 단계의 완료 조건 체크박스가 모두 채워졌나 |

리뷰 결과는 §9 양식으로 REVIEW_LOG에 **추가**한다. 리뷰에서 실패가 하나라도 나오면 다음 단계로 가지 않는다.

---

## 3. 1단계 — 기능 고정 (원본 환경)

| 항목 | 내용 |
|---|---|
| 목적 | FEATURE_CHECKLIST의 기능 44개를 원본 동작 그대로 테스트로 고정하고, 매핑 · 하네스를 갖춘다 |
| 선행 조건 | 결정 D-1 ~ D-6 확정(2026-12-10, CONTEXT §3.4). 원본 서버가 뜬다. 작업 트리 깨끗 |
| 해결 대상 | P4(테스트 0개) |
| 변경 대상 | 새 파일만: `requirements/test.txt` · `pytest.ini`(또는 `setup.cfg [tool:pytest]`) · `tests/**` · `tools/harness.py` · `tools/collect_golden.py` · `docs/REVIEW_LOG.md` · 원본 `.venv`에 테스트 의존성 추가 설치 |
| 변경 금지 | `bakerydemo/**` 소스 · 템플릿 · 설정 · 마이그레이션, `requirements.txt` · `requirements/base.txt`, `setup/lock-2022.txt`, 원본 DB |
| 참조 기능 | 전부(F-NAV-001 ~ F-ENV-002) |
| 참조 코드 | FEATURE_CHECKLIST 각 기능의 「코드」 줄 |

### 작업 방법

1. **REVIEW_LOG 만들기**: §9 양식으로 `docs/REVIEW_LOG.md`를 만들고 「1단계 시작」을 적는다.
2. **테스트 의존성**: `requirements/test.txt`에 pytest · pytest-django · factory_boy · freezegun · beautifulsoup4(원본에 이미 있는 판 그대로)를 **두 Python 판에서 모두 설치되는 판으로** 고정한다. 원본 `.venv`에 설치한다. 키트 셋업이 만든 venv에는 pip이 없으므로 키트의 uv(`setup/kituv.py`, 쓰는 법은 파일 머리)를 쓴다.
3. **지원 계층** `tests/support/`: `compat.py`(두 판 import 모두), `html.py`(정규화 · 추출 규칙: TEST_DESIGN §7), `asserts.py`, `golden.py`, `cases.py`(케이스 자료형 `case(id, …)`), `factories.py`(FEATURE_CHECKLIST §2.2). compat이 원본에서 `wagtail.core` 경로를 고르는지 단위로 확인한다.
4. **Fixture** `tests/conftest.py`: `settings_isolated` · `original_db`(원본 DB 복사본 · 미디어 복사본 · `update_index`) · `empty_site` · `client` · `frozen_now` · `search_index`. 원본 DB 경로를 직접 열지 않는다(복사본만).
5. **golden 수집** `tools/collect_golden.py`: 원본 venv + 원본 DB 복사본에서 화면 31개 추출 · API 전체 응답 · 데이터 수 · 페이지 트리 · 사이트맵 · 검색어 20개 결과을 `tests/golden/`에 쓴다. 수집은 이 단계에서만, 같은 입력이면 같은 파일이 나와야 한다(두 번 돌려 `git diff` 없음).
6. **테스트 작성**: 도메인 파일 하나씩(`test_nav.py` → `test_home.py` → … → `test_env.py`). 각 파일 머리에 케이스 표, 테스트마다 `@pytest.mark.feature`, Given/When/Then. FEATURE_CHECKLIST의 「예정 테스트 ID」를 그대로 쓴다. `T-ENV-001-FUNC-001`은 `@pytest.mark.target_only`로 원본 실행에서 뺀다.
7. **[미확인] 확정**: FEATURE_CHECKLIST에서 [미확인]인 항목을 원본에서 실행해 값을 정하고, 문서의 서술을 실제 값으로 고친다(이 단계에서만 허용, REVIEW_LOG에 기록).
8. **매핑과 하네스**: `tests/feature_map.json`(기능 44개 · `sources` · `depends_on` · `global_sources`) · `tools/harness.py check / affected / run`. `check`가 잡아야 할 위반을 일부러 하나씩 만들어 잡히는지 확인한 뒤 되돌린다.
9. **안정성**: 전체를 3번, 무작위 순서로 1번(`-p random_order` 등, 쓰면 test.txt에 추가) 돌려 결과가 같은지 본다.

| 하네스 | 언제 |
|---|---|
| `.venv\Scripts\python.exe -m pytest tests/test_<domain>.py` | 도메인 파일을 쓸 때마다 |
| `python tools/harness.py check` | 매핑을 고칠 때마다 · 단계 끝 |
| `python tools/harness.py run --all` | 단계 끝(3번) |

### 예상 결과

- 테스트 약 170개(FEATURE_CHECKLIST의 예정 ID 171개에서 D-n 결정에 따라 늘거나 준다)가 원본에서 통과. `target_only` 1개는 「미실행(원본)」.
- golden 파일 · 매핑 · 하네스가 저장소에 있다. 소스 diff는 0.

### 1단계 완료 조건

- [ ] 원본 venv에서 `harness.py run --all` 실패 0 · 건너뜀은 `target_only`뿐 (3회 연속 + 무작위 순서 1회)
- [ ] `harness.py check` 통과: 기능 44개 모두 테스트 ≥ 1, 고아 테스트 0, ID 위반 0
- [ ] `git diff --stat e6ce35a -- bakerydemo/ requirements.txt requirements/base.txt` 비어 있음
- [ ] golden을 두 번 수집해도 차이 없음
- [ ] FEATURE_CHECKLIST의 [미확인] 0개(남기면 이유를 적고 사람 승인)
- [ ] REVIEW_LOG에 1단계 리뷰 기록, 커밋 「1단계: 기능 고정 테스트 · 하네스」

## 4. 2단계 — 기준점 고정 (원본 환경)

| 항목 | 내용 |
|---|---|
| 목적 | 업그레이드가 실패해도 정확히 이 지점으로 돌아올 수 있게 코드 · 데이터 · 측정값을 박제한다 |
| 선행 조건 | 1단계 완료 |
| 해결 대상 | C4(기준점이 커밋되어 있다), P1 측정 기준 |
| 변경 대상 | 태그, 키트 안의 백업 폴더(git 밖, 예: `../backup/baseline-<날짜>/`), `docs/REVIEW_LOG.md` · `docs/CONTEXT.md`(보안 재측정 값) |
| 변경 금지 | 소스 · 테스트 · golden |
| 참조 기능 | F-DATA-001 ~ 003(복사본 검증) |

### 작업 방법

1. 원본 venv에서 `harness.py run --all` 결과 전체(`-rA` 출력 · JUnit XML)를 `../backup/baseline-<날짜>/test-report.*`로 저장한다.
2. `bakerydemodb` · `bakerydemo/media/`를 백업 폴더로 복사하고 SHA-256을 `manifest.txt`에 적는다. 복사본으로 `T-DATA-001-REG-001`을 돌려 복사본이 온전한지 확인한다.
3. 원본 판 목록(`importlib.metadata`)을 `installed-2022.txt`로 저장한다.
4. 보안 재측정: 원본 판 목록에 취약점 점검(pip-audit, uv 도구 실행)을 돌려 건수 · Pillow 몫을 CONTEXT §2 P1에 [확인]으로 고친다(교안 값 「100건 넘게」를 실측으로 대체).
5. 커밋(문서 갱신) 후 태그 `baseline-tests`를 단다. 업그레이드는 브랜치 `modernize/upgrade`에서 한다.

### 2단계 완료 조건

- [ ] 태그 `baseline-tests`가 1단계 커밋 이후를 가리키고 `git status` 깨끗
- [ ] 백업 폴더에 DB · 미디어 · 판 목록 · 테스트 리포트 · 해시가 있고, 해시가 원본과 같다
- [ ] 복사본으로 `T-DATA-*` 통과
- [ ] CONTEXT P1이 실측값으로 바뀜
- [ ] REVIEW_LOG 2단계 기록

## 5. 3단계 — 새 판 설치 · 기동 (새 환경)

| 항목 | 내용 |
|---|---|
| 목적 | Python 3.12 · Django 6 · Wagtail 8.1 환경에서 앱이 **뜨고 · 검사를 통과하고 · 원본 데이터를 이관**하게 만든다. 화면 동작 복원은 4단계 |
| 선행 조건 | 2단계 완료, 브랜치 `modernize/upgrade`, 키트의 Python 3.12(`.tools/python/cpython-3.12.16…`) |
| 해결 대상 | P2(묶인 의존성), P1(보안 패치 가능한 판) |
| 변경 대상 | `requirements*.txt`(목표 판, 고정), 새 venv `.venv-new`, 아래 「올리면 깨질 지점」의 소스, 새 마이그레이션, `settings/base.py`(앱 목록 · 새 설정) |
| 변경 금지 | 테스트 · golden · `tests/support/compat.py`(고쳐야 하면 사람 승인, CLAUDE.md §2), 원본 `.venv`, 원본 DB · 백업, 업그레이드와 무관한 코드 |

### 3단계에서 고칠 지점과 영향 기능 (CONTEXT §2.1 기반)

| 지점 | 파일 | 영향 기능 | 확인 테스트 |
|---|---|---|---|
| 의존성 판 | `requirements.txt` · `requirements/base.txt` | 전부(global) | `--all` |
| `wagtail.core.*` → `wagtail.*` | `base/blog/breads/locations models.py` · `base/blocks.py` · `navigation_tags.py` · `search/views.py` · `urls.py` · `load_initial_data.py` | 전부 | `--all` |
| 패널 통합(`StreamFieldPanel` · `ImageChooserPanel` · `SnippetChooserPanel` → `FieldPanel`) | 각 `models.py` | F-ADMIN-002 | `T-ADMIN-*` |
| `wagtail.contrib.modeladmin` 제거 | `base/wagtail_hooks.py` · `settings/base.py` | F-ADMIN-002 | `T-ADMIN-002-FUNC-003` |
| 검색어 기록 위치 이동 | `search/views.py` · `settings/base.py`(`wagtail.contrib.search_promotions`) | F-SEARCH-001 ~ 004 | `T-SEARCH-*` |
| StreamField · 모델 변경에 따른 마이그레이션 | 각 앱 `migrations/` | F-DATA-001 · 002 · F-PAGE-002 | `T-DATA-*` · `T-ENV-002-*` |
| `wagtailfontawesome` 호환 | `includes/head.html` · settings | F-NAV-003 · F-NAV-004(아이콘) | `T-NAV-*` |
| `django-debug-toolbar` · `django-dotenv` 판 | settings · `urls.py` | 전부(global) | `--all` |

어떤 판 조합을 고를지와 각 변경의 정확한 대체 API는 **이 단계에서 공식 문서로 확인**한다(Wagtail 「Upgrading Wagtail」 지원 표 · 2.16 → 8.1 사이 릴리스 노트의 「Upgrade considerations」, Django 4.0 → 6 릴리스 노트). 키트의 선택 스킬 `upgrade-wagtail`을 써도 된다(optional-skills/install.md).

### 작업 방법

1. 키트의 Python 3.12로 `.venv-new`를 만든다(`setup/kituv.py` 사용). `.gitignore`에 `.venv*/`가 이미 있다.
2. 목표 판과 호환 판을 정해 `requirements`에 고정하고 `.venv-new`에 설치한다 + `requirements/test.txt`.
3. `.venv-new`로 `python -c "import django; django.setup()"` 수준부터 시작해 import 오류를 위 표 순서대로 고친다. 변경 하나 → `manage.py check`.
4. `manage.py makemigrations`로 판 변경 마이그레이션을 만들고 내용을 읽어 데이터 손실(필드 삭제 · 타입 축소)이 없는지 확인한다.
5. **백업의 DB 복사본**(원본 아님)에 `migrate`를 돌린다. 실패하면 그 복사본은 버리고 백업에서 다시 복사한다.
6. `.venv-new`로 `T-ENV-*` · `T-DATA-*`를 돌린다. 이어서 `--all`을 한 번 돌려 현황(실패 목록)을 REVIEW_LOG에 남긴다 — 이 단계에서는 화면 테스트 실패가 남아 있어도 된다.

| 하네스 | 언제 |
|---|---|
| `.venv-new\Scripts\python.exe manage.py check` | 변경마다 |
| `.venv-new\Scripts\python.exe -m pytest -m "not ui" tests/test_env.py tests/test_data.py` | 마이그레이션 뒤 |
| `.venv-new\Scripts\python.exe tools/harness.py run --all` | 단계 끝(현황 기록용) |

### 예상 결과

새 venv에서 서버가 뜨고(`runserver 8041`), 원본 데이터가 이관된 복사본에서 홈이 200을 낸다. 화면 · API 테스트 일부는 아직 실패할 수 있다.

### 3단계 완료 조건

- [ ] `.venv-new` 판 목록: Python `3.12.*`, Django `6.*`, wagtail `8.1.*` (`T-ENV-001-FUNC-001` 통과)
- [ ] `manage.py check` 오류 0 · `makemigrations --check` 변경 없음 (`T-ENV-002-*` 통과)
- [ ] 복사본 `migrate` 성공, `T-DATA-001-REG-001` · `T-DATA-002-REG-001` 통과(데이터 수 · 트리 보존)
- [ ] 금지 변경 diff 비어 있음(§2.2)
- [ ] 전체 회귀 현황(실패 ID 목록)이 REVIEW_LOG에 있음, 커밋 · 태그 `upgrade-boot`

**막힘 기준**: 목표 판 조합에서 설치가 풀리지 않거나, 마이그레이션이 데이터를 잃거나, 같은 import · 마이그레이션 문제가 두 번 고쳐도 남으면 → §8.

## 6. 4단계 — 기능 복원 (새 환경)

| 항목 | 내용 |
|---|---|
| 목적 | 새 판에서 모든 기능 테스트가 원본과 같은 결과를 내게 한다 |
| 선행 조건 | 3단계 완료(태그 `upgrade-boot`) |
| 해결 대상 | P2의 남은 동작 차이, P3(프런트, D-4 범위 안에서) |
| 변경 대상 | 실패 테스트가 가리키는 소스 · 템플릿 · 설정 · static, D-4가 「교체」면 `base.html` · `header.html` · `static/js/` |
| 변경 금지 | 3단계와 같다 + 3단계에서 맞춘 마이그레이션의 의미 변경 |

### 작업 방법

1. 3단계 끝의 실패 목록을 **기능 ID로 묶어** 작은 묶음부터 고친다. 권장 순서(의존 · 영향 범위가 넓은 것부터): NAV · PAGE-002(모든 화면 공통) → API(외부 계약) → HOME · BREAD · LOC · BLOG · GALLERY · PAGE-001 → FORM → SEARCH → SEO → ADMIN → UI.
2. 묶음마다: 작업 전 `harness.py affected`(계획한 파일 기준)로 테스트 목록을 적고 → 고치고 → `run --affected` → 통과하면 커밋(「4단계: <기능 ID> 복원 — 원인 한 줄」).
3. REG 실패(화면 차이)는 먼저 정규화 규칙(TEST_DESIGN §7)으로 설명되는 차이인지 본다. 규칙이 원래 걸러야 했던 차이(렌디션 파일명 해시 등)라면 막힘 보고 — 규칙 수정은 사람 승인 뒤에만, golden은 그대로.
4. API 차이: D-2에 따라 원본 JSON과 완전히 같아야 한다. 새 판이 더한 키 · 바뀐 형식은 코드(직렬화 설정 · 뷰)로 원본 모양에 맞춘다.
5. UI(☰ 메뉴): D-4가 「고정만」이면 jQuery · bootstrap.js를 그대로 두고 `T-NAV-002-UI-*` 통과만 확인한다. 「교체」면 동작 테스트가 그대로 통과하는 범위에서 바꾼다.
6. 원본 버그 Q-n 테스트(예: `T-LOC-003-FUNC-007/008` 화 · 목 closed, `T-FORM-003-FUNC-002` 오류 문구 없음)가 새 판에서 달라지면 원본 동작으로 맞춘다(§2.1-6).

| 하네스 | 언제 |
|---|---|
| `.venv-new\Scripts\python.exe tools/harness.py run --affected --base upgrade-boot` | 묶음마다 |
| `… run --all` | 묶음 3개마다 한 번 · 단계 끝 |

### 4단계 완료 조건

- [ ] `.venv-new`에서 `harness.py run --all` 실패 0 · 건너뜀 0 · 미실행은 UI(`T-NAV-002-UI-*`, D-5)뿐
- [ ] 같은 결과가 3번 연속
- [ ] 금지 변경 diff 비어 있음, golden 해시가 `baseline-tests`와 같음(`harness.py check`)
- [ ] 새 DeprecationWarning 목록이 REVIEW_LOG에 있음(0이 목표)
- [ ] 커밋 · 태그 `upgrade-green`

## 7. 5단계 — 최종 검증 · 마무리

| 항목 | 내용 |
|---|---|
| 목적 | 완료 조건 C1 – C4와 처음 정의한 문제 P1 – P4가 풀렸는지 종합 검증하고 기록을 닫는다 |
| 선행 조건 | 4단계 완료 |
| 변경 대상 | 문서(CONTEXT 「현황」을 새 판으로, CLAUDE.md 명령, README 실행법), REVIEW_LOG |
| 변경 금지 | 소스 · 테스트 · golden(여기서 고칠 일이 생기면 4단계로 돌아간다) |

### 작업 방법

1. 깨끗한 상태에서 다시 만들기: `.venv-new`를 지우고 `requirements`만으로 다시 만들어 백업 DB 복사본에 `migrate` → `run --all`. (재현성 확인)
2. 두 판 비교 표: 원본(2단계 리포트) vs 새 판의 테스트 ID별 결과가 모두 「통과 = 통과」인지.
3. 보안 재측정: 새 판 목록에 같은 취약점 점검 → 2단계 값과 나란히 CONTEXT에 적는다.
4. 사람 눈 확인: 원본 서버(8040)와 새 서버(8041)를 나란히 열어 화면 6개(홈 · 빵 목록 · 매장 상세 · 블로그 글 · 문의 · 검색) + 좁은 창 ☰ 메뉴를 본다(REG가 못 보는 스타일 차이).
5. 문서 갱신, 최종 커밋, `git status` 깨끗. 원본 `.venv` 정리 여부 · 브랜치 병합 · 푸시는 사람이 정한다.

### 5단계 완료 조건 = 전체 완료 조건

| # | 조건 | 증거 | 결과 |
|---|---|---|---|
| C1 | Wagtail 8.1 · Django 6 · Python 3.12로 돈다 | `T-ENV-001-FUNC-001` · 판 목록 | [ ] |
| C2 | 유저 기능이 그대로다 | 전체 회귀 실패 0 · 화면 눈 확인 | [ ] |
| C3 | API 응답과 DB 데이터가 그대로다 | `T-API-*` · `T-DATA-*` · 페이지 31 · 이미지 37 · 문서 0 | [ ] |
| C4 | 기준점과 결과가 커밋되어 있다 | 태그 `baseline-tests` → `upgrade-green` 순서 · `git status` 깨끗 | [ ] |
| P1 | 알려진 취약점이 줄었다 | 2단계 vs 5단계 점검 건수 | [ ] |
| P2 | 판 사슬이 풀렸다 | Wagtail 상한이 더는 Pillow · Django를 막지 않는다(판 목록) | [ ] |
| P3 | 프런트 | D-4 결정대로(고정이면 「남은 위험」으로 기록) | [ ] |
| P4 | 테스트가 있다 | 테스트 수 · `harness.py check` | [ ] |

## 8. 막혔을 때 — 기준점으로 돌아가 나눠 올리기

조건: 3 · 4단계의 막힘 기준에 걸리고 사람이 「나눠 올리기」로 정했을 때.

1. 브랜치 `modernize/upgrade`를 그대로 두고(기록 보존), 태그 `baseline-tests`에서 `modernize/stepwise`를 만든다. DB는 백업에서 새로 복사한다.
2. Wagtail LTS 판을 징검다리로 삼는다(예: 2.16 → 4.1 → 5.2 → 6.3 → 7.x → 8.1 — **정확한 징검다리와 각 판의 Django · Python 조합은 「Upgrading Wagtail」 지원 표로 확인**). 각 징검다리가 3 · 4단계를 축소판으로 한 번씩 돈다: 설치 → check → migrate → `--all` 실패 0 → 태그 `step-<판>`.
3. 테스트 · golden은 그대로 쓴다(compat이 두 판만 다룬다면 중간 판을 위해 compat을 늘리는 것은 사람 승인 뒤 허용 — 기대값은 불변).
4. 마지막 징검다리 뒤 5단계로 간다.

---

## 9. 기록 양식 — `docs/REVIEW_LOG.md`

1단계 시작 때 아래를 복사해 만든다. **항목은 추가만 하고 지난 항목은 고치지 않는다**(정정은 새 항목).

```markdown
# REVIEW_LOG — 단계별 실행 · 검증 · 리뷰 기록

> 목적: ROADMAP 단계마다 무엇을 했고 무엇으로 확인했는지 쌓는다(추가만).
> 기준: ROADMAP.md · 시작 커밋 e6ce35a
> 상태: 진행 중

## <YYYY-MM-DD> <n>단계 <이름> — 시작
- 시작 ref: <커밋 · 태그>
- 선행 조건: [ ] … [ ] …
- 계획한 변경 파일:
- 작업 전 영향 분석: `harness.py affected` → 기능 <F-…>, 테스트 <n>개 (전체 실행 사유: …)

## <YYYY-MM-DD> <n>단계 <이름> — 결과: 완료 | 미완료 | 막힘
결론: 한두 문장.

### 테스트
| 구분 | 수 | 실행 명령 | 환경 |
|---|---|---|---|
| 통과 | | | 원본 / 새 판 |
| 실패 | | | |
| 건너뜀 | | | |
| 미실행 | | | |

| 실패 · 건너뜀 · 미실행 ID | 기대 | 실제 | 원인 | 조치 · 재검증 |
|---|---|---|---|---|

### Git Diff
`git diff --stat <시작 ref>..HEAD` 요약
| 파일 | 변경 사유 |
|---|---|
- 금지 변경(tests/golden · tests/test_*.py · FEATURE_CHECKLIST): 없음 | 있음(→ 사유 · 승인자)

### 작업 후 영향 분석
- `harness.py affected --base <시작 ref>` 결과와 계획의 차이:

### 기능 보존
| 영향 기능 ID | 확인 테스트 ID | 결과 |
|---|---|---|

### 잔여 위험 · 미확인
-

### 완료 조건
- [ ] (ROADMAP의 그 단계 체크박스를 그대로 옮겨 채운다)

### 다음
- 다음 단계 진입: 가능 | 불가(이유)
- 사람이 정할 것:
```
