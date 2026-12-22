# 더라운지 3.0 FO 상황판

기획서에서 누락되었거나 서로 다른 내용을 디자인, 프론트엔드, 백엔드, 앱 파트로 나눠 정리한 폴더입니다. 개발을 시작하기 전에 결정할 내용을 한곳에서 확인할 수 있습니다.

## 보는 방법

`index.html`을 브라우저로 엽니다. 설치할 프로그램은 없습니다. 다이어그램은 인터넷에 연결되어 있어야 표시됩니다.

1. **전체 상황판(`index.html`)**: 조사 진행, 메뉴와 파트별 문제 수, 개발 일정을 확인합니다.
2. **파트(`design.html`, `frontend.html`, `backend.html`, `app.html`)**: 파트별로 가장 중요한 점을 확인합니다.
3. **메뉴(예: `frontend/03.html`)**: 흐름도와 문제 전체를 확인합니다. 상단 메뉴에서 01~15번으로 이동합니다. 조사하지 않은 메뉴는 회색으로 표시되며 열리지 않습니다.

다른 사람에게 전달할 때는 폴더 전체를 보냅니다. HTML 파일만 보내면 디자인과 링크가 동작하지 않습니다.

## 우선순위

| 구분 | 기준 |
| --- | --- |
| 높음 | 결정하지 않으면 화면 흐름이나 API를 만들 수 없음 |
| 보통 | 가정하고 개발할 수 있지만 나중에 수정할 수 있음 |
| 낮음 | 용어나 번호 표기를 정리하면 됨 |

문제마다 적힌 제안은 확정된 내용이 아닙니다. 정책은 기획과 고객이 결정합니다.

## 조사 범위

- 포함: 사용자가 이용하는 FO 화면 전체(하이브리드 앱, 모바일 웹, PC 웹, 판매채널)
- 제외: 현장운영(OO, OO-K), 파트너오피스(PO, PO-K), 경영진 대시보드. 추후 필요하면 추가합니다.

## 폴더 구성

| 위치 | 내용 |
| --- | --- |
| `detail/` | 문제의 원본. 근거, 영향, 기획자에게 전달할 댓글 문구까지 포함 |
| `reference/` | 조사에 사용한 IA, WBS, 기존 검토 자료. 출처는 `reference/SOURCES.md` |
| `tools/build.py` | `detail/`과 `reference/`를 읽어 HTML을 만드는 스크립트 |
| `assets/`, `templates/` | 디자인, 그래프, HTML 양식 |
| `AGENTS.md` | AI가 조사하고 문서를 작성할 때 따르는 지침 |

## 내용을 수정하는 방법

HTML은 스크립트가 만드는 파일이므로 직접 수정하지 않습니다. 직접 수정한 내용은 다음 실행 때 사라집니다.

1. `detail/`에서 해당 메뉴의 md 파일을 수정합니다.
2. 이 폴더에서 `python tools/build.py`를 실행합니다. Python 3만 있으면 됩니다.
3. 브라우저를 새로고침합니다.

IA나 WBS가 새 버전으로 바뀌면 `reference/fo-ia.csv`, `reference/fo-wbs.csv`를 교체합니다. `tools/build.py`에 적힌 원본 링크와 버전 이름도 함께 수정합니다.

AI에게 작업을 맡길 때는 `AGENTS.md`를 먼저 읽도록 요청합니다.

## 원본 자료

- [FO IA v0.8](https://docs.google.com/spreadsheets/d/1x7_LEWSvjLAYFSOMCt9-7nqSjj5eEh6W/edit?gid=146066869#gid=146066869)
- [WBS v4.0 (31주차)](https://docs.google.com/spreadsheets/d/1_MONHIbFDDfGiojbLILHaZn-1SCVcp6f/edit?gid=609554954#gid=609554954)
- [기획서 QA 폴더(Figma)](https://www.figma.com/files/folder/691856909)
