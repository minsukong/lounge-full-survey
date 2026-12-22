# 가져온 자료 출처

2026-12-22에 `lounge-docs`(커밋 `90dc14f` 기준 작업 폴더)에서 복사했습니다. 원본은 `lounge-docs`이며, 여기 있는 것은 전수 조사용 사본입니다. 내용을 고칠 때는 원본을 고치고 다시 복사합니다. 사본 안의 상대 링크는 `lounge-docs` 위치 기준이라 일부 열리지 않습니다.

| 이 폴더 | 원본 | 쓰임 |
| --- | --- | --- |
| `../assets/` | `docs/assets/style/presentation-theme.css`, `docs/assets/js/common.js`, `mermaid.js` | 사람용 HTML 디자인, 목차, 다이어그램 |
| `../templates/index.html` | `docs/templates/index.html` | 사람용 HTML 양식 |
| `fo-ia.csv` | `docs/workflow/ia-inventory.csv` | FO 화면 목록. `TO-BE  FO_APPWEB`과 `TO-BE  FO_판매채널` 행만 추림(IA v0.8) |
| `fo-wbs.csv` | `docs/workflow/documents/`의 WBS v4.0(31주차) `Schedule` 탭 | FO 프론트엔드(2.4.1.2), 백엔드 API(2.4.1.3), 앱(2.4.1.5) 일정. 담당자 정보는 뺌 |
| `ia-baseline.md`, `ia-audit.md` | `docs/workflow/` | IA·WBS 기준과 ID 오류 |
| `decisions.md`, `contract-review.md` | `docs/workflow/` | 결정 목록, API·Bridge 계약 검토 기준 |
| `gaps/` | `docs/workflow/gaps/` | 이미 찾은 기획·IA 문제 |
| `project.md`, `ui.md`, `lounge-design-guide.md`, `accessibility.md`, `app_external_payment.md` | `docs/ai/` | 프로젝트·디자인·접근성·앱 결제 기준 |
| `fo-order-cs-review-1221.md` | 프로젝트 파일 `planning-handover/fo-yjh-questions.md` | 12/21 주문·선물함·고객센터 검토 결과. 이전 복사본 기준이라 최신 기획서와 다시 대조해야 함 |

Mermaid는 원본과 같이 CDN에서 불러오므로 다이어그램을 보려면 인터넷 연결이 필요합니다.
