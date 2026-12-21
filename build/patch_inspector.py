# 안전점검(별지 5·6·9) 점검자·확인자 이름을 직접 바꿀 수 있게 + 한 번 바꾸면 계속 그 이름
# - 기본값은 로그인한 소방안전관리자. 점검자 칸(별지 5) 또는 확인자 칸(별지 6)을 고치면 저장(암호화)되고
#   별지 5 점검자 · 별지 6 확인자 · 별지 9 확인자 · PDF 불러오기 확인자에 모두 같은 이름이 들어감
# - 칸을 비우면 다시 로그인한 관리자 이름으로

KEY = "fireplan_b56_inspector_v1"

JS = r'''
  // (WOOMI) 안전점검 점검자·확인자: 직접 바꾼 이름이 있으면 그 이름 (없으면 로그인한 관리자)
  const B56_INSP_KEY = "''' + KEY + r'''";
  function b56LoginName(){ try{ return (WoomiSec.getProfile().manager || "").trim(); }catch(e){ return ""; } }
  function b56CustomInspector(){ try{ return (localStorage.getItem(B56_INSP_KEY) || "").trim(); }catch(e){ return ""; } }
  function b56SyncInspector(skip){
    ["b5-inspector", "b6-confirmer", "b5-pdf-r-inspector"].forEach(id => { const el = document.getElementById(id); if(el && el !== skip) el.value = B5_FIXED_INSPECTOR; });
  }
  function b56SetInspector(v, from){
    v = String(v || "").trim(); const old = B5_FIXED_INSPECTOR, login = b56LoginName();
    try{ if(v && v !== login) localStorage.setItem(B56_INSP_KEY, v); else localStorage.removeItem(B56_INSP_KEY); }catch(e){}
    B5_FIXED_INSPECTOR = v || login;
    b56SyncInspector(from);
    try{ const pc = document.getElementById("b5-pdf-r-confirmer"); if(pc && (!pc.value.trim() || pc.value.trim() === old)) pc.value = B5_FIXED_INSPECTOR; }catch(e){}
    try{ if(!b56CurId){ b9Rows.forEach(r => { const c = String(r.confirmer || "").trim(); if((!c || c === old) && (r.kind || r.content || r.date || r.result)) r.confirmer = B5_FIXED_INSPECTOR; }); saveB9Rows(); } }catch(e){}
    try{ saveB5Meta(); }catch(e){}
    try{ saveB6Meta(); }catch(e){}
    try{ renderB9Form(); }catch(e){}
    try{ b56RenderSigs(); }catch(e){}
    try{ const el = document.getElementById("b3a-officer-name"); if(el && !b3aEditingId && el.value.trim() !== B5_FIXED_INSPECTOR){ el.value = B5_FIXED_INSPECTOR; el.dispatchEvent(new Event("input", { bubbles:true })); } }catch(e){}
    try{ const f = document.getElementById("hotworkFrame"), w = f && f.contentWindow; if(w && typeof w.__wSyncMgr === "function") w.__wSyncMgr(); }catch(e){}
  }
  // 화기작업 화면에서 소방안전관리자 이름을 고쳤을 때 (같은 저장값을 씀)
  window.__wSyncInspector = function(){ b56SetInspector(b56CustomInspector(), null); };
  (function setupB56Inspector(){
    [["b5-inspector", "점검자 이름을 바꾸면 계속 그 이름으로 들어가요 (비우면 로그인한 관리자)"], ["b6-confirmer", "확인자 = 별지 5 점검자와 같은 사람이에요. 바꾸면 계속 그 이름으로 들어가요 (비우면 로그인한 관리자)"]].forEach(([id, tip]) => {
      const el = document.getElementById(id); if(!el) return;
      el.readOnly = false; el.removeAttribute("readonly"); el.title = tip; el.placeholder = b56LoginName() || "성명";
      el.addEventListener("input", ()=> b56SetInspector(el.value, el));
      el.addEventListener("change", ()=>{ if(!el.value.trim()){ b56SetInspector("", null); } });
    });
    const lb = document.querySelector('label[for="b5-pdf-r-inspector"]'); if(lb) lb.textContent = "점검자";
    b56SyncInspector(null);
  })();
'''

PAIRS_A = [
    # 시작할 때: 직접 바꾼 이름이 있으면 그 이름
    ('  let B5_FIXED_INSPECTOR = (function(){ try{ return (window.WoomiSec',
     '  let B5_FIXED_INSPECTOR = (function(){ try{ return (localStorage.getItem("' + KEY + '") || "").trim(); }catch(e){ return ""; } })() || (function(){ try{ return (window.WoomiSec'),
    # 확인자 칸을 잠그던 것 없앰 (아래 setupB56Inspector 에서 연결)
    ('const cf = document.getElementById("b6-confirmer"); if(cf){ cf.value = B5_FIXED_INSPECTOR; cf.readOnly = true; cf.title = "소방안전관리자로 고정돼요"; }',
     'const cf = document.getElementById("b6-confirmer"); if(cf){ cf.value = B5_FIXED_INSPECTOR; }'),
    # 기록을 열 때: 칸에는 지금 점검자 이름
    ('    saveB5Rows(); saveB6Rows(); saveB9Rows(); loadB5Meta(); loadB6Meta(); renderB5Form(); renderB6Form(); renderB9Form(); b56RenderSigs();',
     '    saveB5Rows(); saveB6Rows(); saveB9Rows(); loadB5Meta(); loadB6Meta(); renderB5Form(); renderB6Form(); renderB9Form(); b56RenderSigs();\n    try{ b56SyncInspector(null); }catch(e){}'),
    # 보안 설정에서 이름을 바꾸면: 직접 바꿔 둔 이름은 지우고 새 이름이 모든 서류에
    ('    B5_FIXED_INSPECTOR = nw;\n', '    try{ localStorage.removeItem("' + KEY + '"); }catch(e){}   // (WOOMI) 마지막으로 바꾼 이름이 모든 서류에\n    B5_FIXED_INSPECTOR = nw;\n'),
    ('nameEl.value = (function(){ try{ return (window.WoomiSec', 'nameEl.value = (function(){ try{ return (localStorage.getItem("' + KEY + '") || "").trim(); }catch(e){ return ""; } })() || (function(){ try{ return (window.WoomiSec'),
    ('  load();\n  wireHomeCoverInputs();', JS + '  load();\n  wireHomeCoverInputs();'),
]
