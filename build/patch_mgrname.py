# 보안 설정에서 소방안전관리자 이름을 바꾸면 다시 불러오지 않아도 바로 반영
# - 교육·훈련 실시자, 안전점검 점검자·확인자(별지 5·6·9), 화기작업 허가서 소방안전관리자
# - 지금 작성 중인 양식만 바꾸고, 이미 저장된 기록(또는 불러와서 고치는 중인 기록)은 그때 이름 그대로
# - 화기작업: 작성 중이던 허가서가 예전 이름으로 남아 있던 문제(다시 불러와도 안 바뀜)도 함께

APPLY_JS = r'''
  // (WOOMI) 보안 설정에서 소방안전관리자 이름을 바꾸면 바로 반영 (저장된 기록은 그대로)
  window.__wApplyManager = function(nw, old){
    nw = String(nw || "").trim(); old = String(old || "").trim(); if(!nw) return;
    const __prevMgr = String(B5_FIXED_INSPECTOR || "").trim();   // 직접 바꿔 두었던 이름도 새 이름으로
    B5_FIXED_INSPECTOR = nw;
    const same = v => { v = String(v || "").trim(); return !v || v === old; };
    try{   // 교육·훈련 실시자 (새로 작성 중일 때만)
      const el = document.getElementById("b3a-officer-name");
      if(el && !b3aEditingId && (same(el.value) || el.value.trim() === __prevMgr)){ el.value = nw; el.dispatchEvent(new Event("input", { bubbles:true })); }
    }catch(e){ console.error(e); }
    try{   // 안전점검 (별지 5 점검자 · 별지 6 확인자 · 별지 9 확인자)
      const pi = document.getElementById("b5-pdf-r-inspector"); if(pi) pi.value = nw;
      const pc = document.getElementById("b5-pdf-r-confirmer"); if(pc && (same(pc.value) || pc.value.trim() === __prevMgr)) pc.value = nw;
      const cf = document.getElementById("b6-confirmer"); if(cf && (same(cf.value) || cf.value.trim() === __prevMgr)){ cf.value = nw; cf.dispatchEvent(new Event("input", { bubbles:true })); }
      loadB5Meta(); saveB5Meta();
      if(!b56CurId){ b9Rows.forEach(r => { if((same(r.confirmer) || String(r.confirmer || "").trim() === __prevMgr) && (r.kind || r.content || r.date || r.result)) r.confirmer = nw; }); saveB9Rows(); }
      renderB5Form(); renderB6Form(); renderB9Form(); b56RenderSigs();
      try{ b56SyncInspector(null); saveB6Meta(); }catch(e){}
    }catch(e){ console.error(e); }
    try{   // 화기작업
      const f = document.getElementById("hotworkFrame"), w = f && f.contentWindow;
      if(w && typeof w.__wApplyManager === "function") w.__wApplyManager(nw, old);
    }catch(e){ console.error(e); }
  };
'''

PAIRS_A = [
    ('  const B5_FIXED_INSPECTOR = (function(){ try{ return (window.WoomiSec',
     '  let B5_FIXED_INSPECTOR = (function(){ try{ return (window.WoomiSec'),
    ('  load();\n  wireHomeCoverInputs();', APPLY_JS + '  load();\n  wireHomeCoverInputs();'),
]

PAIRS_B = [
    ('try{ const w = JSON.parse(localStorage.getItem(WORK_KEY) || "null"); if(w && w.cur) cur = Object.assign(blank(), w.cur); if(w) editingId = w.editingId || null; }catch(e){}\n',
     'try{ const w = JSON.parse(localStorage.getItem(WORK_KEY) || "null"); if(w && w.cur) cur = Object.assign(blank(), w.cur); if(w) editingId = w.editingId || null; }catch(e){}\n'
     '// (WOOMI) 새로 작성 중인 허가서의 소방안전관리자 = 지금 로그인한 관리자 (예전 이름이 남아 있지 않게)\n'
     'try{ const __L = (parent.WoomiSec.getProfile().manager || "").trim(); if(__L && !editingId) cur.safetyMgr = __L; }catch(e){}\n'
     'window.__wApplyManager = (nw, old)=>{ if(editingId) return; const v = String(cur.safetyMgr || "").trim(); if(!v || v === old){ cur.safetyMgr = nw; fillInputs(); render(); } };\n'),
]
