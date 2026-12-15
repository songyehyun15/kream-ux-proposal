#!/usr/bin/env python3
# KREAM 최종 발표 덱 만들기
#   python3 만들기/build.py 출력.html
# 화면에 보이는 글은 이 파일이 아니라 글자/ 폴더의 .txt 파일에서 고친다.
# 장면의 구조 · 그림 · 모양을 바꿀 때만 이 파일과 v20.css를 고친다.
import base64, os, re, sys
import html as _h

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, "..", "site", "index.html")

sys.path.insert(0, HERE)
import textfiles as TF

def img(name):
    with open(os.path.join(HERE, "img", name + ".jpg"), "rb") as f:
        return "data:image/jpeg;base64," + base64.b64encode(f.read()).decode()
# 사용자 테스트 성공 여부 (과업 1~8, 참여자 5명 순서)
ASIS = {1:"××○○○",2:"×△○××",3:"○×○××",4:"××△××",5:"×○×○△",6:"△×△××",7:"△△○○○",8:"××○×○"}
TOBE = {1:"○○○○○",2:"○△○○○",3:"○×○×○",4:"○○○○○",5:"○○○○○",6:"○○○○○",7:"○○○○○",8:"○○○○○"}
CLS = {"○":"ok","△":"pt","×":"no"}
def sc(s): return s.count("○")
def ev(*items):
    return '<div class="ev"><span class="evk">근거</span>' + "".join(f'<span class="evi"><b>{a}</b><span>{b}</span></span>' for a,b in items) + '</div>'

W = []
def pin(sid, title, body, steps=None, beat=420):
    if steps is None:
        ss = [int(x) for x in re.findall(r'data-s="(\d+)"', body)]
        steps = max(ss) if ss else 0
    W.append(f'<section class="sec pin" id="{sid}" data-title="{title}" data-steps="{steps}" data-beat="{beat}"><div class="pin-in scene dark">{body}</div></section>')
# 프리텐다드를 파일 안에 넣어 인터넷 없이도 같은 폰트로 보이게 한다 (font/sub.py로 다시 만들 수 있음)
PT_LINK = '<link rel="stylesheet" href="https://cdn.jsdelivr.net/npm/pretendard@1.3.9/dist/web/variable/pretendardvariable-dynamic-subset.min.css">'
def ptfont(n):
    b = base64.b64encode(open(os.path.join(HERE, "font", n + ".woff2"), "rb").read()).decode()
    return f'<style>@font-face{{font-family:"Pretendard Variable";font-weight:45 930;font-style:normal;font-display:block;src:url(data:font/woff2;base64,{b}) format("woff2")}}</style>'
# 팀원이 만든 인트로 · 아웃트로: 원본 파일은 그대로 두고, 덱이 보내는 단계 신호를 받는 줄만 빌드할 때 붙인다
BRIDGE = {"intro_team.html": """
let coldActive=false;
addEventListener('message',e=>{
  const d=e.data;
  if(e.source!==parent||!d||typeof d.cold!=='number')return;
  const n=clamp(d.cold|0,0,5),changed=coldActive!==d.active;
  coldActive=d.active;
  if(n>0)unlock();
  if(!ready){pendingK=n;return}
  if(coldActive)startLoop();
  if(n!==k)setK(n,true);
  if(changed&&n===0){
    tw.cam.snap(INTRO.slice());
    if(coldActive)tw.cam.to(KEYS[0].slice(),4.2,0,eio,NOW());
  }
})""",
          "outro_team.html": "addEventListener('message',e=>{const d=e.data;if(!d||typeof d.outro!=='number')return;const on=d.outro>0;if(on!==started)move(on?1:-1)})"}
def iframe(sid, fid, title, path, steps):
    doc = open(os.path.join(HERE, path), encoding="utf-8").read()
    if path == "seller.html":
        assert doc.count(PT_LINK) == 1
        doc = doc.replace(PT_LINK, ptfont("pretendard_seller"))
        _i, _j = doc.index('<div class="txt" id="t0">'), doc.index('<div class="txt" id="t10">')
        # 마지막 가격 설명의 라벨도 본문 뒤에 이어서 편집한다.
        labels = re.findall(r'<div class="chipz"[^>]*>.*?(<small>.*?</small>)', doc[:_i])
        body, *edited = TF.apply(sid, title, "<!--label-->".join([doc[_i:_j], *labels])).split("<!--label-->")
        doc = doc[:_i] + body + doc[_j:]
        for old, new in zip(labels, edited):
            doc = doc.replace(old, new, 1)
        # 라벨 · 설명표까지 프리텐다드로 (실제 KREAM 앱 화면 위에 덧댄 가격 글자만 앱 폰트 유지)
        doc = doc.replace("</style>\n</head>", "</style></head>") if "</style>\n</head>" in doc else doc
        assert doc.count("</head>") == 1
        doc = doc.replace("</head>", '<style>.mono,.mrow>p,.mk{font-family:var(--f)!important;letter-spacing:.01em!important}header b,#ask,.chipz,.chipz *{font-family:var(--f)!important}.pricez,.pz,.tz{font-family:-apple-system,"Apple SD Gothic Neo",var(--f)!important}</style></head>')
    if path == "intro_team.html":
        # 숨은 상태에서도 미리 렌더하되 시간은 표지를 넘길 때부터 흐르게 한다.
        start = "tw.cam.snap(INTRO.slice());tw.cam.to(KEYS[0].slice(),4.2,0,eio,t0)"
        assert doc.count(start) == 1
        doc = doc.replace(start, start.replace(";tw.cam.to", ";if(coldActive)tw.cam.to"))
        # 화면 경계에서 IntersectionObserver가 초기화 중에 켜져도
        # buildHand가 화면 재질을 만든 뒤에만 첫 프레임을 요청한다.
        loop = "function startLoop(){if(!running){running=true;requestAnimationFrame(loop)}}"
        assert doc.count(loop) == 1
        doc = doc.replace(loop, "function startLoop(){if(!running){running=true;if(ready)requestAnimationFrame(loop)}}")
        doc = doc.replace("function loop(ms){if(!running){", "function loop(ms){if(!coldActive||!running){running=false;")
    if path in BRIDGE:
        _k = "addEventListener('keydown',handleInput)\n"
        assert doc.count(_k) == 1, path
        doc = doc.replace(_k, _k + BRIDGE[path] + "\n")
    W.append(f'<section class="sec pin" id="{sid}" data-title="{title}" data-steps="{steps}" data-beat="420"><div class="pin-in scene dark" style="padding:0">'
             f'<iframe id="{fid}" title="{title}" allow="autoplay" srcdoc="{_h.escape(doc, quote=True)}" style="position:absolute;inset:0;width:100%;height:100%;border:0;pointer-events:none;background:#0c0c0c"></iframe></div></section>')
def bz(name, cls=""):
    return f'<div class="bz {cls}"><img src="{img(name)}" alt=""></div>'

CROP = {"a_detail":(12,905,440,1045),"a_option":(10,330,415,620),"a_buy":(10,850,618,1000),"a_95list":(322,340,622,700),"a_checkout":None,
        "a_tax":(18,240,612,690),"a_buy95":(20,885,610,1190),"a_warehouse":(30,445,600,590),
        "a_sise_more":(16,525,614,960)}
# 한 STOP 안에서 한 번 더 누르면 이어지는 화면: 다음 화면, 카메라가 옮겨 갈 영역, 강조 영역, 누르는 곳(628 × 1365 기준)
JSTEP = {"a_sise_more": ("a_sise_sheet", (16,315,614,740), (16,318,614,478), (313,921))}
IW, IH = 628, 1365
def jphone(name):
    if CROP.get(name) is None:
        SW = 360; L0 = (1040-SW)/2; T0 = (840-IH*SW/IW)/2
        return (f'<div class="jcam" style="--s:1;--z0:none"><div class="jsc" style="left:{L0:.1f}px;top:{T0:.1f}px;width:{SW}px">'
                f'<img src="{img(name)}" alt=""></div></div>')
    x0,y0,x1,y1 = CROP[name]
    PWD, PHT, SW = 1040, 840, 360
    k = SW/IW; SH = IH*k
    L0, T0 = (PWD-SW)/2, (PHT-SH)/2
    cw, ch = (x1-x0)*k, (y1-y0)*k
    s = max(min(0.86*PWD/cw, 0.62*PHT/ch, 3.4), PWD/SW)  # 화면이 패널을 꽉 채우게
    cx, cy = (x0+x1)/2*k, (y0+y1)/2*k
    Lf, Tf = min(0, max(PWD - SW*s, PWD/2 - s*cx)), PHT/2 - s*cy
    a, bb = L0 - Lf/s, T0 - Tf/s
    box = lambda b: f'left:{b[0]/IW*100:.2f}%;top:{b[1]/IH*100:.2f}%;width:{(b[2]-b[0])/IW*100:.2f}%;height:{(b[3]-b[1])/IH*100:.2f}%'
    z1, more = "none", ""
    if name in JSTEP:
        # 같은 배율에서 카메라만 다음 영역으로 옮기고, 누른 뒤 다음 화면이 아래에서 올라온다
        nxt, cam2, hl2, (tx, ty) = JSTEP[name]
        cx2, cy2 = (cam2[0]+cam2[2])/2*k, (cam2[1]+cam2[3])/2*k
        Lf2, Tf2 = min(0, max(PWD - SW*s, PWD/2 - s*cx2)), PHT/2 - s*cy2
        z1 = f"translate({Lf2-Lf:.1f}px,{Tf2-Tf:.1f}px)"
        more = (f'<img class="j2i" src="{img(nxt)}" alt=""><i class="hl h2" style="{box(hl2)}"></i>'
                f'<b class="jtap" style="left:{tx/IW*100:.2f}%;top:{ty/IH*100:.2f}%"></b>')
    return (f'<div class="jcam" style="--s:{s:.3f};--z0:translate({a:.1f}px,{bb:.1f}px) scale({1/s:.4f});--z1:{z1}">'
            f'<div class="jsc" style="left:{Lf:.1f}px;top:{Tf:.1f}px;width:{SW*s:.1f}px"><img src="{img(name)}" alt="">'
            f'<i class="hl h1" style="{box((x0,y0,x1,y1))}"></i>{more}</div></div>')

def webp(n):
    return "data:image/webp;base64," + base64.b64encode(open(os.path.join(HERE, "img", n + ".webp"), "rb").read()).decode()
# 표지 — 오프닝 모델의 화면을 비워 렌더한 두 프레임과 기존 앱 캡처를 포갠다.
def cover_image(name):
    with open(os.path.join(HERE, "img", "cover_" + name + ".png"), "rb") as f:
        return "data:image/png;base64," + base64.b64encode(f.read()).decode()

pin("title", "표지", f"""
<div class="heroArt">
 <svg class="monogram" viewBox="0 0 1200 254" aria-hidden="true"><defs><linearGradient id="ink" x1="0" y1="0" x2="0.1" y2="1"><stop stop-color="#58fba4"/><stop offset="1" stop-color="#19ce77"/></linearGradient></defs><text x="65" y="224" textLength="1092" lengthAdjust="spacingAndGlyphs" transform="translate(-9) skewX(-13)" fill="url(#ink)">KREAM</text></svg>
 <div class="rise rear">
   <div class="coverPhone"><div class="glass"><img src="{cover_image('sise')}" alt="사이즈별 최근 거래 내역"></div></div>
   <img class="shell" src="{webp('opening_rear')}" alt="">
 </div>
 <div class="rise front">
   <div class="coverPhone"><div class="glass"><img src="{cover_image('detail')}" alt="온 러닝 상품 상세와 사이즈별 가격"></div></div>
   <img class="shell" src="{webp('opening_front')}" alt="">
 </div>
 <h1>KREAM<br>UX/UI 개선 보고서</h1>
 <div class="credits">
   <div><strong>매직미키마우스</strong><span>전영서, 이시헌, 이준석, 송예현</span></div>
   <div><span>Project Managing</span><span>이승아 교수님</span><span>2026. 12. 17</span></div>
 </div>
</div>""")

# ═════════ 1. 오프닝 — 창고 (구매자 P02)
iframe("cold", "coldF", "오프닝 창고보관", "intro_team.html", 5)

# ═════════ 2. 구매자 문제 4개 (Must 4)
stops = [("가격을 본다", "REQ-22 시세", "“지금 사도 되는<br>가격인가?”", "옵션을 고르기 전엔 체결 거래도, 거래 내역 더보기를 눌러 본 시세도 여러 사이즈가 섞여 있음", "a_sise_more",
          ["화면|최근 시세 <b>▲24,000원</b>은 EU 41 <b>219,000원</b>과 EU 44.5 <b>195,000원</b>의 차이", "리뷰|“최저가 하나만 앞에 달랑 … 결국 안 샀어용”"]),
         ("95점을 본다", "REQ-04 95점", "“95점이 뭔데?”", "구매하기에서 95점 <b>213,000원~</b>이 빠른배송 199,000원보다 비싼데, 이유는 적혀 있지 않음", "a_buy95",
          ["인터뷰|<b>4명 모두</b> 95점 가격에 의문", "설문|“95점이 더 비싸니까 검증됐고 더 좋은 건가?”"]),
         ("배송을 고른다", "REQ-08 배송비", "“그래서 결국<br>얼마지?”", "구매하기엔 ‘관부가세 별도’ 한 줄, 관부가세 <b>75,600원</b>은 결제 화면에서 처음 보임", "a_tax",
          ["설문|64명 중 <b>28명</b>이 결제 단계까지 가서 비교", "설문|64명 중 <b>23명</b>이 추가 비용을 결제 때 처음 앎"]),
         ("결제한다", "REQ-12 배송과 반품", "“어디로 오지?<br>취소는?”", "창고보관 옆엔 ‘배송 없이 빠른 판매’뿐, 집으로 오지 않는다는 말은 없음", "a_warehouse",
          ["인터뷰|<b>3/4명</b> 거래 조건 혼란, P02는 상품이 <b>창고로</b> 감", "리뷰|“창고보관을 고른 뒤 취소하면서 보관 비용이 든다는 걸 알았다”"])]
# STOP 안에 이어지는 화면이 있으면 같은 줄에 정지점을 하나 더 둔다
JAT = '<i class="jat" data-stop></i>'
rows = "".join(f'''<div class="jr rv" data-stop>
  <div class="jt"><p class="je"><b>STOP {i+1:02d}</b>{a}<span class="rq2">{rq}</span></p><p class="sq">{b}</p><p class="sd"><span>지금 화면에서는</span>{c}</p>
    <div class="jev"><span>근거</span>{"".join("<p><z-s>" + x.replace("|", "</z-s>", 1) + "</p>" for x in evs)}</div></div>
  <div class="jp">{jphone(d)}<span class="tg"><z-l>AS-IS</z-l>실제 KREAM 화면</span></div>{JAT if d in JSTEP else ""}</div>''' for i, (a, rq, b, c, d, evs) in enumerate(stops))
W.append(f'''<section class="sec free" id="journey" data-title="구매자 문제 4개">
<div class="jhead" data-stop><p class="kicker"><z-l>01 문제</z-l>구매자, Must 4개</p>
  <h2 class="h">거래가 낯선 구매자는<br>결제까지 <span class="r">네 번</span> 멈춥니다</h2>
  <p class="cue">실제 KREAM 화면을 따라 내려가 봅니다</p></div>
<div class="jrows">{rows}</div>
<div class="jend rv" data-stop><div><p class="je"><b>NEXT</b>판매자</p><p class="jg">같은 신발을<br><span class="r">파는 사람</span>도 멈췄습니다</p></div></div>
</section>''')

# ═════════ 3. 판매자 문제 — 판매자 시네마틱(문제 부분 t0~t9까지만)
iframe("seller", "sellerF", "판매자 문제 18만 원", "seller.html", 9)

# ═════════ 4. 핵심 문제 한 문장
_dots = "".join(f'<i class="{"x" if i < 23 else ""}" style="--d:{i}"></i>' for i in range(64))
_iv = [("P01", "위에는 한 80점짜리<br>상품인 거 같아요"), ("P02", "95점이 뭔데?"), ("P03", "위에 건 40점짜리라<br>싼 건가?"), ("P04", "뭐가 95점인지가<br>이해가 안 되지")]
_bub = "".join(f'<div class="zbb" style="--d:{i}"><span class="zav">{p}</span><p>“{t}”</p></div>' for i, (p, t) in enumerate(_iv))
_fn = [(522, "조사 기간 공개 리뷰"), (311, "1–3점 낮은 별점"), (98, "화면, 정보, 흐름 문제"), (25, "우리 범위에서 다룰 수 있는 리뷰")]
_fun = "".join(f'<div class="zfr{" z25" if n == 25 else ""}" style="--d:{i}"><i style="width:{max(n/522*100, 1.2):.1f}%"></i><b>{n}</b><span>{t}</span></div>' for i, (n, t) in enumerate(_fn))
pin("research", "핵심 문제 한 문장", f"""
<p class="kicker"><z-l>01 문제</z-l>핵심 문제 한 문장과 세 가지 조사</p>
<h2 class="h2 zrs-h">정보는 있습니다. <span class="r">고르는 순간</span>에 없을 뿐입니다.</h2>
<div class="zev">
  <div class="zev-c" data-s="1"><p class="zev-k">온라인 설문 <span>제출 75건, 배송 문항 응답 64명</span></p>
    <div class="zdots">{_dots}</div>
    <p class="zev-n"><b data-count="23">0</b><span>/ 64명</span></p>
    <p class="zev-t">추가 비용을 <span class="r">결제 단계에서 처음</span> 알았습니다</p>
    <p class="zev-s">64명 중 28명은 결제 단계까지 가서야 배송비를 비교</p></div>
  <div class="zev-c" data-s="2"><p class="zev-k">심층 인터뷰 <span>3명 + 서면 문답 1명</span></p>
    <div class="zbub">{_bub}</div>
    <p class="zev-t"><b>4명 모두</b> 95점 가격에 의문<br><b>3명</b>은 가격, 입고, 수령 조건에 혼란</p></div>
  <div class="zev-c" data-s="3"><p class="zev-k">App Store 리뷰 <span>2026.01–10, iPhone 앱</span></p>
    <div class="zfun">{_fun}</div>
    <div class="z178"><span><b>17</b>구매</span><span class="s"><b>8</b>판매</span></div>
    <p class="zev-t">비용과 조건을 <span class="r">결제나 판매를 확정한 뒤에야</span> 알았다는 리뷰가 13건으로 가장 많았습니다</p></div>
</div>
<div class="zcore" data-s="3"><span class="zck">다섯 번 멈춘 자리</span><span class="b">시세의 뜻</span><span class="b">95점의 뜻</span><span class="b">배송별 총액</span><span class="b">받는 곳과 취소</span><span class="s">판매로 받을 돈과 페널티</span></div>""")

# ═════════ 5. 목표 (+제약)
pin("goal", "목표 + 제약", """
<div class="gl2">
  <div><p class="kicker g"><z-l>02 목표</z-l>Objective</p>
    <h2 class="h2">거래 조건을 <span class="g">이해한 뒤</span><br>고르게 합니다</h2>
    <p class="gp">구매자와 판매자가 <b>확인된 정보</b>와 <b>아직 확정되지 않은 정보</b>를 구분하고, 거래 조건을 이해한 뒤 선택하도록 돕습니다.</p>
    <div class="zkpi" data-s="1">
      <div class="zk1"><em><z-l>완료 기준</z-l>핵심 과업 성공률</em>
        <div class="zk1r"><b>80%</b><div class="zppl">{PPL}</div></div>
        <span>과업마다 <b>5명 중 4명</b> 이상이 <b>도움 없이</b> 성공해야 통과</span></div>
      <div class="zk2"><em><z-l>보조 지표</z-l>비교 과업 시간</em><div class="zbar"><i></i><span>-20%</span></div><span>목표값은 1차 테스트 뒤 조정</span></div>
    </div>
    <p class="gp" data-s="1" style="font-size:20px"><z-l>방법</z-l>확정 전 핵심 화면을 클릭형 프로토타입으로 만들어 <b>기존 화면과 같은 과업</b>으로 비교</p>
  </div>
  <div class="zcons"><p class="ck">제약과 대응 <span>막힌 곳마다 우회로를 정했습니다</span></p>
    {CONS}
    <p class="cnote" data-s="2">그래서 <b>이탈률, 전환율 개선은 주장하지 않습니다.</b> 관찰한 이해와 선택만 결과로 셉니다.</p>
  </div>
</div>""".replace("{PPL}", "".join(f'<i class="{"on" if i < 4 else ""}" style="--d:{i}"><svg viewBox="0 0 24 32"><circle cx="12" cy="7" r="6"/><path d="M1 31c0-8 4.5-13 11-13s11 5 11 13z"/></svg></i>' for i in range(5)))
 .replace("{CONS}", "".join(f'<div class="zfl" style="--d:{i}"><div class="zfi"><div class="zfa"><b>{a}</b><p>{b}</p><em>제약</em></div><div class="zfb"><b>{a}</b><p>{c}</p><em>대응</em></div></div></div>' for i, (a, b, c) in enumerate([
   ("기간과 인력", "한 학기, 팀원 4명", "영향이 큰 판단 순간과 핵심 화면에 집중"),
   ("내부 데이터", "매물, 검수, 정산, 이탈 데이터 접근 불가", "공개 정책과 FAQ로 가설, 인터뷰와 과업 관찰로 검증"),
   ("상품 정보", "관부가세와 배송비가 거래마다 다름", "공식 기준으로 계산하고 확정과 예상을 구분"),
   ("구현 범위", "결제, 통관, 검수 시스템 연동 불가", "프로토타입으로 표시, 비교, 선택 흐름만 검증")]))))

# ═════════ 6. 스코프 + 결과 한 줄
pin("scope", "스코프 + 결과 한 줄", """
<div class="hdr"><p class="kicker"><z-l>02 범위</z-l>Scope IN / OUT</p>
<h2 class="h2">정책은 그대로, <span class="g">거래 전 판단 화면</span>만 바꿉니다</h2></div>
<div class="zly">
  <div class="zl zl1"><div class="zlh"><b>SCOPE IN</b><span>고르는 순간의 화면</span><em>바꿉니다</em></div>
    <div class="zlc">
      <span><i>REQ-22</i>세 가격의 차이와 기준</span><span><i>REQ-04</i>95점 상태와 가격의 뜻</span>
      <span><i>REQ-08, 12</i>배송별 총액, 받는 곳, 취소</span><span><i>REQ-16</i>받을 금액과 이 거래 페널티</span>
      <span><i>REQ-19</i>옵션 자리의 사이즈 근거</span><span class="zcm"><i>REQ-01, 03</i>구성품 포함 여부<em>MUST</em></span></div></div>
  <div class="zl zl2"><div class="zlh"><b>SCOPE OUT</b><span>정책과 기준</span><em>그대로</em></div>
    <div class="zlc"><span>95점 분류와 검수 기준</span><span>시세 산정 방식</span><span>가격과 수수료 정책</span><span>관세율과 부가세율</span><span>배송, 취소, 페널티 정책</span></div></div>
  <div class="zl zl3"><div class="zlh"><b>SCOPE OUT</b><span>시스템과 운영</span><em>그대로</em></div>
    <div class="zlc"><span>결제, 입찰, 정산, 물류 시스템</span><span>거래 후 CS, 반송, 분쟁</span><span>홈과 검색 전면 개편</span><span class="zcw"><i>REQ-01, 03</i>구성품 매칭과 검수<em>WON’T</em></span></div></div>
  <div class="zdl" data-s="1"><span>DECISION LOG</span>
    <p class="zdl0">처음엔 <b>구성품 포함 여부</b>를 Must로 두었습니다. 세 조사에 다시 대 보니</p>
    <div class="zmeter"><p><b>설문</b><i class="ok">34.8%<small>구매 경험자 46명 중 16명</small></i></p><p><b>인터뷰</b><i>0명</i></p><p><b>리뷰</b><i>0건</i></p></div>
    <p data-s="2">근거가 <b class="r">한 곳뿐</b>이라 구성품은 Won’t로 내리고, <b>가격의 뜻</b>으로 돌아왔습니다</p></div>
</div>
""")

# ═════════ 7. 요구사항정의서
R = [("m","REQ-22","시세","구매자가 즉시 구매가, 즉시 판매가, 최근 거래가의 차이를 알고 지금 가격이 적당한지 판단할 수 있어야 한다","화면|판매가 130,000원이 구매가 102,000원보다 높음","가격 판단 5명 중 4명 이상"),
     ("m","REQ-04","95점 상품","구매자가 95점의 의미를 알고 가격과 상태를 구분할 수 있어야 한다","인터뷰|4/4명이 95점 가격에 의문","‘비싸다’와 ‘좋다’ 구분 5명 중 4명 이상"),
     ("m","REQ-08","배송비 비교","구매자가 일반배송과 해외배송의 최종 부담액을 한 기준으로 비교할 수 있어야 한다","설문|43.8%가 결제 단계까지 가서 비교","접근 경로 25% 단축"),
     ("m","REQ-12","배송 방법과 반품","구매자가 확정 전에 배송 방법별 수령, 비용, 반품 조건을 확인할 수 있어야 한다","인터뷰|3/4명 조건 혼란, 1명은 창고로","수령, 비용, 반품 조건 인지 5명 중 4명 이상"),
     ("s","REQ-16","판매 가격과 페널티","판매자가 확정 전에 판매 가격과 페널티 조건을 이해할 수 있어야 한다","리뷰|판매 전 이해 8건 (페널티 6건)","정산액과 페널티 발생 조건 인지 5명 중 4명 이상"),
     ("c","REQ-19","옵션 정보","구매자가 옵션 선택 단계에서 기존 옵션 정보로 판단할 수 있어야 한다","리뷰|옵션 선택 어려움 5건","근거 정보 언급 5명 중 4명 이상"),
     ("w","REQ-01, 03","구성품","구매자와 판매자가 구성품 포함 여부를 거래 전에 주고받을 수 있어야 한다","설문 34.8%|인터뷰 0명, 리뷰 0건","후속 범위에서 검증")]
PL = {"m":"MUST","s":"SHOULD","c":"COULD","w":"WON’T"}
def _ppl(o):
    if "5명 중 4명" in o:
        return '<span class="z5">' + "".join(f'<i class="{"on" if j < 4 else ""}"></i>' for j in range(5)) + '</span>'
    return ''
def _evs(e):
    src, _, body = e.partition("|")
    return f'<em>{src}</em>{body}'
trs = "".join(f'''<div class="zrr zpr-{p}" style="--d:{k}">
  <div class="zre">{_evs(e)}</div><i class="zra a1"></i>
  <div class="zrq"><p class="zrid"><b>{i}</b><span>{n}</span><span class="pri {p}">{PL[p]}</span></p><p class="zrs">{t}</p></div><i class="zra a2"></i>
  <div class="zro">{_ppl(o)}<p>{o}</p></div></div>''' for k, (p,i,n,t,e,o) in enumerate(R))
pin("req", "요구사항정의서", f"""
<div class="hdr"><p class="kicker g"><z-l>03 설계</z-l>요구사항 정의서 v4</p>
<h2 class="h2">요구사항 8개 중 <span class="g">6개</span>를 프로토타입으로 검증합니다</h2></div>
<div class="zrh"><span><z-l>근거</z-l>어디서 봤나</span><span></span><span><z-l>요구사항</z-l>무엇을 할 수 있어야 하나</span><span></span><span><z-l>통과 기준</z-l>무엇으로 확인하나</span></div>
<div class="zrt">{trs}</div>""", steps=2)

# ═════════ 8. IA + 기능정의서
F = [("REQ-22 시세", [("F-01","옵션 기준 시세","Enabling","다른 옵션 가격을 같은 기준으로 오해하지 않음"),("F-02","세 가격 관계 표시","Core","세 가격이 왜 다른지 설명함"),("F-03","최근 거래 기준과 위치","Core","같은 옵션 최근 평균과 비교해 지금 가격을 판단")]),
     ("REQ-04 95점", [("F-04","95점 의미 안내","Core","95점이 무엇인지 설명함"),("F-05","상태와 가격 분리 비교","Core","비싼 상품을 더 좋은 상태로 추정하지 않음")]),
     ("REQ-08 배송비", [("F-06","예상 총부담액 비교","Core","결제 화면을 오가지 않고 비교함"),("F-07","관부가세 납부 안내","Enabling, Mandated","옵션을 고를 때 추가 금액을 미리 확인함")]),
     ("REQ-12 배송과 반품", [("F-08","배송 결과 비교","Core","집 배송과 창고 입고를 구분함"),("F-09","취소와 반품 조건 확인","Enabling, Mandated","언제까지 취소되는지 설명함")]),
     ("REQ-16 판매", [("F-10","판매 방식과 받을 금액","Core","받을 금액으로 판매 방식을 고름"),("F-11","페널티 사유와 부담액","Enabling, Mandated","상황별 부담을 알고 판매를 정함")]),
     ("REQ-19 옵션", [("F-12","환산과 실측 연결","Supporting","다른 사이트 없이 옵션 근거를 말함"),("F-13","리뷰 핏 통계 연결","Supporting","리뷰와 실측을 함께 보고 고름")])]
# 정보구조도: 첫 쪽은 KREAM 전체 메뉴, 다음 쪽부터 바꾸는 세 갈래만 크게. 그림이 아니라 글자라서 크기와 색을 바꿀 수 있다
IA_KEEP = [("HOME", ["기획 탭", "추천", "랭킹", "신상", "럭셔리", "중고", "이벤트"]), ("STYLE", ["KICKS", "팔로잉", "발견", "랭킹", "트렌드", "카테고리 피드", "태그, 챌린지"]),
           ("SHOP", ["카테고리 탭", "바로가기", "배송 필터", "상품 필터", "정렬", "카테고리 전체", "브랜드 전체", "상품 목록"]), ("SAVED", ["상품", "스타일", "브랜드", "최근 본 상품"]),
           ("MY", ["MY 홈", "구매 내역", "판매 내역", "보관 판매", "리뷰 쓰기", "포인트", "쿠폰", "내 정보", "나의 맞춤 정보", "고객센터"])]
# 줄 하나 = 글자만 있으면 그대로인 곳, "#"으로 시작하면 단계 이름, (키, 이름, 요구사항 번호[, "추가"])면 바꾸는 곳. 모든 줄은 높이가 같아서 세 갈래가 나란히 맞는다
IA_NEW = [("상품 상세", ["상품 정보", ("opt", "옵션 선택", "19"), ("ship", "배송 방법", "08, 12"), "혜택",
                      ("mkt", "시세", "22"), "구매와 판매 버튼", ("s95", "95점 동일 상품", "04"),
                      ("oinf", "옵션 정보", "19"), "상세와 추가 정보", "취소 및 반품 안내", "리뷰", "유사 상품, 함께 본 상품"]),
          ("구매", ["#1단계 구매 옵션과 상품 확인", ("bopt", "구매 옵션", "04, 08, 12, 19"), ("b95", "95점 목록과 상세", "04"), "구매 입찰, 즉시 구매",
                  "#2단계 배송과 결제", "배송 주소", ("bship", "배송 방법", "12"), ("bcan", "취소와 반품 조건", "12", "추가"), "할인쿠폰, 포인트", "결제 방법",
                  ("bord", "최종 주문정보", "08")]),
          ("판매", ["#1단계 판매 방식", ("sbid", "판매 입찰", "16"), ("snow", "즉시 판매", "16"),
                  "#2단계 주문과 정산", "발송 방법", "판매 정산 계좌", "반송 주소", "창고보관 전환 신청", "결제 방법", ("spen", "페널티 정책", "16"),
                  ("sord", "최종 주문정보", "16"), "현금 영수증"])]
IAQ = [("REQ-22", "시세", "상품 상세의 시세", ["mkt"]), ("REQ-04", "95점", "상품 상세와 구매 옵션의 95점", ["s95","bopt","b95"]),
       ("REQ-08", "배송비", "상품 상세, 구매 옵션, 최종 주문정보", ["ship","bopt","bord"]), ("REQ-12", "배송과 반품", "배송 방법, 취소와 반품 조건", ["ship","bopt","bship","bcan"]),
       ("REQ-16", "판매", "판매 입찰, 즉시 판매, 페널티", ["sbid","snow","spen","sord"]), ("REQ-19", "옵션", "옵션 선택과 옵션 정보", ["opt","oinf","bopt"])]
def _iarow(r):
    if isinstance(r, str): return f'<p class="zis">{r[1:]}</p>' if r[0] == "#" else f'<p class="zio">{r}</p>'
    qs = " ".join(f"q{i+1}" for i, x in enumerate(IAQ) if r[0] in x[3])
    return f'<div class="zin {qs}"><p>{r[1]}{"<u>추가</u>" if len(r) > 3 else ""}<em>{r[2]}</em></p></div>'
assert {k for x in IAQ for k in x[3]} == {r[0] for _, rows in IA_NEW for r in rows if not isinstance(r, str)}
def _iacols(cols): return "".join(f'<div class="zic"><h3>{n}</h3>{"".join(map(_iarow, rows))}</div>' for n, rows in cols)
fpan = ""
for q, ((rq, fs), (rid, rn, where, _)) in enumerate(zip(F, IAQ)):
    cards = "".join(f'<div class="zfc"><p><b>{fid}</b>{fn}<em>{ty}</em></p><span>{out}</span></div>' for fid, fn, ty, out in fs)
    fpan += f'<div class="zfp q{q+1}"><p class="zfk"><z-l>{rid}</z-l>{rn}</p><p class="zfw">{where}</p>{cards}</div>'
qtabs = "".join(f'<span class="q{q+1}">{rid[4:]} {rn}</span>' for q, (rid, rn, _, _) in enumerate(IAQ))
pin("iafn", "IA + 기능정의서", f"""
<div class="hdr"><p class="kicker g"><z-l>03 설계</z-l>정보구조도(IA)와 기능 정의서 13개</p>
<h2 class="h2">바꾸는 곳은 <span class="g">상품 상세, 구매, 판매</span> 안에 모였습니다</h2></div>
<div class="ziv">
  <div class="zil"><p class="ziroot">KREAM</p><div class="zig">{_iacols(IA_KEEP)}</div></div>
  <p class="zit">상품 카드를 누르면</p>
  <div class="zir"><p class="ziroot">상품 상세와 거래 흐름</p><div class="zig">{_iacols(IA_NEW)}</div></div>
  <p class="zcap0"><b>초록은 이번에 바뀌는 곳</b>KREAM 전체 메뉴 중 상품 상세, 구매, 판매 세 갈래에만 있습니다. 숫자는 요구사항 번호입니다</p>
  <div class="zfps">{fpan}</div>
  <div class="zqt">{qtabs}</div>
</div>
{"".join(f'<i data-s="{q}"></i>' for q in range(1,7))}""")

# ═════════ 9. User Flow
FL = [("x_flow1","① 상품 상세","상품 상세 한 화면에서 지금 가격과 95점을 판단합니다."),
      ("x_flow2","② 구매하기 시트와 배송/결제","시트에서 옵션과 총액을, 배송/결제에서 받는 곳과 취소 조건을 확인하고 결제합니다."),
      ("x_flow3","③ 판매","두 판매 방식의 받을 금액과 이 거래의 페널티를 보고 판매를 정합니다.")]
QA = [[("“지금 사도 되는 가격인가?”", "두 가격 칸과 같은 사이즈 최근 30건 평균", "22"), ("“95점이 뭔데?”", "95점의 뜻, 새 상품과의 가격 차이", "04")],
      [("“270이 정확히 EU 몇인지 모르겠어”", "내 사이즈의 KR, EU 환산과 리뷰 핏", "19"), ("“그래서 결국 얼마지?”", "배송 방법별 총액", "08"), ("“어디로 오지? 취소는?”", "받는 곳과 이 거래 취소 조건", "12")],
      [("“18만 원은 어디 간 거예요?”", "판매 방식별 정산 예정액", "16"), ("페널티 ‘최대 15%’, 이 거래에선?", "이 거래 금액 기준 페널티", "16")]]
def _qa(lst):
    return '<div class="zqa">' + "".join(f'<div style="--d:{j}"><p class="zq">{q}</p><p class="za">{a}<em>REQ-{r}</em></p></div>' for j, (q, a, r) in enumerate(lst)) + '</div>'
figs = "".join(f'<div class="f f{i}"><div class="zfimg"><img class="dia" src="{img(a)}" alt="{b}"></div><p class="cap"><b>{b}</b>{c}</p>{_qa(QA[i])}</div>' for i,(a,b,c) in enumerate(FL))
tabs = "".join(f'<span class="t{i}">{b}</span>' for i,(a,b,c) in enumerate(FL))
pin("flow", "User Flow", f"""
<div class="hdr"><p class="kicker g"><z-l>03 설계</z-l>TO-BE User Flow</p>
<h2 class="h2">멈추던 자리마다, 고르는 화면 안에 <span class="g">판단 근거</span>를 둡니다</h2>
<div class="xtabs">{tabs}</div></div>
<div class="xf">{figs}</div><i data-s="1"></i><i data-s="2"></i>""")

# ═════════ 화면설계서 — 11주차 v0.7, PDF 쪽 번호
spec_pages = [31, 34, 44, 45, 47, 56, 59, 68, 71, 80, 83, 91]
spec_images = "".join(f'<img src="{webp(f"spec_{n}")}" alt="">' for n in spec_pages)
pin("spec", "화면설계서", f"""
<div class="spec-wall" aria-hidden="true">{spec_images}</div>
<div class="spec-copy">
  <p class="kicker"><z-l>03 설계</z-l></p>
  <h2 class="h2">화면설계서</h2>
  <p>구매와 판매에 필요한 <span class="g">화면 16개</span>에 ID를 붙이고,<br>화면별 진입 경로와 상태에 따른 동작을 정리했습니다.</p>
</div>""")

# ═════════ 10. 문제별 개선 화면 — 화면설계서 + 프로토타입
def aha(t): return f'<p class="aha"><b>아, 이래서였습니다.</b> {t}</p>'
def so(t): return f'<p class="so"><b>그래서 저희 팀은</b> {t}</p>'
def q(t, who, k): return f'<div class="q {k}"><p>{t}</p><span>{who}</span></div>'
def fo(fid, a, b, c, tc):
    return (f'<div class="fo"><p class="fok"><z-l>화면설계서</z-l>{fid}</p><dl><dt>동작</dt><dd>{a}</dd><dt>예외, 실패</dt><dd>{b}</dd><dt>운영</dt><dd>{c}</dd></dl>'
            f'<p class="tcl"><z-l>검증</z-l><b>{tc}</b></p></div>')
items = [
 dict(tab="가격·시세", k="REQ-22 가격의 뜻", a="sa_detail", b="t_detail_two", b2="t_prices", ah=(1.5,66.7,71.1,10.6),
      h='P01은 큰 숫자를<br><span class="r">“받을 돈”</span>으로<br>읽었습니다',
      ev=[("인터뷰", "58만 원에 팔 줄 알았다가 판매 포기"), ("화면", "상세 맨 위엔 이름표 없는 188,000원 하나뿐, 판매가는 보이지 않음")],
      aha="맨 위 숫자는 <u>사는 사람이 내는 가격</u>인데, 화면은 그걸 말해 주지 않았습니다.",
      qa=("“상태가 안 좋아서?”", "AS-IS에서 판매가가 구매가보다 높은 이유를 묻자"),
      so="두 가격에 <b>즉시 구매가, 즉시 판매가</b> 이름을 붙여 나란히 두고, <b>가격 설명</b>에서 누가 올린 가격인지 보여 줬습니다.",
      fo=fo("가격의 뜻 FO", "고른 사이즈의 <b>즉시 구매가와 즉시 판매가</b>를 이름과 함께 나란히 두고, 가격 설명에서 <b>판매 희망가 중 최저가, 구매 희망가 중 최고가</b>와 차이를 안내",
            "불러오기에 실패하면 이전 값을 새 값처럼 두지 않고 <b>‘확인 불가’와 ‘다시 시도’</b> 안내", "Product/UX가 가격 이름과 가격 설명 문구 관리", "TC-01, 18 통과")),
 # 같은 '시세' 탭의 두 번째 화면: 사이즈를 고르기 전 섞인 시세 ↔ 고른 사이즈 평균 (설계와 검증 단계에서는 거래 내역 화면으로 바뀜)
 dict(tab="가격·시세", k="REQ-22 시세", a="sa_sise", b="t_market_same", b2="t_market_sheet", ah=(1.5,53.1,97,25.2),
      h='사이즈를 고르기 전엔<br><span class="r">여러 사이즈</span>가<br>섞인 시세였습니다',
      ev=[("화면", "옵션 선택 전 체결 거래에 EU 44.5, 42.5, 43이 섞이고, ▼24,000원은 EU 44.5와 EU 42.5 거래의 차이"), ("테스트", "최근 거래로 시세를 판단한 사람 5명 중 1명")],
      aha="사이즈마다 가격이 다른데, 화면은 <u>다른 사이즈 거래끼리</u> 비교한 오르내림을 보여 줬습니다.",
      qa=("“전 사이즈를 아직도 모르겠는데?”", "AS-IS에서 P01"),
      so="고른 사이즈 거래만 모아 <b>같은 사이즈 최근 30건 평균</b>을 두고, <b>95점 제외</b>와 건수, 기간 기준을 함께 보여 줬습니다.",
      fo=fo("시세, 사이즈 FO", "고른 사이즈 기준으로 <b>최근 30건 평균과 거래 내역</b>을 함께 갱신하고 건수, 기간, 95점 제외를 표시",
            "불러오기에 실패하면 이전 값을 새 값처럼 두지 않고 <b>‘확인 불가’와 ‘다시 시도’</b> 안내", "Product/UX가 평균 제외 기준과 사이즈표 관리", "TC-03, 05 통과")),
 # 95점 화면에 들어가기 직전: 구매하기를 눌러 나오는 배송 옵션 바텀시트. 아래 95점과 같은 탭(tab 이름이 같으면 한 탭으로 묶임)
 dict(tab="95점", k="REQ-04 95점, 구매하기의 배송 옵션", a="sa_buy", b="t_buy95", ah=(11.8,72.6,86.1,7.1),
      h='배송 옵션 속 <span class="r">95점</span>을<br>“다른 상품인 건가?”<br>하고 헷갈렸습니다',
      ev=[("테스트", "P02가 95점과 일반 상품을 번갈아 누름"), ("설문", "“일반 상품은 몇 점인가”")],
      aha="배송 옵션에는 <u>95점 표시와 가격만</u> 있고, 95점의 뜻과 가격이 다른 이유는 적혀 있지 않았습니다.",
      qa=("“뭐가 다르죠?”", "AS-IS에서 P01"),
      so="95점을 고르면 <b>새 상품과의 가격 차이</b>와 <b>하자가 확인된 미착용 상품</b>이라는 뜻을 그 자리에서 보여 줬습니다.",
      fo=fo("95점 FO, 배송 옵션", "같은 빠른배송의 100점과 95점을 나란히 두고, 95점을 고르면 <b>가격 차이와 95점의 뜻</b>을 표시. 버튼은 ‘구매 가능 상품 보기’로 바뀜",
            "95점 매물이 없는 사이즈에서는 <b>95점 선택 칸을 표시하지 않음</b>", "검수센터가 95점 판정, 하자 유형, 위치, 크기 입력", "TC-07, 20 통과")),
 dict(tab="95점", k="REQ-04 95점", a="sa_95list", b="t_95sheet", ah=(51.4,24.3,47,27.1),
      h='더 비싼 <span class="r">95점</span>을<br>“더 좋은 상품”으로<br>봤습니다',
      ev=[("인터뷰", "4명 모두 “95점이 뭔데?”"), ("설문", "“95점이 더 비싸니까 검증됐고 더 좋은 건가?”")],
      aha="95점은 <u>하자가 확인된</u> 상품인데, 가격은 판매자가 정하니 오히려 더 비쌀 수 있었습니다.",
      qa=("“95점 상품이 더 상태가 좋은 거 아닌가요?”", "AS-IS에서 P05"),
      so="95점의 뜻과 하자 사진을 가격 바로 옆에 적고, <b>같은 배송 기준 가격 차이</b>를 함께 보여 줬습니다.",
      fo=fo("95점 FO", "고른 사이즈 매물만, <b>새 상품과의 가격 차이</b>와 ‘하자가 확인된 미착용 상품’ 안내",
            "매물이 없으면 없다고 표시하고, 사진이 빠져도 <b>‘하자 없음’으로 표시하지 않음</b>", "검수센터가 흠집 종류, 위치, 크기, 사진 등록", "TC-06, 07, 20 통과")),
 dict(tab="배송 총액", k="REQ-08 배송별 최종 부담액", a="sa_buy", b="t_buy", ah=(1.5,84.2,97,4.1),
      h='<span class="r">상품 가격</span>만 보고<br>배송을 골랐고, 관부가세는<br>결제에서 알았습니다',
      ev=[("설문", "64명 중 23명이 추가 비용을 결제 때 처음 앎"), ("리뷰", "“표시 가격보다 결제 금액이 크게 올라 당황했다” 4건")],
      aha="보이는 건 상품 가격뿐, 수수료, 배송비, 관부가세를 더한 <u>총액은 결제 화면에서야</u> 나왔습니다.",
      qa=("“빠른 배송이요. 빠른데 더 싸네요”", "AS-IS에서 P05, 총액을 비교하지 않음"),
      so="배송을 고르는 그 시트에서 <b>수수료, 배송비, 관부가세까지 더한 총액</b>을 바로 보여 줬습니다.",
      fo=fo("FO10-02 배송비 비교", "배송 방법을 바꾸면 <b>구매가, 수수료, 배송비, 관부가세, 합계</b>가 함께 바뀌고, 결제예정금액과 같음",
            "해외배송은 평균가 비교를 숨기고, 세금 조회에 실패해도 <b>0원으로 더하지 않음</b>", "정책 담당이 수수료, 배송비, 세율 기준 전달", "TC-09, PF-01 통과")),
 dict(tab="받는 곳과 취소", k="REQ-12 받는 곳과 취소 조건", a="sa_warehouse", b="t_checkout_storage", ah=(2.3,32.2,95.8,10.9),
      h='싸서 창고보관을<br>골랐고, <span class="r">집에<br>안 왔습니다</span>',
      ev=[("인터뷰", "3/4명 거래 조건 혼란, P02는 상품이 창고로 감"), ("리뷰", "“창고보관을 고른 뒤 취소하면서 보관 비용이 든다는 걸 알았다”")],
      aha="고르는 칸엔 ‘배송 없이 빠른 판매’만 있고, <u>어디로 가는지, 언제까지 취소되는지</u>는 접힌 안내 속에 있었습니다.",
      qa=("“취소 조건을 못 찾겠어요. 창고 보관이 더 저렴해서 이거 할게요”", "AS-IS에서 P02"),
      so="배송 방법마다 <b>받는 곳</b>을 적고, <b>이 거래 기준 취소 조건</b>만 따로 열리게 했습니다.",
      fo=fo("FO10-03 취소 조건", "창고보관은 첫 줄에 <b>“집으로 배송되지 않아요”</b>, 고른 배송의 무료 취소 마감 시각은 시트로",
            "빠른배송은 30분 뒤 취소 불가, 조건을 못 불러오면 <b>이전 배송 규칙을 그대로 띄우지 않음</b>", "정책 담당과 CS가 취소 규정과 보관 요금을 관리하고 화면 문구 기준으로 응대", "TC-11, 12, PF-01 통과")),
 dict(tab="정산·페널티", k="REQ-16 판매 방식별 받을 금액", a="sa_sellsheet", b="t_sell", ah=[(34.6,32.3,30.8,5.9), (50.8,89.9,47.7,6.3)],
      h='판매하기 버튼엔<br><span class="r">수수료를 빼기 전</span><br>금액만 있었습니다',
      ev=[("화면", "EU 42.5를 고르면 버튼엔 <b>188,000원</b>, 수수료와 정산금액은 다음 화면에서야 보임"), ("테스트", "AS-IS에서 판매 방식별 받을 금액을 맞힌 사람 5명 중 3명")],
      aha="판매하기에서 사이즈를 고르는 순간엔 <u>받을 돈</u>을 볼 수 없었습니다.",
      qa=("“18만 원은 어디 간 거예요?”", "인터뷰에서 P01, 판매 포기"),
      so="판매하기 시트에 <b>즉시 판매가 − 수수료 = 정산예정금액</b>을 두고, 버튼에도 <b>받을 금액</b>을 적었습니다.",
      fo=fo("받을 금액 FO", "고른 사이즈의 <b>즉시 판매가, 수수료, 정산예정금액</b> 세 줄을 두고, ‘선불 발송’ 버튼에도 <b>정산예정금액</b>(지금 앱은 즉시 판매가)",
            "사이즈를 고르기 전엔 금액 대신 <b>사이즈 격자</b>로 열고, 구매 입찰이 없는 사이즈는 ‘판매입찰’로 표시", "정책 담당이 수수료 기준(기본 2,500원 + 판매가의 6.0%, VAT 별도) 관리", "TC-13~16, 21 통과")),
 dict(tab="정산·페널티", k="REQ-16 판매 정산과 페널티", a="sa_settle", b="t_sell_settle", ah=[(1.5,39.6,96.6,9), (1.5,58.8,96.6,23.7)],
      h='즉시 판매가 182,000원,<br><span class="r">정산은<br>167,240원</span>이었습니다',
      ev=[("인터뷰", "“18만 원은 어디 간 거예요?” 뒤 판매 포기"), ("리뷰", "페널티 조건을 판매 진행 뒤에야 앎 6건")],
      aha="즉시 판매가는 <u>수수료를 빼기 전</u> 금액이고, 페널티는 ‘페널티 정책’ 링크뿐이었습니다.",
      qa=("수수료를 페널티로 착각", "AS-IS에서 P04"),
      so="판매 방식마다 <b>실제 정산 예정액</b>과 <b>이 거래 금액 기준 페널티</b>를 원 단위로 보여 줬습니다.",
      fo=fo("FO10-04 판매 페널티", "즉시 판매와 판매 입찰의 <b>정산 예정액</b>을 나눠 표시하고, 방식을 바꿔도 희망가 유지. 페널티는 5, 10, 15% 금액",
            "구매 입찰이 없으면 즉시 판매 비활성, 계산에 실패하면 <b>입력은 지키고 다시 계산</b>", "정책 담당이 등급별 수수료, 페널티율, 발송 기한 관리", "TC-13~17, 21 통과")),
]
GAP = 560
TABS = list(dict.fromkeys(it["tab"] for it in items))
cards = [f'''<div class="card L" data-stop data-c="540" data-item="0" data-tab="0" data-stage="0" style="top:540px">
  <p class="kicker"><z-l>04 문제별 개선 화면</z-l>프로토타입</p><h2 class="h2">같은 화면,<br>두 버전</h2>
  <p class="isub">왼쪽은 지금의 <b class="r">KREAM</b>,<br>오른쪽은 저희 <b class="g">프로토타입</b>입니다.<br>화면마다 <b>화면설계서</b>의 동작과 예외 기준을<br>함께 봅니다.</p></div>''']
n = 0
for i, it in enumerate(items):
    def c(stage, side, body):
        global n
        n += 1
        y = 540 + n * GAP
        cards.append(f'<div class="card {side}" data-stop data-c="{y}" data-item="{i}" data-tab="{TABS.index(it["tab"])}" data-stage="{stage}" style="top:{y}px">{body}</div>')
    c(1, "L", f'<p class="kicker">{it["k"]}</p><h3>{it["h"]}</h3>{ev(*it["ev"])}')
    c(2, "L", aha(it["aha"]) + q(*it["qa"], "qa"))
    c(3, "R", so(it["so"]))
    c(4, "R", it["fo"])
total_h = 540 + n * GAP + 540
def _box(x, y, w, h): return f'<i class="zhot" style="left:{x}%;top:{y}%;width:{w}%;height:{h}%"></i>'
def aslide(it):
    if it["a"]:
        ah = it.get("ah", [])
        ah = [ah] if ah and not isinstance(ah, list) else ah
        return f'<div class="sl"><img src="{webp(it["a"])}" alt="">{"".join(_box(*b) for b in ah)}</div>'
    return '''<div class="sl"><div class="note"><p class="nk">AS-IS 판매 화면은 캡처 없음<br>리뷰와 인터뷰에 기록된 안내</p>
      <p class="nl">페널티 안내</p><p class="nb">최대 15.0%</p>
      <p class="nt">이 거래에서 얼마인지,<br>판매 방식별로 얼마가 남는지는<br>나란히 볼 수 없었습니다</p></div></div>'''
asl = "".join(aslide(it) for it in items)
HOT = {"p02_prices":[(9.4,66.1,81.2,16.7,"두 가격과 52,000원 차이")], "p05_95sheet":[(6.3,40.2,87.2,24.6,"95점 뜻, 하자 사진, 같은 사이즈 가격")],
       "p07b_buy95":[(5.2,44.2,89.6,24.8,"")], "p06_buy":[(3.3,58.6,93.4,26.2,"배송비까지 더한 배송별 총액")], "p10_cancel":[(7.6,53.3,84.8,22.2,"이 거래 기준 취소 조건")],
       "p14_sell_now":[(3.4,51.8,93.2,17.4,"수수료와 이 거래 페널티 금액"),(3.4,87.1,34.6,6.5,"")],
       "p17_detail_two":[(3.4,40.5,93.4,8.0,"두 가격 이름과 가격 설명")], "p18_market_same":[(3.4,39.9,93.4,19.2,"같은 사이즈, 95점 제외 평균")],
       "p19_market_sheet":[(3.4,33.3,93.4,34.5,"건수, 기간, 95점 제외와 평균선")], "p15_sell_settle":[(6.4,38.3,87.3,26.1,"이 거래 기준 페널티 금액")],
       "p13_sell":[(6.0,69.3,88.0,15.2,"즉시 판매가 − 수수료 = 정산예정금액"),(50.4,87.3,45.4,6.6,"")], "p16_checkout_storage":[(7.1,34.0,86.1,19.6,"받는 곳: 집으로 배송되지 않아요")]}
# 56차 프로토타입 캡처(t_*)의 강조 상자: 402 × 874 화면에서 글자 위치를 잰 값
HOT.update({"t_detail_two":[(3.0,40.0,94.0,9.3,"두 가격 이름과 가격 설명")], "t_prices":[(7.0,67.6,86.0,14.8,"두 가격과 52,000원 차이")],
    "t_market_same":[(3.0,19.8,94.0,19.1,"같은 사이즈, 95점 제외 평균")], "t_market_sheet":[(3.0,33.0,94.0,35.0,"건수, 기간, 95점 제외와 평균선")],
    "t_buy95":[(3.0,48.3,94.0,21.3,"")], "t_95sheet":[(3.0,22.2,94.0,43.6,"95점 뜻, 하자 사진, 같은 사이즈 가격")],
    "t_buy":[(3.0,59.0,94.0,26.2,"배송비까지 더한 배송별 총액")], "t_checkout_storage":[(5.0,33.4,90.0,21.1,"받는 곳: 집으로 배송되지 않아요")],
    "t_sell":[(3.0,69.2,94.0,15.8,"즉시 판매가 − 수수료 = 정산예정금액"),(50.2,88.3,48.3,6.6,"")], "t_sell_settle":[(3.0,42.1,94.0,27.0,"이 거래 기준 페널티 금액")]})
def _hot(name):
    return "".join(f'<i class="zhot" style="left:{x}%;top:{y}%;width:{w}%;height:{h}%">{f"<b>{t}</b>" if t else ""}</i>' for x, y, w, h, t in HOT.get(name, []))
def tslide(it):
    if "b2" not in it:
        return f'<div class="sl"><img src="{webp(it["b"])}" alt="">{_hot(it["b"])}</div>'
    # 설계와 검증 단계(4)에서는 같은 기능의 다음 화면(b2)으로 바뀐다
    return (f'<div class="sl"><div class="v1"><img src="{webp(it["b"])}" alt="">{_hot(it["b"])}</div>'
            f'<div class="v2"><img src="{webp(it["b2"])}" alt="">{_hot(it["b2"])}</div></div>')
tsl = "".join(tslide(it) for it in items)
itabs = "".join(f'<span data-i="{i}">{t}</span>' for i, t in enumerate(TABS))
W.append(f'''<section class="sec pin split" id="split" data-title="문제별 개선 화면" data-item="0" data-stage="0" style="height:{total_h}px">
<div class="pin-in scene dark">
  <div class="phones">
    <div class="pcol as"><span class="plab"><z-l>AS-IS</z-l>지금의 KREAM</span><div class="phw"><div class="ph"><div class="scw"><div class="scr">{asl}</div></div></div></div></div>
    <div class="vsx zst"><p class="zs1"><i></i>근거</p><p class="zs2"><i></i>원인</p><p class="zs3"><i></i>변경</p><p class="zs4"><i></i>설계와 검증</p></div>
    <div class="pcol tb"><span class="plab"><z-l>TO-BE</z-l>저희 프로토타입</span><div class="phw"><div class="ph"><div class="scw"><div class="scr">{tsl}</div></div></div><div class="qm">?</div></div></div>
  </div>
  <div class="itabs">{itabs}</div>
</div>
<div class="cards">{''.join(cards)}</div>
</section>''')

# ═════════ 사용성 테스트
tasks = [
    "내 사이즈에 맞는 가격 찾기", "최근 거래를 보고 시세 판단하기",
    "구매가가 판매가보다 낮은 이유 설명하기", "95점의 뜻을 설명하고 상품 상태 비교하기",
    "배송 방식별 최종 부담액 비교하기", "받는 곳과 취소 조건 확인하기",
    "판매 방식별로 받을 금액 확인하기", "가품 판매 시 페널티 금액 찾기",
]
task_rows = "".join(f'<p style="--d:{i-1}"><z-n>{i:02d}</z-n>{task}</p>' for i, task in enumerate(tasks, 1))
photos = "".join(f'<figure style="--d:{i-1}"><img src="{webp(f"ut_P{i:02d}")}" alt=""><figcaption>P{i:02d}</figcaption></figure>' for i in range(1, 6))
pin("method", "사용성 테스트", f"""
<div class="hdr"><p class="kicker"><z-l>05 검증</z-l>사용성 테스트</p>
<h2 class="h2">참가자 <span class="g">5명</span>이 개선 전후에 같은 과업 8개를 수행했습니다</h2>
<p class="lead">개선 전(AS-IS)과 개선 후(TO-BE) 화면에서 참가자가 무엇을 선택했는지, 왜 그렇게 골랐는지 기록했습니다.</p></div>
<div class="ut-body">
  <div class="ut-photos">{photos}</div>
  <div class="ut-tasks"><h3>과업 8개</h3>{task_rows}</div>
</div>
<div class="ut-rule"><h3>과업별 통과 기준</h3><div><p>도움 없이 끝낸 경우만 <b>○ 성공</b>으로 셌습니다.</p>
<p>△ 부분 성공과 × 실패는 성공 수에서 제외했습니다.</p></div><strong>5명 중 <span class="g">4명 이상</span> 성공</strong></div>""", steps=2)

# ═════════ 목표 대비 결과표 — 12/1 추가 테스트
names = {1:"사이즈",2:"시세와 가격의 뜻",3:"가격 역전 이유",4:"95점",5:"배송별 최종 부담액",6:"받는 곳과 취소 조건",7:"판매 방식별 받을 금액",8:"판매 페널티"}
grid = ""
for t in range(1,9):
    a,b = ASIS[t],TOBE[t]
    cells = "".join(f'<i class="cd" style="--d:{(t-1)*5+j}"><span class="ca {CLS[a[j]]}">{a[j]}</span><span class="cb {CLS[b[j]]}">{b[j]}</span></i>' for j in range(5))
    grid += f'<div class="gr{" f" if sc(b)<4 else ""}"><span class="gn">0{t}</span><span class="gl">{names[t]}</span><div class="gc">{cells}</div><span class="gs"><span class="sa">{sc(a)}</span><span class="sb2">{sc(b)}</span>/5</span><span class="gv">{"제외" if sc(b)<4 else "통과"}</span></div>'
pin("result", "목표 대비 결과표", f"""
<div class="rs">
  <div class="rs-l"><p class="kicker"><z-l>05 검증</z-l>목표 대비 결과, 5명 × 8과업</p>
    <h2 class="h2">40번의 과업 중<br>도움 없이 성공한 횟수</h2>
    <p class="goalln"><span>목표</span>핵심 과업 성공률 80%, 과업마다 5명 중 4명</p>
    <div class="big"><b id="bigN">13</b><span>/ 40</span></div>
    <p class="mode"><span class="m0">AS-IS 개선 전 32.5%</span><span class="m1">TO-BE 개선 후 92.5%, 목표 80% 달성</span></p>
    <p class="crit" data-s="2">과업별 4/5 이상인 <b class="g">7개 반영</b>, <b class="r">03번 제외</b><br><small>P03, P04의 AS-IS는 이전 기록이고, 표본이 5명이라 화면 효과로 단정하지 않음</small></p>
    <p class="tim" data-s="2"><z-l>과업 시간</z-l><b>01번</b> 24초에서 <b>10초</b>, <b>05번</b> 32초에서 <b>20초</b>, <b>07번</b> 34초에서 <b>15초</b><br>두 버전 모두 성공한 1명의 기록뿐이라 보조 지표로만 봅니다</p>
  </div>
  <div class="grid"><div class="ghd"><span></span><span>과업</span><span>AS-IS 다음 TO-BE, P01–P05</span><span>성공</span><span>판정</span></div>{grid}<div class="glg"><span><i class="pd ok">○</i>도움 없이 성공</span><span><i class="pd pt">△</i>부분 성공</span><span><i class="pd no">×</i>실패</span></div></div>
</div>""", steps=2)

# ═════════ 테스트 케이스
TCG = [("REQ-22","시세",[("01",1),("03",1),("05",1),("18",1),("04",0)]),("REQ-19","사이즈",[("02",1),("19",1)]),
       ("REQ-04","95점",[("06",1),("07",1),("20",1),("08",0)]),("REQ-08","배송 총액",[("09",1),("10",0)]),
       ("REQ-12","받는 곳과 취소",[("11",1),("12",1)]),("REQ-16","판매",[("13",1),("14",1),("15",1),("16",1),("17",1),("21",1)])]
NA = {"04":"시세 불러오기 실패","08":"검수 사진 누락","10":"세금 조회 실패"}
_ti = [0]
def _tc(x, ok):
    d = _ti[0]; _ti[0] += 1
    if ok: return f'<p class="tc ztc" style="--d:{d}"><b>TC-{x}</b><span class="w">대기</span><span class="p">통과</span><i></i></p>'
    return f'<p class="tc ztc zna" style="--d:{d}"><b>TC-{x}</b><span class="w">대기</span><span class="p">해당 없음</span><i></i><em>{NA[x]}</em></p>'
tcw = "".join(f'<div><h5>{r}<small>{nm}</small></h5>' + "".join(_tc(x, ok) for x, ok in ts) + '</div>' for r, nm, ts in TCG)
pin("tc", "테스트 케이스", f"""
<div class="hdr"><p class="kicker"><z-l>05 검증</z-l>팀 테스트 케이스, 12/8 최종 배포본</p>
<h2 class="h2">화면설계서 조건대로 움직이는지,<br>테스트 케이스 <span class="g">21개</span>로 확인했습니다</h2></div>
<div class="tcw ztcw">{tcw}</div>
<div class="tcs2" data-s="1"><div class="tn ok"><b data-count="18">0</b><span>통과</span></div><div class="tn fl"><b>0</b><span>실패</span></div><div class="tn na"><b data-count="3">0</b><span>해당 없음</span></div>
  <p class="ztcn">해당 없음은 프로토타입 안에서 <b>실패 상황을 만들 수 없던</b> 경우입니다<br>통과로 세지 않고, <b>실서비스에서 확인</b>합니다</p></div>
<i data-s="2"></i>""")

# ── PF-01: 화면을 실제로 눌러 가며, 앞에서 본 값이 뒤에서 그대로 나오는지 잇는다 (원문: KREAM_최종정리 p4–7)
PQ = 2648/2576                       # 기준표 좌표 → 원본 px
PX0, PY0, PSW, PSH = 17, 17, 628, 1366  # 캡처 안에서 화면이 차지하는 자리
PPH = 780; PPW = round(PPH*PSW/PSH); PK = PPW/PSW
PCX, PCW, PCH = 448, 548, 424        # 확대 조각 칸: 왼쪽·폭·높이
PF = [
 ("상품 상세 진입","p01_detail","검색 결과에서 상품 카드를 누른다","MY 사이즈 270 기준 두 가격, KR과 EU 사이즈, 리뷰 핏이 보인다",
  "<b>270(EU 42.5)</b>가 선택된 채 <b>250,000원과 198,000원</b><br>리뷰 핏 정사이즈 81%","REQ-22, 19","TC-01, 19",[("p01_detail",17,588,627,1015)],None,[]),
 ("가격 설명","p02_prices","‘가격 설명’을 누른다","두 가격의 뜻과 차이, 체결 조건이 보인다",
  "판매 희망가 중 최저가, 구매 희망가 중 최고가<br><b>차이 52,000원</b>, 두 가격이 만나면 체결","REQ-22","TC-18",[("p02_prices",46,852,596,1176)],(.862,.42),[("270","01"),("250,000원","01")]),
 ("같은 사이즈 평균","p03_market","시세의 체결 거래까지 내려간다","95점을 뺀 같은 사이즈 기준 평균 거래가가 보인다",
  "95점을 뺀 <b>최근 30건 평균 223,600원</b>(+11.8%)<br>보이는 거래 5건 모두 270","REQ-22","TC-03, 05",[("p03_market",17,262,627,632)],"sw",[("270","01")]),
 ("95점 동일 상품","p04_95list","95점 동일 상품까지 내려간다","95점의 뜻, 가격만으로는 상태를 알 수 없다는 안내가 보인다",
  "“검수에서 하자가 확인된 미착용 상품이에요”<br>270 매물 <b>290,000원과 304,000원</b>","REQ-04","TC-06",[("p04_95list",17,272,627,645)],"sw",[("270","01")]),
 ("고른 배송 총액","p06_buy","‘구매하기’를 누르고 배송비 포함 총액을 본다","270이 유지되고 구매가, 수수료, 배송비, 합계가 함께 보인다",
  "250,000 + 수수료 8,200 + 배송비 3,000 = <b>261,200원</b><br>평균 대비 +26,400원","REQ-08, 19","TC-02",[("p06_buy",17,730,627,1152)],(.688,.918),[("270","01"),("250,000원","01"),("+26,400원","03")]),
 ("빠른배송 100점","p07_buy_fast","‘빠른배송’을 고른다","100점과 95점이 나뉘고, 총액이 고른 배송 기준으로 바뀐다",
  "100점 260,000원, 95점 290,000원~<br>총액 <b>273,500원</b>(수수료 8,500, 배송비 5,000)","REQ-08, 04","TC-07",[("p07_buy_fast",66,582,616,742),("p07_buy_fast",17,903,627,1155)],(.087,.609),[("270","01"),("290,000원","04")]),
 ("95점 가격 차이","p07b_buy95","95점 칸을 누른다","같은 배송 100점과의 가격 차이, 95점의 뜻이 함께 보인다",
  "<b>“새 상품보다 30,000원 비싸요”</b><br>“95점은 검수에서 하자가 확인된 미착용 상품이에요”","REQ-04","TC-20",[("p07b_buy95",17,603,627,940)],(.537,.517),[("270","01"),("290,000원","04")]),
 ("해외배송 총액","p08_buy_overseas","‘해외배송’을 고른다","평균가 비교가 숨겨지고, 관부가세를 더한 총액이 보인다",
  "평균 대비 줄이 사라지고, 총액 <b>283,700원</b><br>220,000 + 7,200 + 3,000 + 관부가세 53,500","REQ-08","TC-09",[("p08_buy_overseas",17,717,627,1147)],(.087,.747),[("270","01")]),
 ("받는 곳과 취소 조건","p10_cancel","빠른배송 100점으로 돌아와 ‘즉시 구매하기’, 취소 조건을 연다","결제 전에 받는 곳과 이 거래 기준 취소 조건이 보인다",
  "받는 곳은 등록한 배송지, 창고보관은 <b>“집으로 배송되지 않아요”</b><br>결제 후 30분까지 무료 취소, 그 뒤에는 취소 불가","REQ-12","TC-11, 12",[("p09_checkout",33,935,613,1125),("p10_cancel",56,792,589,998)],(.087,.429),[("270","01"),("273,500원","06")]),
 ("결제예정금액 일치","p11_cototal","최종 주문정보까지 내려간다","결제예정금액이 구매 시트에서 본 총액과 같다",
  "260,000 + 수수료 8,500 + 배송비 5,000<br>= 결제예정금액 <b>273,500원</b>","REQ-08","PF-01",[("p07_buy_fast",17,903,627,960,"06단계 구매하기 시트에서 본 총액"),("p11_cototal",17,795,627,872,"10단계 배송/결제의 결제예정금액")],"sw",[("273,500원","06")]),
 ("완료 화면","p12_done","‘273,500원 결제하기’를 누른다","완료 안내가 뜨고 실제 결제는 일어나지 않는다",
  "<b>“결제 직전까지 진행했어요”</b><br>안내가 뜨고 흐름이 끝남","완료 화면","PF-01",[("p12_done",55,539,589,823)],(.5,.91),[("273,500원","06")]),
]
_pv = list(dict.fromkeys([x[1] for x in PF] + [c[0] for x in PF for c in x[7]]))
PFVARS = "#pf{" + ";".join(f"--{n}:url({img(n)})" for n in _pv) + "}"
zps = zpc = zpn = zpa = zpw = ""; PTAP = []
for i, (t, scr, act, exp, res, req, tc, crops, tap, keep) in enumerate(PF):
    zps += f'<div class="zps{" zscr" if tap=="sw" else ""}" data-z="{i}" style="background-image:var(--{scr})"></div>'
    # 확대 조각
    hs = [PCW*(c[4]-c[2])/(c[3]-c[1]) for c in crops]
    gap = 12; eq = i == 9
    tot = sum(hs) + gap*(len(crops)-1) + (150 if eq else 0)
    y = (PCH - tot)/2; body = ""; own = []
    for j, (c, h) in enumerate(zip(crops, hs)):
        x0, y0, x1, y1 = [v*PQ for v in c[1:5]]
        if eq: body += f'<p class="zcp" style="top:{y:.0f}px">{c[5]}</p>'; y += 34
        body += (f'<i class="zcr" style="top:{y:.1f}px;height:{h:.1f}px;background-image:var(--{c[0]});background-size:{662/(x1-x0)*100:.3f}% auto;'
                 f'background-position:{x0/(662-(x1-x0))*100:.3f}% {y0/(1400-(y1-y0))*100:.3f}%"></i>')
        if c[0] == scr: own.append((x0, y0, x1, y1, y, y+h))
        y += h
        if eq and j == 0: body += f'<b class="zeq" style="top:{y+8:.0f}px">=</b>'; y += 82
        else: y += gap
    zpc += f'<div class="zpc" data-i="{i}">{body}</div>'
    # 화면 위 링 + 확대 원뿔
    holes = ""
    for n, (x0, y0, x1, y1, ya, yb) in enumerate(own):
        l, tp, w, h = (x0-PX0)*PK, (y0-PY0)*PK, (x1-x0)*PK, (y1-y0)*PK
        l = max(l, 5); w = min(w, PPW-5-l)
        zpn += f'<i class="zpn" data-i="{i}" style="left:{l:.1f}px;top:{tp:.1f}px;width:{w:.1f}px;height:{h:.1f}px"></i>'
        holes += f"M{l+12:.1f} {tp:.1f}h{w-24:.1f}a12 12 0 0 1 12 12v{h-24:.1f}a12 12 0 0 1 -12 12h-{w-24:.1f}a12 12 0 0 1 -12 -12v-{h-24:.1f}a12 12 0 0 1 12 -12z"
        zpw += f'<polygon class="zpw" data-i="{i}" points="{l+w+8:.0f},{tp+8:.0f} {PCX},{ya:.0f} {PCX},{yb:.0f} {l+w+8:.0f},{tp+h+8:.0f}"/>'
    zpn += f'<svg class="zpd" data-i="{i}" width="{PPW}" height="{PPH}"><path fill-rule="evenodd" d="M0 0h{PPW}v{PPH}h-{PPW}z{holes}"/></svg>'
    kp = "".join(f'<span>{v}<em>{n}단계 값</em></span>' for v, n in keep) or '<span>MY 사이즈 270<em>미리 등록해 둔 값</em></span>'
    zpa += (f'<div class="zpa" data-i="{i}"><h3><em>{i+1:02d}</em>{t}<u>✓ 통과</u></h3>'
            f'<dl><dt>행동</dt><dd>{act}</dd><dt>기대 결과</dt><dd>{exp}</dd><dt class="g">실제 결과</dt><dd class="g">{res}</dd></dl>'
            f'<p class="zkp"><i>{"이어진 값" if keep else "시작 조건"}</i>{kp}</p><p class="ztg2">{req}<s></s>{tc}</p></div>')
    PTAP.append(tap if tap else 0)
# 값 추적판: 줄마다 (이름, 시작, 끝, {단계: (표시, 종류)})
CW = 100
LN = [("사이즈", 0, 8, {0:("270","v"),**{j:("","d") for j in range(1,8)},8:("270","v")}),
      ("즉시 구매가", 0, 4, {0:("250,000","v"),1:("","d"),4:("250,000","v")}),
      ("평균 대비", 2, 4, {2:("+26,400","v"),4:("+26,400","v")}),
      ("95점 가격", 3, 6, {3:("290,000","v"),5:("","d"),6:("290,000~","v")}),
      ("총액", 5, 10, {4:("261,200","q"),5:("273,500","v"),6:("304,500~","q"),7:("283,700","q"),8:("","d"),9:("273,500","v"),10:("","d")})]
zl = ""
for n, (nm, a, b, ch) in enumerate(LN):
    zl += (f'<div class="zll{" ztot" if n==4 else ""}"><span>{nm}</span><div class="zlt"><i class="zlb" style="left:{a*CW+CW/2:.0f}px;width:{(b-a)*CW}px"></i><i class="zln" data-a="{a}" data-b="{b}" style="left:{a*CW+CW/2:.0f}px"></i>'
           + "".join(f'<em class="z{k}c" data-c="{c}" style="left:{c*CW+CW/2:.0f}px">{v}</em>' for c, (v, k) in ch.items()) + '</div></div>')
nodes = "".join(f'<i class="znd" data-c="{i}" style="left:{i*CW+CW/2:.0f}px">{i+1:02d}</i>' for i in range(11))
import json as _j
pin("pf", "PF-01 구매 핵심 흐름", f"""
<p class="kicker"><z-l>05 검증</z-l>Primary User Flow 테스트 PF-01</p>
<h2 class="h2">처음부터 결제 직전까지, 값이 끝까지 이어집니다</h2>
<div class="zpct"><b id="pfN">01</b><span>/ 11 단계 통과</span></div>
<div id="zpf" data-tap='{_j.dumps(PTAP)}'>
  <svg class="zpv" width="1700" height="800" viewBox="0 0 1700 800"><defs><linearGradient id="zpg" x1="0" x2="1"><stop offset="0" stop-color="#3DD68C" stop-opacity=".34"/><stop offset="1" stop-color="#3DD68C" stop-opacity=".07"/></linearGradient></defs>{zpw}</svg>
  <div class="zph"><div class="zpp">{zps}{zpn}<i class="ztp"></i></div></div>
  <div class="zpcs">{zpc}</div>
  <div class="zpas">{zpa}</div>
  <div class="zpb"><div class="zpl"></div>
    <div class="zgp"><span style="width:400px">상품 상세</span><span style="width:400px">구매하기 시트</span><span style="width:200px">배송/결제</span><span style="width:100px">완료</span></div>
    <div class="znr"><span>단계</span><div class="zlt"><i class="zlb" style="left:50px;width:1000px"></i><i class="zln" data-a="0" data-b="10" style="left:50px"></i>{nodes}</div></div>
    {zl}
    <div class="zbk" style="left:{170+5*CW+CW/2:.0f}px;width:{4*CW}px"><b>06단계에서 본 총액 = 10단계 결제예정금액</b></div>
  </div>
</div>
<p class="zpno">12/8 최종 배포본 기준. 단계마다 기대 결과가 화면에 그대로 보이면 통과, 회색 총액은 비교만 한 선택</p>""", steps=10, beat=260)

# ═════════ 13-2. 처음 정한 목표 9개의 결과 (목표 문장은 착수보고서와 요구사항정의서 v4)
# 목표 번호, 목표 문장, 결과 [(전, 후, 무엇)], 덧붙임, 사용자 검증, 설계서 기준, 판정 (a 달성, b 부분 달성, c 한계로 남김)   "|" 뒤는 작은 글
GO = [("착수보고서", "핵심 과업 성공률 80% 이상", [("13번", "37번", "40번 중, 92.5%")], "", "5명 × 8과업|기존 화면과 같은 과업", "해당 없음", "a"),
      ("REQ-04", "구매자가 95점의 의미를 알고 가격과 상태를 구분할 수 있어야 한다", [("0명", "5명", "95점 상태와 가격 구분")], "", "04번 과업", "4건 중 3건 통과|TC-08 해당 없음", "a"),
      ("REQ-16", "판매자가 확정 전에 판매 가격과 페널티 조건을 이해할 수 있어야 한다", [("3명", "5명", "판매 방식별 받을 금액"), ("2명", "5명", "판매 페널티")], "", "07, 08번 과업", "6건 중 6건 통과", "a"),
      ("REQ-19", "구매자가 옵션 선택 단계에서 기존 옵션 정보로 판단할 수 있어야 한다", [("3명", "5명", "근거로 내 사이즈 고르기")], "", "01번 과업", "2건 중 2건 통과", "a"),
      ("REQ-22", "구매자가 즉시 구매가, 즉시 판매가, 최근 거래가의 차이를 알고 지금 가격이 적당한지 판단할 수 있어야 한다", [("1명", "4명", "시세와 가격의 뜻"), ("2명", "3명", "가격 역전 이유")], "", "02, 03번 과업|03번은 4명에 못 미침", "5건 중 4건 통과|TC-04 해당 없음", "b"),
      ("REQ-08", "구매자가 일반, 해외배송의 최종 부담액을 한 기준으로 비교할 수 있어야 한다", [("2명", "5명", "배송별 총액 비교")], "접근경로 단축은 미측정", "05번 과업|전후 단계 수 기록 없음", "2건 중 1건 통과|TC-10 해당 없음", "b"),
      ("REQ-12", "구매자가 확정 전에 배송 방법별 수령, 비용, 반품 조건을 확인할 수 있어야 한다", [("0명", "5명", "받는 곳과 취소 조건")], "반품 조건은 미확인", "06번 과업|반품은 묻지 않음", "2건 중 2건 통과", "b"),
      ("착수보고서", "비교 과업 시간 기존보다 20% 단축", [], "단축률을 내지 않음", "두 화면 모두 성공한 사람이<br>과업마다 많아야 1명", "해당 없음", "c"),
      ("REQ-01, 03", "구매자와 판매자가 구성품 포함 여부를 거래 전에 주고받을 수 있어야 한다", [], "이번 범위에서 제외|설문 34.8%뿐, 인터뷰와 리뷰 0건", "테스트하지 않음", "설계하지 않음|검수 절차를 바꿔야 함", "c")]
GV = {"a": "달성", "b": "부분 달성", "c": "한계로 남김"}
def _sm(t): a, _, b = t.partition("|"); return a + (f"<small>{b}</small>" if b else "")
gor = ""
for i, (no, g, res, add, ut, tc, v) in enumerate(GO):
    r = "".join(f'<span><i><b>{a}</b><small>에서</small><b class="{"x" if b == "3명" else "t"}">{b}</b></i><em>{w}</em></span>' for a, b, w in res)
    r += (f'<em class="gvx">{add}</em>' if res else f'<p>{_sm(add)}</p>') if add else ""
    gor += f'<div class="gvr {v}" style="--d:{i}"><p class="gvi">{no}</p><p class="gvg">{g}</p><div class="gvo">{r}</div><p class="gve">{_sm(ut)}</p><p class="gve">{_sm(tc)}</p><p class="gvv"><span>{GV[v]}</span></p></div>'
pin("goalres", "처음 정한 목표 9개의 결과", f"""
<div class="zth"><div><p class="kicker"><z-l>05 검증</z-l>목표 대비 결과, 처음 정한 목표 9개</p>
<h2 class="h2">처음 정한 목표 9개 중 <span class="g">4개를 달성</span>했습니다</h2>
<p class="gvn">목표는 착수보고서와 요구사항정의서 v4의 문장을 옮겼고, 과업별 통과 기준은 5명 중 4명 이상입니다</p></div>
<div class="zsum"><span class="ok"><b>4</b>달성</span><span class="live"><b>3</b>부분 달성</span><span class="out"><b>2</b>한계로 남김</span></div></div>
<div class="gvt"><div class="gvr gvh"><p class="gv2">처음 정한 목표</p><p>결과, 개선 전과 후</p><p>사용자 검증</p><p>설계서 기준 TC</p><p>판정</p></div>{gor}</div>""")

# ═════════ 14. 최종 반영 범위 (한계)
# 추적판 — 항목마다 근거 → 바꾼 것 → 사용자 검증 → 설계서 → 결정 (최종 반영 범위 문서 기준)
TR = [("01", "사이즈", "REQ-19", "리뷰|옵션 선택 어려움 5건", "KR과 EU 함께 표기, MY 사이즈, 리뷰 핏", (3, 5), "TC-02, 19, PF-01", "ok"),
      ("02", "시세와 가격의 뜻", "REQ-22", "화면|판매가 130,000이 구매가 102,000보다 높음", "두 가격 칸, 가격 설명, 같은 사이즈 30건 평균", (1, 4), "TC-01, 03, 05, 18", "ok"),
      ("03", "가격 역전 이유", "REQ-22", "화면|사이즈가 섞인 시세", "화면이 이유를 먼저 말하지 못함", (2, 3), "해당 케이스 없음", "out"),
      ("04", "95점", "REQ-04", "인터뷰|4/4명 95점 가격에 의문", "95점의 뜻, 새 상품과 가격 차이, 흠집 사진", (0, 5), "TC-06, 07, 20", "ok"),
      ("05", "배송별 최종 부담액", "REQ-08", "설문|64명 중 23명 결제 때 처음 앎", "배송 방법별 총액과 결제예정금액 일치", (2, 5), "TC-09, PF-01", "ok"),
      ("06", "받는 곳과 취소 조건", "REQ-12", "인터뷰|3/4명 혼란, P02는 창고로", "받는 곳 표시, 이 거래 기준 취소 마감", (0, 5), "TC-11, 12, PF-01", "ok"),
      ("07", "판매 방식별 받을 금액", "REQ-16", "인터뷰|“18만 원은 어디 간 거예요?”", "즉시 판매와 판매 입찰의 정산 예정액", (3, 5), "TC-13~16, 21", "ok"),
      ("08", "판매 페널티", "REQ-16", "리뷰|페널티를 판매 뒤에 앎 6건", "이 거래 금액 기준 페널티 5, 10, 15%", (2, 5), "TC-17", "ok"),
      ("", "실패 상황 대응", "REQ-22, 19, 04, 08", "화면설계서|예외 기준", "이전 값, ‘하자 없음’, 0원으로 보이지 않게", None, "TC-04, 08, 10 해당 없음", "live")]
DEC = {"ok": "반영", "out": "제외", "live": "실서비스 확인"}
trb = ""
for i, (no, nm, rq, ev_, ch, ut, tc, st) in enumerate(TR):
    utx = f'<b>{ut[0]}명</b><small>에서</small><b class="t">{ut[1]}명</b>' if ut else '<small>사용자 과업 없음</small>'
    trb += (f'<div class="ztr {st}" style="--d:{i}">'
            f'<p class="zt0">{f"<em>{no}</em>" if no else ""}{nm}<small>{rq}</small></p>'
            f'<p class="zt1"><z-s>{ev_.replace("|", "</z-s>", 1)}</p><p class="zt2">{ch}</p><p class="zt3">{utx}</p><p class="zt4">{tc}</p>'
            f'<p class="zt5"><span>{DEC[st]}</span></p></div>')
pin("honest", "최종 반영 범위와 한계", f"""
<div class="zth"><div><p class="kicker"><z-l>06 최종 반영 범위</z-l>근거에서 결정까지</p>
<h2 class="h2">통과하지 못한 것도 <span class="r">그대로</span> 남겼습니다</h2></div>
<div class="zsum"><span class="ok"><b>7</b>반영</span><span class="out"><b>1</b>제외</span><span class="live"><b>1</b>실서비스 확인</span></div></div>
<div class="ztb">
  <div class="ztr zhd"><p class="zt0">항목</p><p class="zt1">근거</p><p class="zt2">바꾼 것</p><p class="zt3">사용자 검증 (5명)</p><p class="zt4">설계서 기준 TC</p><p class="zt5">결정</p></div>
  {trb}
</div>
<div class="zcall">
  <div class="zc zc1" data-s="1"><p class="zck">03번 제외</p><p class="zcq">“모르겠어요. 왜 더 싼지…” <em>P02, 42초</em></p><p>성공한 3명도 시세 내역을 직접 눌러 찾았습니다. 화면이 이유를 먼저 설명하지 못해 <b>반영에서 제외</b>했고, 새 참여자로 재검증합니다.</p></div>
  <div class="zc zc2" data-s="2"><p class="zck">실서비스에서 확인할 실패 3건</p><p>시세 불러오기 실패, 검수 사진 누락, 세금 조회 실패는 프로토타입에서 일어나지 않아 <b>통과로 세지 않고</b> FO 기준은 유지했습니다.</p></div>
  <div class="zc zc3" data-s="3"><p class="zck">실제 결제 화면과 표기 대조 (12/7)</p><p class="zcb"><s>예상 관부가세</s><b>관부가세</b></p><p>FAQ만 보고 “예상”을 붙였지만 실제 KREAM 결제 화면은 관부가세를 총액에 포함해, <b>사용자가 보는 화면</b>을 따랐습니다.</p></div>
</div>""")

# ═════════ 15. 다음 단계
pin("next", "다음 단계", """
<div class="hdr"><p class="kicker"><z-l>06 다음 단계</z-l>운영 정의서</p>
<h2 class="h2">화면을 바꾸면, <span class="g">운영이 지킬 기준</span>도 함께 정해야 합니다</h2></div>
<div class="nx">
  <div class="nl"><h4>다음 단계</h4><ol>
    <li><b>01</b><div><p>03 가격 차이 이유, 새 참여자로 다시 검증</p><span>같은 과업을 주고, 사이즈 차이를 도움 없이 설명하는지 확인</span></div></li>
    <li><b>02</b><div><p>실서비스에서 TC-04, 08, 10 실패 상황 확인</p><span>시세 응답 실패, 사진 없는 95점 매물, 세금 조회 실패를 만들어 표시 확인</span></div></li>
    <li><b>03</b><div><p>운영안과 화면 문구 맞추기</p><span>‘100점’ 라벨 용어, 해외 발송 후<br>‘취소 불가’와 ‘고객센터 문의’ 혼재 정리</span></div></li>
  </ol></div>
</div>""")

# ═════════ 15-2. 운영 정의서: 부서 네 곳의 지금 화면과 출시 후 화면 (ops.html · ops.css · ops.js)
ops = open(os.path.join(HERE, "ops.html"), encoding="utf-8").read().strip()
pin("ops", "운영 정의서", re.sub(r"@(ops_c\d)@", lambda m: img(m.group(1)), ops), steps=8)
OPSCSS = open(os.path.join(HERE, "ops.css"), encoding="utf-8").read() + "".join(f".im-{n}{{content:url({img(n)})}}" for n in sorted(set(re.findall(r"im-(ops_\w+)", ops))))

# ═════════ 16. WBS
WK = ["9/3","9/10","9/17","9/24","10/1","10/8","10/15","10/22","10/29","11/5","11/12","11/19","11/26","12/3","12/10","12/17"]
import datetime as _dt
D0 = _dt.date(2026,9,3); SPAN = (_dt.date(2026,12,18)-D0).days
def pos(md):
    m, d = md.split("."); return ((_dt.date(2026,int(m),int(d))-D0).days)/SPAN*100
WB = [("01 문제 확인, 정의",[("1.1","KREAM 리서치, 경쟁 서비스 분석","이시헌","9.3","9.9"),("1.2","AS-IS 근거 3건","송예현","9.10","9.15"),("1.3","프로젝트 브리프","전영서","9.10","9.17"),
                          ("1.4","실행계획, Decision Log","이준석","9.17","9.29"),("1.5","사용자 조사 Insight","이시헌","9.17","9.29"),("1.6","Target, 우선 문제 확정","이준석","9.17","9.29"),("1.7","요구사항, 우선순위","전영서","10.1","10.8")]),
      ("02 설계",[("2.1","정보구조도(IA), User Flow","이준석","10.8","10.15"),("2.2","기능정의서","이시헌","10.8","10.15"),("2.3","와이어프레임, Prototype","송예현","10.15","10.22"),("2.4","중간보고 (평가1)","전영서","10.22","10.29")]),
      ("03 검증",[("3.1","테스트 시나리오","이준석","10.29","11.5"),("3.2","User Test, 결과 리포트","이시헌","11.5","11.12"),("3.3","2차 Prototype","송예현","11.12","11.26")]),
      ("04 마무리",[("4.1","최종 화면설계서","송예현","11.26","12.3"),("4.2","완료보고서, 발표","전영서","12.3","12.17")])]
wk = "".join(f'<i class="wk" style="left:{i/len(WK)*100:.2f}%"></i>' for i in range(1,len(WK)))
MS = [("10.1","M1"),("10.8","M2"),("10.29","M3"),("11.17","M4"),("12.17","M5")]
ms = "".join(f'<span class="ms" style="left:{pos(d):.2f}%"></span>' for d,_ in MS)
hd = "".join(f'<span style="left:{pos(w.replace("/", ".")):.2f}%">{w}</span>' for w in WK[::2])
wr = f'<div class="wr wh"><span>단계</span><span>ID</span><span>결과물</span><span>담당</span><span>기간</span><span>상태</span><div class="gt">{hd}</div></div>'
for ph, rs in WB:
    for j, (rid, nm, who, a, b) in enumerate(rs):
        dg = rid == "4.2"
        wr += (f'<div class="wr{" wg" if j==0 else ""}"><span class="wph">{ph if j==0 else ""}</span><span class="rid">{rid}</span><span class="nm">{nm}</span><span>{who}</span><span class="rid">{a}–{b}</span>'
               f'<span class="stt{" dg" if dg else ""}">{"DOING" if dg else "DONE"}</span><div class="gt">{wk}{ms}<i class="{"dg" if dg else ""}" style="left:{pos(a):.2f}%;width:{max(.8,pos(b)-pos(a)):.2f}%"></i></div></div>')
pin("wbs", "WBS", f"""
<div class="hdr"><p class="kicker g"><z-l>07 WBS</z-l>실행계획</p>
<h2 class="h2">15주, 결과물 15개를 <span class="g">담당, 기간, 완료 기준</span>으로 나눴습니다</h2></div>
<div class="wbs zwb">{wr}</div>
<div class="msr"><span><b>M1</b>10/1 문제와 범위 확정</span><span><b>M2</b>10/8 요구사항 확정</span><span><b>M3</b>10/29 중간보고</span><span><b>M4</b>11/17 User Test 완료</span><span><b>M5</b>12/17 완료보고</span></div>""")

# ═════════ 17. 회고, 다음에 할 행동
_P = '<svg viewBox="0 0 24 32"><path d="M1 31c0-8 4.5-13 11-13s11 5 11 13z"/><circle cx="12" cy="7" r="6"/></svg>'
RT = [("g", "계속할 것", "설명할 수 있어야<br>성공으로 센다", "<span><b>8곳</b>다시 고침</span><span><b>5명</b>다시 테스트</span>",
       "11/17 본 테스트에서 숫자는 보여 줬지만 참가자가 뜻을 설명하지 못함. 성공 기준을 바꾸고 8곳을 고쳐 5명에게 다시 확인함",
       "다음에도 테스트 계획서에 과업마다 ‘자기 말로 설명하면 성공’ 기준을 먼저 적음"),
      ("r", "다르게 할 것", "숫자로 목표를 잡으면<br>기록할 칸부터 만든다", f"<i>{_P * 5}</i><span>두 화면 모두 성공<b>최대 1명</b></span>",
       "접근경로 25% 단축을 기준으로 잡고 전후 단계 수를 세지 않음. 시간도 비교할 짝이 과업마다 많아야 1명이라 단축률을 내지 못함",
       "기록표에 시작 화면, 끝 화면, 누른 횟수 칸을 두고, 5명 모두 두 화면을 진행함"),
      ("n", "다음에 가져갈 것", "결제 직전 화면까지<br>직접 들어가 본다", "<span><b>55,900원</b>실제 결제 총액에 포함</span>",
       "자주 묻는 질문을 보고 ‘예상 관부가세’로 적음. 12/7 실제 KREAM 결제 화면에는 ‘예상’ 없이 55,900원이 총액에 들어 있었음",
       "비용과 정책 문구는 결제 직전 화면까지 들어가 캡처한 뒤 설계서에 적음")]
pin("retro", "회고, 다음에 할 행동", """
<div class="hdr"><p class="kicker g"><z-l>07 회고</z-l>다음에 할 행동</p><h2 class="h2">있었던 일을 <span class="g">다음 행동</span>으로 바꿨습니다</h2></div>
<div class="rtc">""" + "".join(f'<div class="rt-{c}" style="--d:{i}"><p class="rtk">{k}</p><h3 class="rth">{h}</h3><div class="rtv">{v}</div><p class="rtl">있었던 일</p><p class="rtp">{w}</p><p class="rtl rtn">다음에 할 행동</p><p class="rta">{n}</p></div>'
                               for i, (c, k, h, v, w, n) in enumerate(RT)) + "</div>")

# ═════════ 17-2. 회고 + R&R
_K = "#191613"
# 맡은 일 스티커: 돋보기(리서치) · 체크리스트(검증) · 달력(일정) · 폰과 펜(UI)
ITEM = {"siheon": f'<path d="M74 74 L106 106" stroke="{_K}" stroke-width="20" stroke-linecap="round"/><circle cx="50" cy="50" r="35" fill="#DDF1FF" stroke="{_K}" stroke-width="11"/><path d="M33 46a19 19 0 0 1 15-15" fill="none" stroke="#fff" stroke-width="8" stroke-linecap="round"/>',
        "junseok": f'<rect x="20" y="18" width="80" height="94" rx="13" fill="{_K}"/><rect x="29" y="30" width="62" height="73" rx="5" fill="#FFF8E8"/><rect x="42" y="9" width="36" height="20" rx="8" fill="#8A867D"/>' + "".join(f'<path d="M37 {y}l5 6 10-11" fill="none" stroke="#22B573" stroke-width="6" stroke-linecap="round" stroke-linejoin="round"/><path d="M61 {y+1}h22" stroke="#C9C2B2" stroke-width="6" stroke-linecap="round"/>' for y in (46, 66, 86)),
        "youngseo": f'<rect x="12" y="20" width="96" height="90" rx="16" fill="#fff" stroke="{_K}" stroke-width="7"/><path d="M15 48V36a13 13 0 0 1 13-13h64a13 13 0 0 1 13 13v12z" fill="#FF6A55"/><path d="M37 11v20M83 11v20" stroke="{_K}" stroke-width="9" stroke-linecap="round"/>' + "".join(f'<circle cx="{x}" cy="{y}" r="5.5" fill="#CFCBC2"/>' for x, y in ((34, 65), (51, 65), (68, 65), (85, 65), (34, 88), (51, 88))) + '<path d="M66 87l9 9 17-19" fill="none" stroke="#22B573" stroke-width="8.5" stroke-linecap="round" stroke-linejoin="round"/>',
        "yehyeon": f'<rect x="20" y="8" width="62" height="106" rx="15" fill="{_K}"/><rect x="27" y="16" width="48" height="90" rx="9" fill="#fff"/><rect x="34" y="25" width="34" height="28" rx="6" fill="#FFB7A8"/><path d="M36 63h28M36 73h18" stroke="#CFCBC2" stroke-width="6" stroke-linecap="round"/><rect x="34" y="85" width="34" height="13" rx="6.5" fill="#3DD68C"/><g transform="rotate(38 88 74)"><rect x="80" y="36" width="17" height="54" fill="#F6C866"/><rect x="80" y="27" width="17" height="13" rx="4" fill="#FF6A55"/><path d="M80 90h17l-8.500 18z" fill="#FFE9C9"/><path d="M85.200 101h6.600l-3.300 7z" fill="{_K}"/></g>'}
TEAM = [("siheon", "이시헌", "리서치와 문제 정의", "#FF9C85", (378, 130, 690, 128), ["리서치", "사용자 조사 Insight", "기능정의서", "User Test 결과 리포트"]),
        ("junseok", "이준석", "UX 설계와 검증", "#C9B6F7", (388, 128, 708, 142), ["실행계획", "Decision Log", "IA", "User Flow", "테스트 시나리오"]),
        ("youngseo", "전영서", "일정과 자료", "#9FC3F5", (378, 134, 712, 134), ["프로젝트 브리프", "요구사항 정의서", "중간보고", "완료보고서"]),
        ("yehyeon", "송예현", "UI와 프로토타입", "#8FE8B7", (398, 134, 722, 134), ["AS-IS 근거", "와이어프레임", "Prototype v1–v2", "최종 화면설계서"])]
def member(i, k, nm, role, col, e, jobs):
    ears = "".join(f'<g class="ztm-e" style="transform-origin:{(x+540)/2:.0f}px 230px"><circle cx="{x}" cy="{y}" r="98" fill="#fff"/><circle cx="{x}" cy="{y}" r="85" fill="{_K}"/></g>' for x, y in ((e[0], e[1]), (e[2], e[3])))
    return (f'<div class="ztm" style="--c:{col};--d:{i}"><div class="ztm-t"><div class="ztm-w"><div class="ztm-p"><img src="{webp("team_"+k+"_s")}" alt="">'
            f'<svg viewBox="0 0 1080 1080">{ears}</svg><img src="{webp("team_"+k)}" alt="{nm}"></div></div><svg class="ztm-i" viewBox="0 0 120 120">{ITEM[k]}</svg></div>'
            f'<h5>{nm}<span>{role}</span></h5><p class="ztm-c">{"".join(f"<span>{j}</span>" for j in jobs)}</p></div>')
team = "".join(member(i, *t) for i, t in enumerate(TEAM))
pin("learn", "회고 + R&R", """
<div class="hdr"><p class="kicker g"><z-l>07 회고</z-l>R&amp;R</p><h2 class="h2">15주 동안 배운 것</h2></div>
<div class="lr4 zlr">
  <div data-s="1"><b>01</b><p>근거가 한 곳뿐이면,<br>Must로 두지 않는다</p>
    <div class="zmini zm1"><span class="on">설문 34.8%</span><span>인터뷰 0</span><span>리뷰 0</span></div><em>구성품은 Won’t로</em></div>
  <div data-s="1"><b>02</b><p>보여 주는 것과<br>이해시키는 것은 다르다</p>
    <div class="zmini zm2"><s>보여 주었는가</s><span>이해하고 선택할 수 있는가</span></div><em>판정 기준을 “설명할 수 있는가”로</em></div>
  <div data-s="1"><b>03</b><p>문서와 실제 화면이 다르면,<br>실제 화면을 따른다</p>
    <div class="zmini zm3"><s>예상</s> 관부가세 <b>53,500원</b></div><em>FAQ보다 실제 결제 화면</em></div>
  <div data-s="1"><b>04</b><p>실패도<br>결과로 기록한다</p>
    <div class="zmini zm4"><span>03</span><b>2명에서 3명</b><i>제외</i></div><em>03번 제외, 재검증 예정</em></div>
</div>
<p class="rrk" data-s="2"><z-l>R&amp;R</z-l>매직미키마우스 네 명이 맡은 일</p>
<div class="ztms" data-s="2">""" + team + """</div>""")

# ═════════ 18. 엔딩 — 아웃트로 · 집으로 (오프닝 창고와 수미상관)
iframe("end", "outroF", "엔딩 집으로", "outro_team.html", 1)  # 0 = 대기 화면, 1 = 자동 재생(약 26초)

# ═════════ 글자/ 폴더의 글을 장면에 넣는다
for _n, _s in enumerate(W):
    _m = re.match(r'<section class="[^"]*" id="(\w+)" data-title="([^"]*)"', _s)
    if "srcdoc=" not in _s: W[_n] = TF.apply(_m.group(1), _m.group(2), _s)
TF.finish([re.search(r' id="(\w+)"', s).group(1) for s in W])

tpl = open(os.path.join(HERE, "template.html"), encoding="utf-8").read()
assert tpl.count(PT_LINK) == 1
tpl = tpl.replace(PT_LINK, ptfont("pretendard_deck"))
js = open(os.path.join(HERE, "deck.js"), encoding="utf-8").read()
js = re.sub(r"var CH=\{[^}]*\};", "var CH={journey:1,seller:1,research:1,goal:2,scope:2,req:3,iafn:3,flow:3,spec:3,split:4,method:5,result:5,tc:5,pf:5,goalres:5,honest:6,next:6,ops:6,wbs:7,retro:7,learn:7};", js)
assert "journey:1,seller:1" in js
_sl = js.index('(function(){ var f=document.getElementById("sellerF");'); _sl = js.index("\n", _sl) + 1
js = js[:_sl] + 'var outK=0,endOn=false;hooks.end=function(k){ outK=k; var f=document.getElementById("outroF"); if(f&&f.contentWindow) f.contentWindow.postMessage({outro:k},"*"); };\n(function(){ var f=document.getElementById("outroF"); if(f) f.addEventListener("load",function(){ f.contentWindow.postMessage({outro:outK},"*"); }); })();\n' + js[_sl:]
assert "hooks.end=" in js
_a = "var c=cur?CH[cur.id]||0:0;"
assert js.count(_a) == 1
js = js.replace(_a, 'secs.forEach(function(s){ s.classList.toggle("zon", s===cur); });var _e=!!cur&&cur.id==="end";if(_e!==endOn){endOn=_e;var _f=document.getElementById("outroF");if(_f&&_f.contentWindow)_f.contentWindow.postMessage({outro:_e?outK:0},"*");}' + _a)
_h0 = js.index("hooks.pf=function(k){"); _h1 = js.index("\n};", _h0) + 3
js = js[:_h0] + """var pfT=0;hooks.pf=function(k,p){
  var r=document.getElementById("zpf"), tp=r.querySelector(".ztp"), T=JSON.parse(r.dataset.tap); clearTimeout(pfT);
  function each(q,f){ [].forEach.call(r.querySelectorAll(q),f); }
  function set(){ r.classList.remove("zbusy"); tp.className="ztp";
    each("[data-z]",function(e){ e.classList.toggle("zo",+e.dataset.z<=k); });
    each("[data-i]",function(e){ e.classList.toggle("zo",+e.dataset.i===k); });
    each("[data-c]",function(e){ var c=+e.dataset.c; e.classList.toggle("zo",c<=k); e.classList.toggle("zh",c===k); });
    each(".zln",function(e){ e.style.width=Math.max(0,Math.min(k,+e.dataset.b)-e.dataset.a)*100+"px"; });
    r.querySelector(".zpl").style.transform="translateX("+k*100+"px)"; r.classList.toggle("zfin",k>=9);
    document.getElementById("pfN").textContent=(k+1<10?"0":"")+(k+1); }
  if(p===k-1&&k>0){ r.classList.add("zbusy"); tp.className="ztp"; void tp.offsetWidth;
    if(T[k]==="sw"){ tp.style.left="50%"; tp.style.top="62%"; tp.className="ztp zdrag"; } else { tp.style.left=T[k][0]*100+"%"; tp.style.top=T[k][1]*100+"%"; tp.className="ztp zgo"; }
    pfT=setTimeout(set,480); } else set();
};""" + js[_h1:]
assert "hooks.pf=function(k,p)" in js
# ── 메뉴 클릭 이동 · 탑 버튼 · 탭 클릭
_r = 'addEventListener("resize",fit);\nfit();'
assert js.count(_r) == 1
js = js.replace(_r, """/* ── 바로 가기: 다른 장면이면 짧게 암전, 같은 장면 안이면 바로 단계만 바꿈 ── */
var zf=document.getElementById("zfade"), zfT=0, zmT=0;
function secAt(t){ var m=t+540, r=null; secs.forEach(function(s){ if(m>=s._top&&m<s._top+s._h) r=s; }); return r; }
function jump(t){ cancelAnimationFrame(anim); tgt=null; clearTimeout(zfT);
  if(secAt(t)===secAt(v)){ zf.classList.remove("zo"); go(t,true); return; }
  zf.classList.add("zo"); zfT=setTimeout(function(){ go(t,true); zfT=setTimeout(function(){ zf.classList.remove("zo"); },90); },210); }
function firstStop(s){ for(var i=0;i<stops.length;i++) if(stops[i]>=s._top-2) return stops[i]; return s._top; }
function toChap(c){ for(var i=0;i<secs.length;i++) if(CH[secs[i].id]===c) return jump(firstStop(secs[i])); }
[].forEach.call(chap.querySelectorAll("li"),function(li,i){ li.onclick=function(){ toChap(i+1); navHide(700); }; });
var zup=document.getElementById("zup"); zup.onclick=function(){ zup.blur(); jump(0); };
/* 장면 안의 탭도 눌러서 이동 */
function stepTo(id,k){ var s=document.getElementById(id); jump(s._top+k*(+s.dataset.beat)); }
[].forEach.call(document.querySelectorAll("#iafn .zqt span"),function(e,i){ e.onclick=function(){ stepTo("iafn",i+1); }; });
[].forEach.call(document.querySelectorAll("#flow .xtabs span"),function(e,i){ e.onclick=function(){ stepTo("flow",i); }; });
[].forEach.call(document.querySelectorAll("#pf .znd"),function(e){ e.onclick=function(){ stepTo("pf",+e.dataset.c); }; });
[].forEach.call(document.querySelectorAll("#split .itabs span"),function(e){ e.onclick=function(){ var s=document.getElementById("split"), c=s.querySelector('.card[data-tab="'+e.dataset.i+'"][data-stage="1"]'); jump(Math.round(s._top+(+c.dataset.c)-540)); }; });
/* 발표 중에는 메뉴를 숨김: 마우스를 화면 위쪽에 올릴 때만 메뉴가, 움직일 때만 ↑ 버튼이 잠깐 보임 */
var navT=0, mX=-1, mY=-1;
function navHide(ms){ clearTimeout(navT); navT=setTimeout(function(){ hud.classList.remove("znav"); },ms); }
addEventListener("mousemove",function(e){
  if(e.screenX===mX&&e.screenY===mY) return; var first=mX<0; mX=e.screenX; mY=e.screenY; if(first) return;
  hud.classList.add("zmv"); clearTimeout(zmT); zmT=setTimeout(function(){ hud.classList.remove("zmv"); },1500);
  if(e.clientY<innerHeight*.1){ hud.classList.add("znav"); navHide(2500); }
  else if(hud.classList.contains("znav")&&e.clientY>innerHeight*.14) navHide(250); });
document.documentElement.addEventListener("mouseleave",function(){ navHide(400); });
""" + open(os.path.join(HERE, "ops.js"), encoding="utf-8").read() + """
addEventListener("resize",fit);
fit();""")
for _a, _b in [('else if(k==="Home") go(0); else if(k==="End") go(maxV);', 'else if(k==="Home") jump(0); else if(k==="End") jump(stops[stops.length-1]);\n  else if(k>="1"&&k<="7") toChap(+k);'),
               ("{ t=stops[j]; break; } go(t); }; ov.appendChild(b);", "{ t=stops[j]; break; } jump(t); }; ov.appendChild(b);")]:
    assert js.count(_a) == 1, _a
    js = js.replace(_a, _b)
css = open(os.path.join(HERE, "v19.css"), encoding="utf-8").read() + "\n" + open(os.path.join(HERE, "v20.css"), encoding="utf-8").read()
gen = []
for q in range(1, 7):
    sel = f".st{q}" + (f":not(.st{q+1})" if q < 6 else "")
    gen.append(f"#iafn {sel} .zin.q{q}{{opacity:1;background:var(--fg2);box-shadow:inset 0 0 0 2.5px var(--mint)}}#iafn {sel} .zfp.q{q}{{opacity:1;transform:none}}#iafn {sel} .zfp.q{q}{{transition-delay:.45s}}#iafn {sel} .zqt .q{q}{{background:var(--mint);color:#0D0D0D}}")
for st in range(1, 5):
    for n in range(1, st + 1):
        col = "#FF8A70" if n <= 2 else "var(--mint)"
        cur = n == st
        gen.append(f'.split[data-stage="{st}"] .zs{n}{{color:{col if cur else "var(--ink2)"}}}.split[data-stage="{st}"] .zs{n} i{{background:{col}}}')
for r in range(2, 20):
    gen.append(f"#wbs.zon .zwb .wr:nth-child({r}) .gt i:not(.wk){{transition-delay:{.15 + (r-2)*.07:.2f}s}}")
css += "\n" + "\n".join(gen) + "\n" + PFVARS + "\n" + OPSCSS
# 굵기는 400 · 600 · 700만 쓴다
_w = lambda t: re.sub(r"font:(?:800|900) ", "font:700 ", re.sub(r"font-weight:(?:800|900)\b", "font-weight:700", t))
css = _w(css); tpl = _w(tpl)
# 베이지(노랗게 보임) 대신 중립 회색
css = css.replace("216,211,200", "196,196,196")
def _neutral(m):
    r, gg, b = (int(m.group(1)[i:i+2], 16) for i in (0, 2, 4))
    if r >= gg >= b and 3 <= r - b <= 20 and r > 70: v = round((r + gg + b) / 3); return f"#{v:02X}{v:02X}{v:02X}"
    return m.group(0)
_nt = lambda t: re.sub(r"#([0-9A-Fa-f]{6})\b", _neutral, t)
css = _nt(css); _st = tpl.index("<style>", tpl.index("</style>") if tpl.index("<style>") < 400 and "font-face" in tpl[:600] else 0)
tpl = tpl[:_st] + _nt(tpl[_st:tpl.rindex("</style>")]) + tpl[tpl.rindex("</style>"):]
# 표지에만 원본 글자 굵기와 색을 적용한다.
with open(os.path.join(HERE, "cover.css"), encoding="utf-8") as f:
    css += "\n" + f.read()
tpl = tpl.replace("</style>\n</head>", css + "\n</style>\n</head>", 1)
assert "v19 새 흐름" in tpl
tpl = re.sub(r"<ol><li>01 문제 발견</li>.*?</ol>", "<ol><li>01 문제</li><li>02 목표와 범위</li><li>03 설계</li><li>04 개선 화면</li><li>05 검증</li><li>06 반영과 다음</li><li>07 WBS와 회고</li></ol>", tpl, flags=re.S)
assert "07 WBS와 회고" in tpl
_br = '<span class="brand"><b>KREAM UX/UI 개선</b> · 매직미키마우스</span>'
assert tpl.count(_br) == 1
tpl = tpl.replace(_br, "")
for _a, _b in [('<div id="num"></div>', '<button id="zup" title="맨 처음으로" aria-label="맨 처음으로">↑</button><div id="num"></div>'),
               ('<div id="hud">', '<div id="zfade"></div>\n<div id="hud">'),
               ('<div id="help">→ ↓ 다음 · ← ↑ 이전 · F 전체 화면 · G 전체 장면</div>', "")]:
    assert tpl.count(_a) == 1, _a
    tpl = tpl.replace(_a, _b)
# 표지의 팀원 이름 구분을 제외하고 본문에서 가운데 점과 화살표를 검사한다.
_vis = re.sub(r"<(script|style)[^>]*>.*?</\1>|<[^>]+>", "\n", re.sub(r'srcdoc="[^"]*"|data-src="[^"]*"', "", "\n".join(W[1:])), flags=re.S)
_bad = sorted({l.strip() for l in _vis.split("\n") if re.search(r"[·→←›‹⟶⟷↑↓]|&gt;|&lt;", l)})
for l in _bad[:40]: TF.warn("가운데 점이나 화살표가 들어 있어요: " + l[:120])
out = tpl.replace("<!--SECTIONS-->", "\n".join(W)).replace('<script src="deck6.js"></script>', "<script>\n" + js + "</script>")
# 검색에 나오지 않게
assert out.count("<head>") >= 1
out = out.replace("<head>", '<head>\n<meta name="robots" content="noindex,nofollow,noarchive">', 1)
os.makedirs(os.path.dirname(os.path.abspath(OUT)), exist_ok=True)
open(OUT, "w", encoding="utf-8").write(out)
print("sections:", len(W), "size:", round(len(out) / 1024), "KB")
