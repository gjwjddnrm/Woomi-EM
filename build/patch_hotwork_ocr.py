# 화기작업: 글자 정보가 없는 허가서 PDF(글자가 그림 선으로만 그려진 PDF, 예: NesPDF로 저장한 파일)도 읽기
# - 그 쪽에 글자가 하나도 없으면 쪽을 그림으로 그려 글자 인식(OCR)으로 줄을 만들고, 지금과 같은 방법으로 허가서 내용을 뽑음
# - 글자 인식이 자주 틀리는 곳 보정: "■" 표시, 허가번호 앞 글자(SWL)
# - 글자 인식으로 읽은 쪽이 있으면 상태 줄에 확인 안내

OCR_JS = r'''
// (WOOMI) 글자 정보가 없는 쪽: 그림으로 그려 글자 인식으로 줄 만들기 (pageLines 와 같은 모양으로 돌려줌)
function ocrFixLine(t){
  t = String(t || "").replace(/\s+/g, " ").trim();
  t = t.replace(/^\S{1,2}\s+(?=(화기작업|추가유해위험요인|위험성감소대책|작[업엄]완료확인))/, "■ ");   // ■ 를 다른 글자로 읽은 경우
  t = t.replace(/(허가번호\s*[:：]\s*)(\S*?)-?(\d{6}-\d{3})/, (m, a, pre, n) => a + (/^[A-Z]{2,5}-?$/.test(pre) ? pre.replace(/-$/, "") : "SWL") + "-" + n);
  t = t.replace(/[：]/g, ":");
  return t;
}
async function ocrPageLines(page, note){
  const sc = 3, vp = page.getViewport({ scale: sc }), c = mkCanvas(vp.width, vp.height), g = c.getContext("2d");
  g.fillStyle = "#fff"; g.fillRect(0, 0, c.width, c.height);
  await page.render({ canvasContext: g, viewport: vp }).promise;
  if(note) note("글자 정보가 없는 PDF라 글자 인식으로 읽는 중이에요...");
  const w = await getTess(); await w.setParameters({ tessedit_pageseg_mode: "4", preserve_interword_spaces: "1", tessedit_char_whitelist: "" });
  const { data } = await w.recognize(c);
  const lines = [], meta = [];
  (data.lines || []).slice().sort((a, b)=> a.bbox.y0 - b.bbox.y0).forEach(l => {
    const t = ocrFixLine(l.text); if(!t || !/[가-힣A-Za-z0-9]/.test(t)) return;
    lines.push(t); meta.push({ x0: l.bbox.x0 / sc, right: (l.words || []).some(wd => wd.text.trim() && wd.bbox.x0 / sc > 300) });
  });
  lines.meta = meta; lines.ocr = true; return lines;
}
'''

PAIRS = [
    ('async function pageLines(page){\n  const tc = await page.getTextContent();\n',
     OCR_JS + 'async function pageLines(page, note){\n  const tc = await page.getTextContent();\n'
     '  if(!tc.items.some(it => it.str && it.str.trim())) return ocrPageLines(page, note);   // (WOOMI) 글자 정보가 없으면 글자 인식\n'),
    ('        const page = await doc.getPage(p), lines = await pageLines(page); total++;',
     '        const page = await doc.getPage(p), lines = await pageLines(page, (t)=> st(`⏳ ${f.name} ${p}/${doc.numPages}쪽: ${t}`)); total++; if(lines.ocr) __ocrN++;'),
    ('    let total = 0, permits = 0, newCrew = null;', '    let total = 0, permits = 0, newCrew = null, __ocrN = 0;'),
    ('  }catch(err){ console.error(err); st("❌ 읽는 중 문제가 생겼어요: " + (err && err.message || err)); }\n  finally{ btn.disabled = false; renderImp(); renderCrew(); }',
     '    if(__ocrN) st($("#impStatus").textContent + ` (글자 정보가 없는 PDF ${__ocrN}쪽은 글자 인식으로 읽었어요. 허가번호·날짜·이름·연락처를 꼭 확인해주세요)`);\n'
     '  }catch(err){ console.error(err); st("❌ 읽는 중 문제가 생겼어요: " + (err && err.message || err)); }\n  finally{ btn.disabled = false; renderImp(); renderCrew(); }'),
]
