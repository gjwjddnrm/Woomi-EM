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
# 화기작업 허가서 칸 비율
import importlib.util as _u4
_sp4 = _u4.spec_from_file_location("patch_hotwork_layout", HERE / "patch_hotwork_layout.py"); _m4 = _u4.module_from_spec(_sp4); _sp4.loader.exec_module(_m4)
for _o, _n in _m4.PAIRS: B = rep(B, _o, _n)
# 화기작업: 입력 탭 저장 버튼, 허가번호 이어서 매기기
import importlib.util as _u5
_sp5 = _u5.spec_from_file_location("patch_hotwork_save", HERE / "patch_hotwork_save.py"); _m5 = _u5.module_from_spec(_sp5); _sp5.loader.exec_module(_m5)
for _o, _n in _m5.PAIRS: B = rep(B, _o, _n)
# 화기작업 서명 진하게 보정
import importlib.util as _u2
_sp2 = _u2.spec_from_file_location("patch_hotwork_sig", HERE / "patch_hotwork_sig.py"); _m2 = _u2.module_from_spec(_sp2); _sp2.loader.exec_module(_m2)
for _o, _n in _m2.PAIRS: B = rep(B, _o, _n)
# 화기작업 소방안전관리자 서명: Ctrl+V 붙여넣기
_sp9 = _u2.spec_from_file_location("patch_hotwork_mgrpaste", HERE / "patch_hotwork_mgrpaste.py"); _m9 = _u2.module_from_spec(_sp9); _sp9.loader.exec_module(_m9)
for _o, _n in _m9.PAIRS: B = rep(B, _o, _n)
# 화기작업: 허가서 PDF의 작업자 명단·화기작업자 읽기
_spW = _u2.spec_from_file_location("patch_hotwork_workers", HERE / "patch_hotwork_workers.py"); _mW = _u2.module_from_spec(_spW); _spW.loader.exec_module(_mW)
for _o, _n in _mW.PAIRS: B = rep(B, _o, _n)
# 화기작업: 글자 정보가 없는 허가서 PDF는 글자 인식(OCR)으로 읽기
_spO = _u2.spec_from_file_location("patch_hotwork_ocr", HERE / "patch_hotwork_ocr.py"); _mO = _u2.module_from_spec(_spO); _spO.loader.exec_module(_mO)
for _o, _n in _mO.PAIRS: B = rep(B, _o, _n)
# 소방안전관리자 이름 바꾸면 바로 반영 (화기작업 쪽)
_spM = _u2.spec_from_file_location("patch_mgrname", HERE / "patch_mgrname.py"); _mM = _u2.module_from_spec(_spM); _spM.loader.exec_module(_mM)
for _o, _n in _mM.PAIRS_B: B = rep(B, _o, _n)
_spM2 = _u2.spec_from_file_location("patch_mgrname2", HERE / "patch_mgrname2.py"); _mM2 = _u2.module_from_spec(_spM2); _spM2.loader.exec_module(_mM2)
for _o, _n in _mM2.PAIRS_B: B = rep(B, _o, _n, count=2) if _o.startswith("${V(") else rep(B, _o, _n)
_spAl = _u2.spec_from_file_location("patch_align", HERE / "patch_align.py"); _mAl = _u2.module_from_spec(_spAl); _spAl.loader.exec_module(_mAl)
for _o, _n in _mAl.PAIRS_B: B = rep(B, _o, _n)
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
app_marker = "<script>\n(function mergeB3(){"
s = rep(s, app_marker,
        '<!-- ============ 화기작업 신청서·허가서 (별지 7·8) ============ -->\n'
        '<div id="hotworkView" class="view-hidden"><iframe id="hotworkFrame" title="화기작업 신청서·허가서"></iframe></div>\n'
        f'<script type="application/octet-stream" id="woomiHotworkSrc">{B_b64}</script>\n'
        '<script type="text/x-woomi-app">\n(function mergeB3(){')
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

# 별지 3-1: 사진 많은 쪽을 어두운 쪽으로 잘못 판단해 사진이 반전되던 문제
import importlib.util as _u3
_sp3 = _u3.spec_from_file_location("patch_b3a_darkpage", HERE / "patch_b3a_darkpage.py"); _m3 = _u3.module_from_spec(_sp3); _sp3.loader.exec_module(_m3)
for _o, _n in _m3.PAIRS: s = rep(s, _o, _n)
# 교육일지 PDF 읽기 보완(제목 띠 사진 제외, 공종명 칸 깨진 업체 정리)
_spE = _u3.spec_from_file_location("patch_b3a_edu", HERE / "patch_b3a_edu.py"); _mE = _u3.module_from_spec(_spE); _spE.loader.exec_module(_mE)
for _o, _n in _mE.PAIRS: s = rep(s, _o, _n)

# 별지 3-1: 비상대비훈련 보고서(스캔본) 불러오기 + 별지 3-2 손글씨 소속·성명 그림
import importlib.util as _u6
_sp6 = _u6.spec_from_file_location("patch_b3a_training", HERE / "patch_b3a_training.py"); _m6 = _u6.module_from_spec(_sp6); _sp6.loader.exec_module(_m6)
for _o, _n in _m6.PAIRS: s = rep(s, _o, _n)

# 안전점검 지적내역서(별지 5)·조치 결과 통보서(별지 6)
import importlib.util as _u7
_sp7 = _u7.spec_from_file_location("patch_b56", HERE / "patch_b56.py"); _m7 = _u7.module_from_spec(_sp7); _sp7.loader.exec_module(_m7)
for _o, _n in _m7.PAIRS: s = rep(s, _o, _n)
# 교육·훈련 화면 상단 바
_sp8 = _u7.spec_from_file_location("patch_b3_top", HERE / "patch_b3_top.py"); _m8 = _u7.module_from_spec(_sp8); _sp8.loader.exec_module(_m8)
for _o, _n in _m8.PAIRS: s = rep(s, _o, _n)
# 소방안전관리자 = 로그인한 관리자
_spL = _u7.spec_from_file_location("patch_login_officer", HERE / "patch_login_officer.py"); _mL = _u7.module_from_spec(_spL); _spL.loader.exec_module(_mL)
for _o, _n in _mL.PAIRS: s = rep(s, _o, _n)
# 보안 점검 대응(앱 쪽): XSS 이스케이프, 기록 유실 방지
_spS = _u7.spec_from_file_location("patch_sec_app", HERE / "patch_sec_app.py"); _mS = _u7.module_from_spec(_spS); _spS.loader.exec_module(_mS)
for _o, _n in _mS.PAIRS: s = rep(s, _o, _n)

# 별지 3-1: 하루치 PDF도 적용 즉시 기록 저장
import importlib.util as _u
_sp = _u.spec_from_file_location("patch_b3a_ocr", HERE / "patch_b3a_ocr.py"); _m = _u.module_from_spec(_sp); _sp.loader.exec_module(_m)
for _o, _n in _m.PAIRS: s = rep(s, _o, _n)

# 보안 2차(레드팀) 대응: 저장이 끝난 뒤에만 "저장했어요", 큰 사진 줄이기 등
_spS2 = _u.spec_from_file_location("patch_sec_app2", HERE / "patch_sec_app2.py"); _mS2 = _u.module_from_spec(_spS2); _spS2.loader.exec_module(_mS2)
for _o, _n in _mS2.PAIRS: s = rep(s, _o, _n)
# 안전점검: 별지 9 소방시설 오동작 관리대장 (날짜별 기록의 마지막 장)
_spB9 = _u.spec_from_file_location("patch_b9", HERE / "patch_b9.py"); _mB9 = _u.module_from_spec(_spB9); _spB9.loader.exec_module(_mB9)
for _o, _n in _mB9.PAIRS: s = rep(s, _o, _n)
for _o, _n in _mM.PAIRS_A: s = rep(s, _o, _n)
for _o, _n in _mAl.PAIRS_A: s = rep(s, _o, _n)
# 안전점검 점검자·확인자 직접 바꾸기 (한 번 바꾸면 계속)
_spIn = _u2.spec_from_file_location("patch_inspector", HERE / "patch_inspector.py"); _mIn = _u2.module_from_spec(_spIn); _spIn.loader.exec_module(_mIn)
for _o, _n in _mIn.PAIRS_A: s = rep(s, _o, _n)
# 교육·훈련 인원 특이사항
_spCn = _u2.spec_from_file_location("patch_b3a_cntnote", HERE / "patch_b3a_cntnote.py"); _mCn = _u2.module_from_spec(_spCn); _spCn.loader.exec_module(_mCn)
for _o, _n in _mCn.PAIRS: s = rep(s, _o, _n)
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
