# 교육·훈련(별지 3-1) 인원 특이사항
# - 직접 작성 탭 인원 칸 아래 "인원 특이사항" 입력칸 (기록마다 저장)
# - 서식의 인원 칸 안 "미 실시 근로자수" 아래 "특이사항" 줄: 쓴 날에만 보이고 인쇄됨 (안 쓴 날은 서식 그대로)

PAIRS = [
    ('placeholder="예) 용접·화기작업 공종 (선택)" /></div>\n      </div>\n',
     'placeholder="예) 용접·화기작업 공종 (선택)" /></div>\n      </div>\n'
     '      <div class="field" style="margin-top:10px"><label for="b3a-cnt-note">인원 특이사항 <small style="font-weight:400;color:#8a93a3">(쓴 날만 서식에 들어가요)</small></label>'
     '<textarea id="b3a-cnt-note" rows="2" placeholder="예) 우천으로 외부 작업자 2명 미출역"></textarea></div>\n'),
    ('"b3a-check-note","b3a-main"', '"b3a-check-note","b3a-cnt-note","b3a-main"'),
    ('<td class="label" rowspan="4">인원</td>', '<td class="label" rowspan="4" id="b3a-pv-cnt-label">인원</td>'),
    ('<tr><td class="nowrap">미 실시 근로자수</td><td id="b3a-pv-miss-cnt" style="text-align:center">&nbsp;</td></tr>',
     '<tr><td class="nowrap">미 실시 근로자수</td><td id="b3a-pv-miss-cnt" style="text-align:center">&nbsp;</td></tr>'
     '<tr id="b3a-pv-cntnote-row" style="display:none"><td class="nowrap">특이사항</td><td colspan="3" id="b3a-pv-cntnote" style="white-space:pre-line;text-align:left"></td></tr>'),
    ('    document.getElementById("b3a-pv-miss-cnt").textContent = document.getElementById("b3a-miss-cnt").value || "\\u00A0";\n',
     '    document.getElementById("b3a-pv-miss-cnt").textContent = document.getElementById("b3a-miss-cnt").value || "\\u00A0";\n'
     '    { const __cn = (document.getElementById("b3a-cnt-note").value || "").trim(), __row = document.getElementById("b3a-pv-cntnote-row");   // (WOOMI) 인원 특이사항: 쓴 날만\n'
     '      document.getElementById("b3a-pv-cntnote").textContent = __cn; __row.style.display = __cn ? "" : "none"; document.getElementById("b3a-pv-cnt-label").rowSpan = __cn ? 5 : 4; }\n'),
]
