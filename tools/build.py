"""detail/*.md 와 reference/*.csv 를 읽어 사람용 HTML을 만든다.

실행: python tools/build.py
만드는 파일: index.html(전체), 파트.html(파트별 핵심), 파트/메뉴번호.html(메뉴별 문제)
HTML은 직접 고치지 않는다. 내용은 detail/*.md 를 고치고 다시 실행한다.
"""
import csv
import html
import re
from datetime import date, timedelta
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
# 파트 이름, 파일·폴더 이름, 소개 문장
PARTS = {
    "디자인": ("design", "누락된 화면과 상태, 화면마다 다른 형태와 문구를 정리했습니다."),
    "프론트엔드": ("frontend", "입력 규칙, 버튼 동작, 이동 흐름, 앱과 웹의 역할에서 확인할 내용을 정리했습니다."),
    "백엔드": ("backend", "API 개발에 필요한 값, 상태 정의, 정책에서 확인할 내용을 정리했습니다."),
    "앱": ("app", "앱(Native)과 웹의 개발 범위, 주고받을 값, 화면 ID에서 확인할 내용을 정리했습니다."),
}
LEVELS = ["높음", "보통", "낮음"]
# 결정되지 않은 내용이 기획서에 어떻게 적혀 있는지
MARKS = {
    "언급 없음": "필요한 정책이나 화면에 대한 설명이 없습니다. 누락인지 협의 중인지 알 수 없습니다.",
    "미결 표시": "[미결]이나 [확인 필요]로 적혀 있지만 담당자와 예정일이 없습니다.",
    "내용 불일치": "설명은 있지만 기획서 안에서 또는 IA와 서로 다릅니다.",
}
KEY_LIMIT = 3  # 메뉴 하나에서 파트별로 고르는 핵심 문제 수
# 번호(기획서 페이지 번호), 표시 이름, IA 분류(None이면 판매채널 시트), WBS 끝번호
MENUS = [
    ("01", "공통", ["공통"], ["1"]),
    ("02", "메인", ["메인"], ["2"]),
    ("03", "로그인 & 회원가입", ["회원/로그인"], ["3"]),
    ("04", "마이페이지", ["마이페이지"], ["4"]),
    ("05", "사용처 탐색", ["사용처"], ["5"]),
    ("06", "상품", ["상품"], ["6"]),
    ("07", "제휴카드", ["제휴카드"], ["7"]),
    ("08", "주문/결제", ["회원 주문/결제", "비회원 주문/결제"], ["8", "9"]),
    ("09", "프로모션/이벤트", ["프로모션/이벤트"], ["10"]),
    ("10", "쿠폰북", ["쿠폰북"], ["11"]),
    ("11", "공항안내", ["공항 안내"], ["12"]),
    ("12", "고객센터", ["고객센터"], ["13"]),
    ("13", "앱 설정", ["설정"], ["15"]),
    ("14", "기타(오류·로딩 등)", ["ETC"], ["14"]),
    ("15", "판매채널", None, ["16"]),
]
WBS_PREFIX = {"프론트엔드": "2.4.1.2.2", "백엔드": "2.4.1.3"}
# 조사에 사용한 버전의 원본 시트. reference/의 CSV를 새 버전으로 바꾸면 함께 수정한다.
IA_URL = "https://docs.google.com/spreadsheets/d/1x7_LEWSvjLAYFSOMCt9-7nqSjj5eEh6W/edit?gid=146066869#gid=146066869"
WBS_URL = "https://docs.google.com/spreadsheets/d/1_MONHIbFDDfGiojbLILHaZn-1SCVcp6f/edit?gid=609554954#gid=609554954"
# 색상표 단계: 우선순위 높음 개수의 시작값, 범례
HEAT_STEPS = [(0, "0개"), (1, "1~3개"), (4, "4~6개"), (7, "7~9개"), (10, "10개 이상")]
SITE = "더라운지 3.0 FO 상황판"
ACTIVE = ' class="bx-active"'


def esc(text):
    return html.escape(text, quote=True)


def split_ids(text):
    return [t.strip() for t in text.split(",") if t.strip()]


# ---------- 원본 읽기 ----------

def read_section(text, title):
    found = re.search(rf"^# {re.escape(title)}\n(.*?)(?=^#{{1,2}} |\Z)", text, re.M | re.S)
    return found.group(1) if found else ""


def read_flows(text):
    flows = []
    for block in re.split(r"^### ", read_section(text, "흐름"), flags=re.M)[1:]:
        chart = re.search(r"```mermaid\n(.*?)\n```", block, re.S).group(1)
        nodes = {k: split_ids(v) for k, v in re.findall(r"^- (\w+): (.+)$", block, re.M)}
        flows.append({"name": block.splitlines()[0], "chart": chart, "nodes": nodes})
    return flows


def read_details():
    items, menus = [], {}
    for path in sorted((ROOT / "detail").glob("*.md")):
        text = path.read_text(encoding="utf-8")
        no = path.name[:2]
        table = [line for line in read_section(text, "화면 ID와 구현 위치").splitlines() if line.startswith("|")]
        rows = [[c.strip() for c in line.strip("|").split("|")] for line in table]
        menus[no] = {**dict(re.findall(r"^(\w+): (.+)$", text.split("---")[1], re.M)),
                     "screens": rows[:1] + rows[2:], "flows": read_flows(text)}
        for block in re.split(r"^## ", text, flags=re.M)[1:]:
            item_id, name = block.splitlines()[0].split(" ", 1)
            fields = dict(re.findall(r"^- ([^:\n]+): (.+)$", block.split("```")[0], re.M))
            missing = [k for k in ("관점", "우선순위", "기획서 표시", "화면", "기획서", "문제", "정할 것", "제안") if k not in fields]
            parts, key = split_ids(fields.get("관점", "")), split_ids(fields.get("핵심", ""))
            if missing or fields["우선순위"] not in LEVELS or fields["기획서 표시"] not in MARKS or set(parts) - set(PARTS) or set(key) - set(parts):
                raise SystemExit(f"{path.name} {item_id}: 항목 형식 오류 {missing}")
            chart = re.search(r"```mermaid\n(.*?)\n```", block, re.S)
            items.append({"id": item_id, "menu": no, "name": name, "parts": parts, "key": key, "f": fields,
                          "chart": chart.group(1) if chart else ""})
    items.sort(key=lambda i: (i["menu"], LEVELS.index(i["f"]["우선순위"]), i["id"]))

    ids = {i["id"] for i in items}
    for no, menu in menus.items():
        used = {x for flow in menu["flows"] for v in flow["nodes"].values() for x in v}
        if used - ids:
            raise SystemExit(f"{no} 흐름: 없는 문제 번호 {used - ids}")
        for part in PARTS:
            keys = [i for i in items if i["menu"] == no and part in i["key"]]
            if len(keys) > KEY_LIMIT:
                raise SystemExit(f"{no} {part}: 핵심은 {KEY_LIMIT}개까지 고릅니다.")
    return items, menus


def read_csv(name):
    with open(ROOT / "reference" / name, encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f))


def count_screens():
    counts, category = {}, ""
    for row in read_csv("fo-ia.csv"):
        category = None if "판매채널" in row["source_sheet"] else row["category"].strip() or category
        counts[category] = counts.get(category, 0) + 1
    unknown = set(counts) - {None} - {c for m in MENUS for c in (m[2] or [])}
    if unknown:
        raise SystemExit(f"메뉴에 연결되지 않은 IA 분류: {unknown}")
    return {no: counts[None] if cats is None else sum(counts[c] for c in cats) for no, _, cats, _ in MENUS}


# ---------- 화면 조각 ----------

def table(heads, rows, wide=False):
    head = "".join(f'<th scope="col">{h}</th>' for h in heads)
    body = "".join("<tr>" + "".join(f"<td>{c}</td>" for c in row) + "</tr>" for row in rows)
    if wide:
        return f'<div class="wide"><table class="menus"><thead><tr>{head}</tr></thead><tbody>{body}</tbody></table></div>'
    return f"<table><thead><tr>{head}</tr></thead><tbody>{body}</tbody></table>"


def section(title, body, active=False):
    return f'<section>\n<h2{ACTIVE if active else ""}>{title}</h2>\n{body}\n</section>\n'


def figure(chart, caption):
    return (f'<figure class="diagram-frame"><div class="mermaid">\n{esc(chart)}\n</div>'
            f"<figcaption>{esc(caption)}</figcaption></figure>")


def level(name):
    return f'<span class="level level-{LEVELS.index(name) + 1}">{name}</span>'


def mark(name):
    return f'<span class="mark{" is-none" if name == "언급 없음" else ""}">{name}</span>'


def stat(label, value, href="", urgent=False):
    inner = f"<span>{label}</span><strong>{value}</strong>"
    style = "stat is-urgent" if urgent else "stat"
    return f'<a class="{style}" href="{href}">{inner}</a>' if href else f'<div class="{style}">{inner}</div>'


def state(menu):
    return f'<span class="state{" is-on" if menu else ""}">{menu["status"] if menu else "조사 전"}</span>'


def count_urgent(items):
    return sum(i["f"]["우선순위"] == "높음" for i in items)


def page(path, title, intro, body, menus, part="", menu_no=""):
    base = "../" * path.count("/")
    current = ' aria-current="page"'
    links = [f'<a href="{base}index.html"{"" if part else current}>전체 상황판</a>']
    links += [f'<a href="{base}{slug}.html"{current if name == part else ""}>{name}</a>'
              for name, (slug, _) in PARTS.items()]
    nav = f'<nav class="survey-nav" aria-label="파트 이동">{"".join(links)}</nav>'
    if part:
        slug = PARTS[part][0]
        links = [f'<a href="{base}{slug}.html"{"" if menu_no else current}>핵심</a>']
        for no, name, *_ in MENUS:
            if no in menus:
                links.append(f'<a href="{base}{slug}/{no}.html"{current if no == menu_no else ""}>{no} {esc(name)}</a>')
            else:
                links.append(f'<span title="조사 전">{no} {esc(name)}</span>')
        nav += f'<nav class="survey-nav menu-nav" aria-label="{part} 메뉴 이동">{"".join(links)}</nav>'
    # Figma, Google Sheets 같은 외부 링크만 새 창으로 연다.
    body = re.sub(r'<a (?=[^>]*href="https?://)', '<a target="_blank" rel="noopener" ', body)
    target = ROOT / path
    target.parent.mkdir(exist_ok=True)
    target.write_text(f"""<!doctype html>
<html lang="ko">
<head>
<meta charset="UTF-8" />
<meta name="viewport" content="width=device-width, initial-scale=1.0" />
<title>{esc(title)}</title>
<link rel="stylesheet" href="{base}assets/style/presentation-theme.css" />
<link rel="stylesheet" href="{base}assets/style/survey.css" />
</head>
<body>
<header>
<div class="type">{SITE if part else "FO 전수 조사"}</div>
<h1>{esc(title)}</h1>
<p>{esc(intro)}</p>
{nav}
</header>
<main>
{body}</main>
<footer><p>{esc(title)}</p></footer>
<script src="{base}assets/js/common.js"></script>
<script src="{base}assets/js/survey.js"></script>
<script src="{base}assets/js/mermaid.js"></script>
</body>
</html>
""", encoding="utf-8")


# ---------- 페이지 ----------

def progress_chart(screens, menus):
    """메뉴별 IA 행 수를 너비로 둔 조사 진행 막대."""
    total = sum(screens.values())
    done = sum(n for no, n in screens.items() if no in menus and menus[no]["status"] == "조사 완료")
    cells = ""
    for no, name, *_ in MENUS:
        status = menus[no]["status"] if no in menus else "조사 전"
        style = {"조사 완료": " is-done", "조사 전": ""}.get(status, " is-part")
        label = no if screens[no] / total > 0.04 else ""
        cells += (f'<li class="progress-cell{style}" style="flex-grow:{screens[no]}" tabindex="0" '
                  f'data-tip="{no} {esc(name)} · {screens[no]}행 · {status}">{label}</li>')
    return f"""<div class="progress"><p class="progress-title"><strong>조사 진행 {done / total:.0%}</strong> IA {total}행 중 {done}행</p>
<ul class="progress-bar" aria-label="메뉴별 조사 진행">{cells}</ul>
<p class="legend"><span><i class="swatch is-done"></i>조사 완료</span><span><i class="swatch"></i>조사 전</span><span>칸의 너비는 메뉴의 IA 행 수입니다.</span></p></div>"""


def heatmap(screens, items, menus):
    """세로는 메뉴, 가로는 파트. 우선순위 높음 개수를 색의 진하기로 표시한다."""
    rows = ""
    for no, name, *_ in MENUS:
        cells = ""
        for part, (slug, _) in PARTS.items():
            if no not in menus:
                cells += '<td class="heat is-empty">조사 전</td>'
                continue
            found = [i for i in items if i["menu"] == no and part in i["parts"]]
            urgent = count_urgent(found)
            step = next(n for n, (low, _) in reversed(list(enumerate(HEAT_STEPS))) if urgent >= low)
            cells += (f'<td class="heat heat-{step}"><a href="{slug}/{no}.html" data-tip="{no} {esc(name)} · {part} · '
                      f'높음 {urgent}개, 전체 {len(found)}개"><strong>{urgent}</strong> <small>/ {len(found)}</small></a></td>')
        rows += f'<tr><th scope="row">{no} {esc(name)}</th><td>{screens[no]}</td>{cells}</tr>'
    head = "".join(f'<th scope="col">{h}</th>' for h in ["메뉴", "IA 행", *PARTS])
    legend = "".join(f'<span><i class="swatch heat-{n}"></i>{label}</span>' for n, (_, label) in enumerate(HEAT_STEPS))
    return (f'<div class="wide"><table class="heatmap"><thead><tr>{head}</tr></thead><tbody>{rows}</tbody></table></div>\n'
            f'<p class="legend"><span>우선순위 높음</span>{legend}</p>')


def schedule_chart(menus):
    """메뉴별 프론트엔드·백엔드 계획 기간. 오늘 선과 남은 일수는 survey.js가 열 때마다 계산한다."""
    wbs = {r["WBS ID"]: r for r in read_csv("fo-wbs.csv")}
    plans = {}
    for no, _, _, tails in MENUS:
        for part, prefix in WBS_PREFIX.items():
            picked = [wbs[f"{prefix}.{t}"] for t in tails]
            plans[no, part] = [(date.fromisoformat(r["계획 시작"]), date.fromisoformat(r["계획 완료"])) for r in picked]
    days = [d for spans in plans.values() for span in spans for d in span]
    start = min(days).replace(day=1)
    end = (max(days).replace(day=1) + timedelta(days=32)).replace(day=1)
    span = (end - start).days

    def left(day):
        return (day - start).days / span * 100

    months, day = "", start
    while day < end:
        following = (day + timedelta(days=32)).replace(day=1)
        label = f"{day.year % 100}년 {day.month}월" if day == start or day.month == 1 else f"{day.month}월"
        months += f'<span style="left:{left(day):.2f}%;width:{left(following) - left(day):.2f}%">{label}</span>'
        day = following
    rows = ""
    for no, name, *_ in MENUS:
        bars = ""
        for lane, part in enumerate(WBS_PREFIX):
            for n, (a, b) in enumerate(plans[no, part]):
                kind = ["회원 ", "비회원 "][n] if len(plans[no, part]) > 1 else ""
                # 회원·비회원 기간은 겹치므로 같은 줄에 두고 비회원은 테두리로 구분한다.
                bars += (f'<span class="bar bar-{PARTS[part][0]}{" is-second" if n else ""}" tabindex="0" style="left:{left(a):.2f}%;'
                         f'width:{left(b + timedelta(days=1)) - left(a):.2f}%;top:{8 + lane * 14}px" data-start="{a}" data-end="{b}" '
                         f'data-tip="{no} {esc(name)} · {kind}{part} · {a:%y.%m.%d}~{b:%y.%m.%d}"></span>')
        status = menus[no]["status"] if no in menus else "조사 전"
        rows += (f'<div class="gantt-row" data-status="{status}"><div class="gantt-name">{no} {esc(name)}</div>'
                 f'<div class="gantt-track">{bars}</div><div class="gantt-state">{status}</div></div>')
    return f"""<p class="legend"><span><i class="swatch bar-frontend"></i>프론트엔드</span><span><i class="swatch bar-backend"></i>백엔드</span></p>
<div class="wide"><div class="gantt" data-start="{start}" data-end="{end}">
<div class="gantt-row gantt-head"><div class="gantt-name">메뉴</div><div class="gantt-track">{months}</div><div class="gantt-state">조사 상태</div></div>
{rows}</div></div>"""


def request_section(items):
    """기획서에 어떻게 적혀 있는지 집계하고, 정책이 정해지기 전에 요청할 표시 방법을 안내한다."""
    rows = []
    for name, text in MARKS.items():
        found = [i for i in items if i["f"]["기획서 표시"] == name]
        rows.append([mark(name), text, f"{len(found)}개", f"{count_urgent(found)}개"])
    formats = table(["상태", "적을 내용", "작성 예시"], [
        ["확정", "정해진 정책", "[확정] 정책 내용"],
        ["협의 중", "협의할 내용, 담당자, 예정일", "[협의 중] 로그인 유지 기간 (담당자 이름, 결정 예정일)"],
        ["추가 예정", "추가할 내용, 담당자, 예정일", "[추가 예정] 휴면 해제 화면 (담당자 이름, 추가 예정일)"],
        ["해당 없음", "적용하지 않는 이유", "[해당 없음] 적용하지 않는 이유"]])
    return f"""<p>모든 정책을 바로 확정해 달라는 요청이 아닙니다. 아직 정해지지 않았더라도 필요한 정책마다 설명(Description)에 현재 상태를 적어 달라는 요청입니다. 상태를 알아야 먼저 개발할 화면과 기다릴 화면을 나눌 수 있습니다.</p>
<h3>현재 기획서의 표시 상태</h3>
{table(["구분", "의미", "문제", "우선순위 높음"], rows)}
<h3>설명에 적을 상태</h3>
{formats}"""


def build_index(items, menus):
    screens = count_screens()
    done = [f"{no} {esc(name)}" for no, name, *_ in MENUS if no in menus]
    cards = stat("전체 문제", len(items)) + stat("우선순위 높음", count_urgent(items), urgent=True)
    cards += "".join(stat(p, sum(p in i["parts"] for i in items), f"{slug}.html") for p, (slug, _) in PARTS.items())
    body = section("1. 조사 현황", f"""<div class="stats">{cards}</div>
{progress_chart(screens, menus)}
<p>메뉴 {len(MENUS)}개 중 {len(done)}개를 조사했습니다({", ".join(done)}). 여러 파트에 해당하는 문제는 각 파트에 중복 집계합니다.</p>""", True)
    body += section("2. 메뉴 × 파트별 문제", "<p>큰 숫자는 우선순위 높음의 문제 수입니다. <span class='desktop-only'>작은 숫자는 전체 문제 수입니다.</span> 칸을 선택하면 해당 메뉴로 이동합니다.</p>\n"
                    + heatmap(screens, items, menus))
    body += section("3. 기획 요청 사항", request_section(items))
    body += section("4. 메뉴별 개발 일정", "<p>WBS v4.0(31주차)의 계획일이며 실제 진행 상황과 다를 수 있습니다. "
                    "조사 전이면서 계획상 개발 기간이거나 30일 안에 시작하는 메뉴는 오른쪽에 빨간색 표시가 붙습니다.</p>\n" + schedule_chart(menus))
    body += section("5. 조사 범위", table(["구분", "대상"], [
        ["포함", "사용자가 이용하는 FO 화면 전체. 하이브리드 앱, 모바일 웹, PC 웹, 판매채널"],
        ["제외", "현장운영(OO, OO-K), 파트너오피스(PO, PO-K), 경영진 대시보드. 추후 필요하면 추가합니다."]]))
    body += section("6. 원본 자료", table(["자료", "내용"], [
        [f'<a href="{IA_URL}">FO IA v0.8</a>', "화면 ID, Native와 Web view 구분, 메뉴 구조"],
        [f'<a href="{WBS_URL}">WBS v4.0 (31주차)</a>', "프론트엔드, 백엔드, 앱의 계획 일정"]]))
    page("index.html", SITE, "기획서에서 누락되었거나 서로 다른 내용을 디자인, 프론트엔드, 백엔드, 앱 파트로 나눠 정리했습니다.",
         body, menus)


def build_part(part, items, menus):
    slug, intro = PARTS[part]
    mine = [i for i in items if part in i["parts"]]
    wbs = {r["WBS ID"]: r for r in read_csv("fo-wbs.csv")}

    def period(row):
        return f'{row["계획 시작"][2:].replace("-", ".")}~{row["계획 완료"][2:].replace("-", ".")}'

    body = ""
    for no, name, *_ in MENUS:
        keys = [i for i in mine if i["menu"] == no and part in i["key"]]
        if keys:
            body += f"<h3>{no} {esc(name)}</h3>\n"
        for i in keys:
            body += (f'<a class="key" href="{slug}/{no}.html#{i["id"]}"><strong>{esc(i["name"])}</strong>'
                     f'<span>{esc(i["f"]["문제"])}</span></a>\n')
    body = section("1. 가장 중요한 점", body, True)

    planned = part in WBS_PREFIX
    rows = []
    for no, name, _, tails in MENUS:
        found = [i for i in mine if i["menu"] == no]
        label = f'<a href="{slug}/{no}.html">{no} {esc(name)}</a>' if no in menus else f"{no} {esc(name)}"
        nums = [sum(i["f"]["우선순위"] == lv for i in found) if no in menus else "-" for lv in LEVELS]
        plan = ["<br />".join(period(wbs[f"{WBS_PREFIX[part]}.{t}"]) for t in tails)] if planned else []
        rows.append([label, state(menus.get(no)), *nums, *plan])
    note = "<p>일정은 WBS v4.0(31주차)의 계획일이며 실제 진행 상황과 다를 수 있습니다. 08 주문/결제는 회원, 비회원 순서입니다.</p>\n" if planned else ""
    body += section("2. 메뉴별 현황", note + table(["메뉴", "조사", *LEVELS, *(["계획"] if planned else [])], rows, wide=True))
    if part == "앱":
        rows = [[esc(r["작업명"]), period(r)] for r in wbs.values()
                if r["파트"] == "앱(Flutter)" and r["WBS ID"].count(".") > 3]
        body += section("3. 앱 개발 계획", "<p>WBS v4.0(31주차)의 앱(Flutter) 계획일입니다. 각 작업을 시작하기 전에 앱과 웹의 구분을 정해야 합니다.</p>\n"
                        + table(["작업", "계획"], rows))
    page(f"{slug}.html", f"{part} 파트", intro, body, menus, part)


def flow_figures(part, menu, by_id):
    """이 파트의 문제가 있는 단계만 빨간색으로 칠한다. 해당하는 단계가 없는 흐름은 생략한다."""
    out = ""
    for flow in menu["flows"]:
        bad = [n for n, ids in flow["nodes"].items() if any(part in by_id[x]["parts"] for x in ids)]
        if bad:
            chart = (f'{flow["chart"]}\n  classDef bad fill:#fbeff0,stroke:#d63d4a,color:#1e2124\n'
                     f'  class {",".join(bad)} bad')
            out += f'<h3>{esc(flow["name"])}</h3>\n' + figure(chart, f"빨간색: {part} 파트에서 확인할 문제가 있는 단계")
    return out


def screen_table(rows, part, by_id):
    """화면별 IA ID와 앱·웹 구분 표. 문제 번호는 그 문제가 있는 페이지로 연결한다."""
    def cell(text):
        if text not in by_id:
            return esc(text)
        item = by_id[text]
        slug = PARTS[part if part in item["parts"] else item["parts"][0]][0]
        return f'<a href="../{slug}/{item["menu"]}.html#{text}">{text}</a>'

    return ("<p>IA의 표시와 프론트엔드의 제안을 비교한 표입니다. 제안은 확정된 내용이 아닙니다.</p>\n"
            + table([esc(c) for c in rows[0]], [[cell(c) for c in r] for r in rows[1:]], wide=True))


def issue(i, part):
    f = i["f"]
    others = [f'<a href="../{PARTS[p][0]}/{i["menu"]}.html#{i["id"]}">{p}</a>' for p in i["parts"] if p != part]
    links = [f'<a href="{esc(f["기획서"])}">기획서 보기</a>']
    if f.get("댓글 위치", "").startswith("https://"):
        links.append(f'<a href="{esc(f["댓글 위치"])}">댓글 위치</a>')
    meta = [i["id"], esc(f["화면"]), *links] + ([f'함께 확인할 파트: {", ".join(others)}'] if others else [])
    return (f'<article class="issue" id="{i["id"]}"><h3>{level(f["우선순위"])} {mark(f["기획서 표시"])} {esc(i["name"])}</h3>'
            f'<p>{esc(f["문제"])}</p>'
            + (figure(i["chart"], f'{f["화면"]} 기준') if i["chart"] else "")
            + f'<dl><dt>결정 사항</dt><dd>{esc(f["정할 것"])}</dd><dt>제안</dt><dd>{esc(f["제안"])}</dd></dl>'
            f'<p class="meta">{" · ".join(meta)}</p></article>\n')


def build_menu(part, no, name, items, menus):
    menu, by_id = menus[no], {i["id"]: i for i in items}
    mine = [i for i in items if i["menu"] == no and part in i["parts"]]
    sections = []
    flows = flow_figures(part, menu, by_id)
    if flows:
        sections.append(("흐름과 확인할 지점", flows))
    if part == "앱" and menu["screens"]:
        sections.append(("화면 ID와 앱·웹 구분", screen_table(menu["screens"], part, by_id)))
    for lv in LEVELS:
        found = [i for i in mine if i["f"]["우선순위"] == lv]
        if found:
            sections.append((f"우선순위 {lv} {len(found)}개", "".join(issue(i, part) for i in found)))
    if not mine:
        sections.append(("확인할 문제", f"<p>{part} 파트에서 확인할 문제를 찾지 못했습니다.</p>"))
    body = "".join(section(f"{n}. {t}", b, n == 1) for n, (t, b) in enumerate(sections, 1))
    page(f"{PARTS[part][0]}/{no}.html", f"{no} {name} · {part}", f'조사 범위: {menu["scope"]}', body, menus, part, no)


if __name__ == "__main__":
    all_items, all_menus = read_details()
    build_index(all_items, all_menus)
    for part_name in PARTS:
        build_part(part_name, all_items, all_menus)
        for menu_no, menu_name, *_ in MENUS:
            if menu_no in all_menus:
                build_menu(part_name, menu_no, menu_name, all_items, all_menus)
    print(f"문제 {len(all_items)}개, HTML {1 + len(PARTS) * (1 + len(all_menus))}개 생성")
