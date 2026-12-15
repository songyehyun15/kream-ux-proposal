# 글자/ 폴더의 .txt 파일을 읽어 장면에 넣는다.
#   기준.json = 마지막으로 글자 파일을 뽑았을 때 코드에 있던 글. 이것과 다른 줄만 "고친 글"로 보고 바꿔 넣는다.
#   장면 구조를 바꿔 줄 수가 달라졌으면:  python3 만들기/build.py 출력.html --다시뽑기
import difflib, html, json, os, re, sys, unicodedata
from urllib.parse import quote

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
DIR = os.path.join(ROOT, "글자")
BASE = os.path.join(HERE, "기준.json")
SYNC = "--다시뽑기" in sys.argv
REPO = "https://github.com/songyehyun15/kream-ux-proposal"
CI = bool(os.environ.get("GITHUB_ACTIONS"))
TAGS = {"<b>": "굵게", '<span class="r">': "빨강", '<span class="g">': "초록", '<b class="r">': "굵은빨강", '<b class="g">': "굵은초록"}
SELLER = {"<b>": "굵게", "<i>": "빨강", "<em>": "초록"}
base = json.load(open(BASE, encoding="utf-8")) if os.path.exists(BASE) else {}
new, errors, done = {}, [], {}

def warn(msg):
    print("::warning::" + msg if CI else "알림: " + msg)
def err(path, line, msg):
    rel = os.path.relpath(path, ROOT)
    errors.append(f"{rel} {line}번째 줄: {msg}")
    print(f"::error file={rel},line={line}::{msg}" if CI else "오류: " + errors[-1])

# ── 장면 HTML에서 글 조각 찾기 ──
def pieces(body, tags):
    """글이 이어지는 구간을 (시작, 끝) 위치로 돌려준다. 굵게 · 색 · 줄바꿈은 글 안에 남긴다."""
    toks, pos = [], 0
    for m in re.finditer(r"<!--.*?-->|<[^>]+>", body, re.S):
        if m.start() > pos: toks.append(("t", pos, m.start()))
        toks.append(("g", m.start(), m.end())); pos = m.end()
    if pos < len(body): toks.append(("t", pos, len(body)))
    runs, cur = [], []
    def close():
        nonlocal cur
        st, bad = [], set()
        for i, (k, a, b) in enumerate(cur):
            s = body[a:b]
            if k == "t" or s == "<br>": continue
            if s.startswith("</"):
                if st and re.match(r"<(\w+)", body[cur[st[-1]][1]:]).group(1) == s[2:-1]: st.pop()
                else: bad.add(i)
            else: st.append(i)
        bad |= set(st); part = []
        for i, t in enumerate(cur + [None]):
            if t is None or i in bad:
                trim(part); part = []
            else: part.append(t)
        cur = []
    def trim(p):
        blank = lambda t: (t[0] == "t" and not body[t[1]:t[2]].strip()) or body[t[1]:t[2]] == "<br>"
        while p:
            if blank(p[0]): p = p[1:]
            elif blank(p[-1]): p = p[:-1]
            elif p[0][0] == "g" and wraps(p): p = p[1:-1]
            else: break
        if not p: return
        a, b = p[0][1], p[-1][2]
        a += len(body[a:b]) - len(body[a:b].lstrip()); b -= len(body[a:b]) - len(body[a:b].rstrip())
        before = body[body.rfind("<", 0, a):a]
        if 'id="pfN"' in before or 'id="bigN"' in before: return   # 화면이 움직이며 스스로 바꾸는 숫자
        m = re.search(r'data-count="([\d.]+)"', before)            # 0부터 세어 올라가는 숫자는 도착할 값을 보여 준다
        if m: c = a - len(before); runs.append((c + m.start(1), c + m.end(1))); return
        if re.search(r"[0-9A-Za-z가-힣]", html.unescape(re.sub(r"<[^>]+>", "", body[a:b]))): runs.append((a, b))
    def wraps(p):
        d = 0
        for i, (k, a, b) in enumerate(p):
            s = body[a:b]
            if k == "g" and s != "<br>": d += -1 if s.startswith("</") else 1
            if d == 0: return i == len(p) - 1
        return False
    closers = {"</" + re.match(r"<(\w+)", t).group(1) + ">" for t in tags}
    for t in toks:
        if t[0] == "g" and body[t[1]:t[2]] not in tags and body[t[1]:t[2]] not in closers and body[t[1]:t[2]] != "<br>": close()
        else: cur.append(t)
    close()
    return runs

def show(s, tags):
    """HTML 조각을 글자 파일에 쓸 모양으로"""
    out, st = "", []
    for x in re.split(r"(<[^>]+>)", re.sub(r"\s+", " ", s)):
        if x == "<br>": out = out.rstrip() + "\n"
        elif x.startswith("</"): out += f"</{st.pop()}>"
        elif x.startswith("<"): st.append(tags[x]); out += f"<{tags[x]}>"
        else: out += html.unescape(x)
    return "\n".join(l.strip() for l in out.split("\n"))

def to_html(s, tags):
    """글자 파일의 글을 HTML 조각으로. 잘못 쓴 표시는 ValueError"""
    back, out, st = {v: k for k, v in tags.items()}, "", []
    for x in re.split(r"(</?[가-힣]+>)", s):
        m = re.fullmatch(r"<(/?)([가-힣]+)>", x)
        if not m: out += html.escape(x, quote=False).replace("\n", "<br>"); continue
        if m.group(2) not in back: raise ValueError(f"{x} 는 쓸 수 없는 표시예요. 쓸 수 있는 표시: " + ", ".join(f"<{v}>" for v in tags.values()))
        if m.group(1):
            if not st or st.pop() != m.group(2): raise ValueError(f"{x} 앞에 짝이 되는 <{m.group(2)}> 가 없어요")
            out += "</" + re.match(r"<(\w+)", back[m.group(2)]).group(1) + ">"
        else: st.append(m.group(2)); out += back[m.group(2)]
    if st: raise ValueError(f"<{st[-1]}> 를 닫는 </{st[-1]}> 가 없어요")
    return out

# ── 글자 파일 ──
def find(sid):
    for f in sorted(os.listdir(DIR)) if os.path.isdir(DIR) else []:
        p = os.path.join(DIR, f)
        if f.endswith(".txt") and re.search(rf"^#\s*장면\s*:\s*{sid}\s*$", open(p, encoding="utf-8-sig").read(), re.M): return p
def read(path):
    out, cur = {}, None
    for i, l in enumerate(open(path, encoding="utf-8-sig").read().replace("\r", "").split("\n"), 1):
        l = unicodedata.normalize("NFC", l)
        if l.startswith("#") or not l.strip(): continue
        m = re.match(r"\s*(\d{1,3})\s*[|｜](.*)$", l)
        if m:
            cur = int(m.group(1))
            if cur in out: err(path, i, f"{cur:03d}번이 두 번 있어요"); continue
            out[cur] = [m.group(2).strip(), i]
        elif cur is None: err(path, i, "번호가 없는 줄이에요. 앞에 # 을 붙이거나 지워 주세요")
        else: out[cur][0] = (out[cur][0] + "\n" + l.strip()).strip("\n")
    return out

def apply(sid, title, body):
    tags = SELLER if sid == "seller" else TAGS
    P = pieces(body, tags); now = [show(body[a:b], tags) for a, b in P]
    old = base.get(sid, now); path = find(sid); edits = {}
    if path:
        T = read(path)
        for n, (t, line) in T.items():
            if not 1 <= n <= len(old): err(path, line, f"{n:03d}번은 없는 번호예요. 줄을 새로 늘릴 수는 없어요"); continue
            if t == old[n-1]: continue
            try:
                if n <= len(P) and body[:P[n-1][0]].endswith('data-count="') and not re.fullmatch(r"\d+(\.\d+)?", t): raise ValueError(f"{n:03d}번은 세어 올라가는 숫자라서 숫자만 쓸 수 있어요")
                edits[n-1] = (to_html(t, tags), t, line)
            except ValueError as e: err(path, line, str(e))
        for n in range(1, len(old) + 1):
            if n not in T: warn(f"{os.path.relpath(path, ROOT)}: {n:03d}번 줄이 없어서 원래 글을 그대로 썼어요")
    # 코드 쪽 글이 달라졌으면 같은 글끼리 짝지어 옮긴다
    pos = {}
    for tag, i1, i2, j1, j2 in difflib.SequenceMatcher(None, old, now, autojunk=False).get_opcodes():
        if tag == "equal" or (tag == "replace" and i2 - i1 == j2 - j1): pos.update(zip(range(i1, i2), range(j1, j2)))
    put = {pos[i]: e for i, e in edits.items() if i in pos}
    for i in edits:
        if i not in pos: err(path, edits[i][2], f"{i+1:03d}번이 있던 자리가 장면에서 없어졌어요. --다시뽑기 가 필요해요")
    for j in sorted(put, reverse=True): a, b = P[j]; body = body[:a] + put[j][0] + body[b:]
    done[sid] = (title, [put[j][1] if j in put else t for j, t in enumerate(now)], path); new[sid] = now
    if put: print(f"고친 글 {len(put)}줄: {html.unescape(title)}")
    return body

def finish(order):
    if errors: sys.exit(f"\n글자 파일에 고칠 곳이 {len(errors)}군데 있어요. 링크는 바꾸지 않고 그대로 둡니다.")
    print("글자 파일", sum(1 for d in done.values() if d[2]), "개를 읽었어요")
    for sid, d in done.items():
        if not d[2] and not SYNC: warn(f"{d[0]} 장면의 글자 파일을 찾지 못해서 원래 글을 썼어요")
    if not SYNC: return
    pages = json.load(open(os.path.join(HERE, "쪽.json"), encoding="utf-8")) if os.path.exists(os.path.join(HERE, "쪽.json")) else {}
    os.makedirs(DIR, exist_ok=True); table = ["| 쪽 | 장면 | |", "|---|---|---|"]
    for sid in order:
        if sid not in done: continue
        title, L, path = done[sid]
        title = html.unescape(title); p = pages.get(sid)
        if path: os.remove(path)
        pg = "" if not p else f" ({p[0]}쪽)" if p[0] == p[1] else f" ({p[0]}~{p[1]}쪽)"
        name = f"{order.index(sid)+1:02d} {title}{pg}.txt".replace("/", ",")
        head = f"# {title}{pg}\n# 장면: {sid}\n# 번호 | 오른쪽 글만 고치세요. 번호는 그대로 두세요. 엔터를 치면 화면에서도 줄이 바뀝니다.\n\n"
        # 엔터로 나눈 줄은 같은 자리에 맞춰 들여 쓴다
        open(os.path.join(DIR, name), "w", encoding="utf-8").write(head + "\n".join(f"{i:03d} | " + t.replace("\n", "\n      ") for i, t in enumerate(L, 1)) + "\n")
        table.append(f"| {pg[2:-2] if pg else ''} | {title} | [고치기]({REPO}/edit/main/{quote('글자/' + name)}) |")
    rd = os.path.join(ROOT, "README.md"); r = open(rd, encoding="utf-8").read()
    open(rd, "w", encoding="utf-8").write(re.sub(r"<!--표-->.*?<!--표 끝-->", lambda m: "<!--표-->\n" + "\n".join(table) + "\n<!--표 끝-->", r, flags=re.S))
    json.dump(new, open(BASE, "w", encoding="utf-8"), ensure_ascii=False, indent=0)
    print("글자 파일을 새로 뽑았어요:", len(done), "장면")
