import base64, pathlib, sys

UP = pathlib.Path(__file__).resolve().parent.parent / "src"
HERE = pathlib.Path(__file__).parent
OUT = pathlib.Path(sys.argv[1]) if len(sys.argv) > 1 else pathlib.Path(__file__).resolve().parent.parent / "index.html"

A = (UP / "교육훈련_원본.html").read_text("utf-8")
B = (UP / "화기작업_원본.html").read_text("utf-8")
core = (HERE / "sec-core.js").read_text("utf-8")
ui = (HERE / "sec-ui.js").read_text("utf-8")
css = (HERE / "sec.css").read_text("utf-8")
lock_html = (HERE / "sec.html").read_text("utf-8")


def rep(s, old, new, count=1):
    n = s.count(old)
    if n != count:
        raise SystemExit(f"expected {count} match(es), found {n}: {old[:80]!r}")
    return s.replace(old, new)


CSP = ("default-src 'none'; "
       "script-src __WSEC_SCRIPT_HASHES__ 'wasm-unsafe-eval' https://cdn.jsdelivr.net blob:; "   # 'unsafe-inline' 없음: 이 파일 안의 스크립트(지문 등록)만 실행
       "style-src 'unsafe-inline'; "
       "img-src data: blob:; font-src data:; media-src data: blob:; "
       "connect-src https://cdn.jsdelivr.net data: blob:; "
       "worker-src blob: https://cdn.jsdelivr.net; "
       "frame-src 'self' blob: data:; child-src 'self' blob:; "
       "object-src 'none'; base-uri 'none'; form-action 'none'")

# ---------------- B (화기작업) : 프레임용으로 가공 ----------------
B = rep(B, "<head>\n", "<head>\n<meta name=\"color-scheme\" content=\"only light\">\n<meta name=\"darkreader-lock\">\n<style>:root{ color-scheme: only light; } *:not(#wsec_n1):not(#wsec_n2):not(#wsec_n3), *:not(#wsec_n1):not(#wsec_n2):not(#wsec_n3)::before, *:not(#wsec_n1):not(#wsec_n2):not(#wsec_n3)::after{ filter:none !important; -webkit-filter:none !important; mix-blend-mode:normal !important; }</style>\n<script>/* WOOMI 보안 코어 연결 */ var WoomiSec = parent.WoomiSec; WoomiSec.installFrame(window); var __wsrc = WoomiSec.src;</script>\n")
B = rep(B, "const idbGet = async (k)=>", "const idbGetRaw = async (k)=>")
B = rep(B, "const idbSet = async (k, v)=>", "const idbSetRaw = async (k, v)=>")
B = rep(B, "let chain = Promise.resolve();\n",
        "const idbGet = async (k)=> WoomiSec.decVal(await idbGetRaw(k));   // 기록은 암호화해서 보관\n"
        "const idbSet = (k, v)=> WoomiSec.trackIdb((async ()=> idbSetRaw(k, await WoomiSec.encVal(v)))());\n"
        "let chain = Promise.resolve();\n")
# 보안: 그림 주소 src="${…}" 는 모두 검사·이스케이프 (조작된 백업으로 속성 탈출 → 화면 위조 차단)
import re as _re
def _wsrc(t, need):
    n = len(_re.findall(r'src="\$\{(.+?)\}"', t))
    if n != need: raise SystemExit(f"src 자리 수가 달라졌어요: {n} (예상 {need})")
    return _re.sub(r'src="\$\{(.+?)\}"', lambda m: 'src="${__wsrc(' + m.group(1) + ')}"', t)
B = _wsrc(B, 5)
# PC 전용: 화면(프레임)이 좁아도 입력창·미리보기를 좌우로 유지
B = rep(B, "@media screen and (max-width:900px){", "@media screen and (max-width:0px){", count=2)
import hashlib as _hl
def _script_hashes(t):
    out = []
    for m in _re.finditer(r'<script(\s[^>]*)?>(.*?)</script>', t, flags=_re.S):
        attrs = m.group(1) or ""
        if _re.search(r'\ssrc\s*=', attrs) or 'application/octet-stream' in attrs: continue
        out.append("'sha256-" + base64.b64encode(_hl.sha256(m.group(2).encode("utf-8")).digest()).decode() + "'")
    return out
if _re.search(r'\son[a-z]+\s*=\s*["\']', B): raise SystemExit("화기작업 화면에 인라인 이벤트 처리기가 있어요 (CSP 에서 막힘)")
_B_HASHES = _script_hashes(B)   # 화기작업 화면(srcdoc)은 바깥 화면의 CSP 를 그대로 물려받음
B_b64 = base64.b64encode(B.encode("utf-8")).decode("ascii")

# ---------------- A (소방안전교육·훈련) + 통합 ----------------
s = A
s = rep(s, '<meta name="viewport" content="width=device-width, initial-scale=1.0" />\n',
        '<meta name="viewport" content="width=device-width, initial-scale=1.0" />\n'
        f'<meta http-equiv="Content-Security-Policy" content="{CSP}" />\n'
        '<meta name="referrer" content="no-referrer" />\n'
        '<meta name="robots" content="noindex, nofollow" />\n'
        '<meta name="color-scheme" content="only light" />\n'   # 브라우저 강제 다크모드 끄기(서식은 항상 흰 종이)
        '<meta name="darkreader-lock" />\n'                      # 다크 리더 확장 프로그램 끄기
        '<style>:root{ color-scheme: only light; }</style>\n'
        f'<script>\n{core}</script>\n')
s = rep(s, "</head>", f"<style>\n{css}</style>\n</head>")

s = rep(s, "<body>\n", "<body>\n" + lock_html)

s = rep(s,
        """<li><button class="gs-navlink" data-route="form/byeolji-3-1" onclick="location.hash='#form/byeolji-3-1'"><span class="gs-navicon">📝</span> 소방안전교육 및 훈련서류</button></li>\n""",
        """<li><button class="gs-navlink" data-route="form/byeolji-3-1" onclick="location.hash='#form/byeolji-3-1'"><span class="gs-navicon">📝</span> 소방안전교육 및 훈련서류</button></li>\n"""
        """    <li><button class="gs-navlink" data-route="hotwork" onclick="location.hash='#hotwork'"><span class="gs-navicon">🔥</span> 화기작업 신청서·허가서</button></li>\n""")
s = rep(s, '<div class="gs-footer">소방안전 교육 및 훈련 서류</div>\n',
        '<div class="gs-footer">소방안전 교육·훈련 · 화기작업 서류\n'
        '    <div class="gs-profile" id="gsProfile"></div>\n'
        '    <div class="gs-sec"><button type="button" data-wsec-settings>⚙️ 보안 설정</button><button type="button" data-wsec-lock>🔒 잠그기</button></div>\n'
        '  </div>\n')

# 앱 스크립트는 잠금 해제 후에 실행
app_marker = "<script>\n(function mergeB56(){"
s = rep(s, app_marker,
        '<!-- ============ 화기작업 신청서·허가서 (별지 7·8) ============ -->\n'
        '<div id="hotworkView" class="view-hidden"><iframe id="hotworkFrame" title="화기작업 신청서·허가서"></iframe></div>\n'
        f'<script type="application/octet-stream" id="woomiHotworkSrc">{B_b64}</script>\n'
        '<script type="text/x-woomi-app">\n(function mergeB56(){')
s = rep(s, "</script>\n<script>\n  /* ================= 화기작업 허가 캘린더",
        "</script>\n<script type=\"text/x-woomi-app\">\n  /* ================= 화기작업 허가 캘린더")

# 라우터: #hotwork 화면 추가
s = rep(s,
        """    if(hash !== "form/byeolji-3-1"){ hash = "form/byeolji-3-1"; history.replaceState(null,"","#"+hash); }\n""",
        """    if(hash !== "form/byeolji-3-1" && hash !== "hotwork"){ hash = "form/byeolji-3-1"; history.replaceState(null,"","#"+hash); }\n""")
s = rep(s,
        """    Object.values(FORM_VIEWS).forEach(viewId=>{\n      document.getElementById(viewId).classList.add("view-hidden");\n    });\n\n    if(hash.startsWith("form/")){""",
        """    Object.values(FORM_VIEWS).forEach(viewId=>{\n      document.getElementById(viewId).classList.add("view-hidden");\n    });\n"""
        """    const hotworkView = document.getElementById("hotworkView");\n"""
        """    hotworkView.classList.add("view-hidden");\n"""
        """    if(hash === "hotwork"){ hotworkView.classList.remove("view-hidden"); window.WoomiHotwork.show(); return; }\n\n"""
        """    if(hash.startsWith("form/")){""")
s = rep(s, """document.querySelectorAll("#globalSidebar .gs-navlink").forEach(el=>{""",
        """document.querySelectorAll("#globalSidebar .gs-navlink").forEach(el=>{""")

# IndexedDB 기록 암호화
s = rep(s, "  async function b3IdbGet(key){\n", "  async function b3IdbGet(key){ return WoomiSec.decVal(await b3IdbGetRaw(key)); }\n  function b3IdbSet(key, val){ return WoomiSec.trackIdb((async ()=> b3IdbSetRaw(key, await WoomiSec.encVal(val)))()); }\n  async function b3IdbGetRaw(key){\n")
s = rep(s, "  async function b3IdbSet(key, val){\n    const db", "  async function b3IdbSetRaw(key, val){\n    const db")

# 통합 글루: 안전점검(별지 5·6) 라우팅·푸터 (조립에서 넣는 화기작업 글루에 이어 붙음)
s = rep(s, '    if(hash !== "form/byeolji-3-1" && hash !== "hotwork"){', '    if(hash === "form/byeolji-6") hash = "form/byeolji-5";\n    if(hash !== "form/byeolji-3-1" && hash !== "hotwork" && hash !== "form/byeolji-5"){')
s = rep(s, '소방안전 교육·훈련 · 화기작업 서류', '소방안전 교육·훈련 · 화기작업 · 안전점검 서류')
# 보안: 그림 주소 이스케이프 (교육훈련·안전점검 쪽)
s = _wsrc(s, 30)
# CSP 에서 'unsafe-inline' 을 빼기 위해: 인라인 onclick 을 data-속성으로 바꾸고 공통 처리기(보안 코어)에서 처리
s, _n1 = _re.subn(r'onclick="location\.hash=\'(#[^\'"]*)\'"', r'data-wroute="\1"', s)
s, _n2 = _re.subn(r'onclick="downloadDeadlineICS\(\'([^\'"]*)\'\)"', r'data-wics="\1"', s)
if (_n1, _n2) != (36, 1): raise SystemExit(f"인라인 처리기 수가 달라졌어요: {_n1}, {_n2}")
if _re.search(r'\son[a-z]+\s*=\s*["\']', s): raise SystemExit("남은 인라인 이벤트 처리기가 있어요 (CSP 에서 막힘): " + _re.search(r'.{60}\son[a-z]+\s*=\s*["\'].{60}', s).group(0))
s = rep(s, "</body>", f"<script>\n{ui}</script>\n</body>")
_hashes = sorted(set(_script_hashes(s) + _B_HASHES))
s = rep(s, "__WSEC_SCRIPT_HASHES__", " ".join(_hashes))

OUT.write_text(s, "utf-8")
print("ok", OUT, len(s.encode()) // 1024, "KB")
