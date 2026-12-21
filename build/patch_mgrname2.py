# 화기작업 소방안전관리자 이름 = 한 곳에 저장된 이름 (안전점검 점검자와 같은 저장값)
# - 허가서 입력칸에서 고치면 그 이름이 저장되고, 신청서·허가서 화면·인쇄·PDF(저장된 기록 포함)에 모두 그 이름
# - 보안 설정에서 이름을 바꾸면 그 이름으로 (직접 고친 이름은 지워짐), 칸을 비우면 로그인한 관리자
KEY = "fireplan_b56_inspector_v1"
LOGIN = '(()=>{ try{ return (parent.WoomiSec.getProfile().manager || "").trim(); }catch(x){ return ""; } })()'
PAIRS_B = [
    ('const defMgr = ()=>{ try{ const m = parent.WoomiSec',
     'const MGR_CUSTOM_KEY = "' + KEY + '";   // (WOOMI) 직접 바꾼 소방안전관리자 이름 (안전점검과 같은 저장값)\n'
     'const defMgr = ()=>{ try{ const c = (localStorage.getItem(MGR_CUSTOM_KEY) || "").trim(); if(c) return c; }catch(e){} try{ const m = parent.WoomiSec'),
    ('${V(d.safetyMgr || defMgr())}', '${V(defMgr() || d.safetyMgr)}'),
    ('if(k === "safetyMgr"){ try{ localStorage.setItem(MGR_KEY, e.target.value); }catch(err){} }',
     'if(k === "safetyMgr"){ try{ localStorage.setItem(MGR_KEY, e.target.value); }catch(err){} const __v = e.target.value.trim(), __L = ' + LOGIN + '; try{ if(__v && __v !== __L) localStorage.setItem(MGR_CUSTOM_KEY, __v); else localStorage.removeItem(MGR_CUSTOM_KEY); }catch(err){} try{ if(parent.__wSyncInspector) parent.__wSyncInspector(); }catch(err){} }'),
    ('if(!cur.safetyMgr) cur.safetyMgr = defMgr(); editingId = en.id;', 'cur.safetyMgr = defMgr() || cur.safetyMgr; editingId = en.id;'),
    ('try{ const __L = (parent.WoomiSec.getProfile().manager || "").trim(); if(__L && !editingId) cur.safetyMgr = __L; }catch(e){}\n'
     'window.__wApplyManager = (nw, old)=>{ if(editingId) return; const v = String(cur.safetyMgr || "").trim(); if(!v || v === old){ cur.safetyMgr = nw; fillInputs(); render(); } };\n',
     '{ const __m = defMgr(); if(__m) cur.safetyMgr = __m; }\n'
     'window.__wSyncMgr = ()=>{ const m = defMgr(); if(m && cur.safetyMgr !== m){ cur.safetyMgr = m; } const el = document.querySelector("[data-k=safetyMgr]"); if(el && document.activeElement !== el) el.value = cur.safetyMgr || ""; render(); };\n'
     'window.__wApplyManager = ()=> window.__wSyncMgr();\n'
     'document.addEventListener("change", (e)=>{ const t = e.target; if(t && t.dataset && t.dataset.k === "safetyMgr" && !t.value.trim()){ cur.safetyMgr = defMgr(); t.value = cur.safetyMgr; render(); } });   // 비우면 로그인한 관리자\n'),
]
