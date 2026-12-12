# 나란히 놓인 입력칸 줄 맞추기 (교육·안전점검·화기작업 모두)
# - 글자칸·날짜칸·시간칸·선택칸 높이를 38px로 똑같이
# - 이름표가 두 줄이 되어도 입력칸은 같은 줄(아래쪽)에 맞춤
# - 화기작업 허가번호 안내 문구는 이름표 대신 카드 제목 옆으로 (이름표가 한 줄이 되게)

CSS_A = """
  /* (WOOMI) 나란히 놓인 입력칸: 높이를 똑같이, 같은 줄에 맞춤 */
  .field input[type="text"], .field input[type="date"], .field input[type="time"], .field input[type="number"], .field input[type="tel"], .field input[type="email"], .field select{ box-sizing:border-box; height:38px; }
  .field-row > .field{ display:flex; flex-direction:column; }
  .field-row > .field > input, .field-row > .field > select{ margin-top:auto; }
  .field-row > .field{ margin-bottom:0 !important; }   /* 한 칸만 아래 여백이 있으면 입력칸이 어긋남 → 여백은 줄 전체에 */
  .rev-row-editor .field-row:not(:last-child){ margin-bottom:10px; }
"""

PAIRS_A = [
    ('  #b3aSaveLogBtn{ background:var(--navy); color:#fff; border-color:var(--navy); }',
     CSS_A + '  #b3aSaveLogBtn{ background:var(--navy); color:#fff; border-color:var(--navy); }'),
]

PAIRS_B = [
    ('.field label{ font-size:11.5px; color:var(--mute); font-weight:600; }\n',
     '.field label{ font-size:11.5px; color:var(--mute); font-weight:600; }\n'
     '/* (WOOMI) 나란히 놓인 입력칸: 높이를 똑같이, 같은 줄에 맞춤 */\n'
     'input[type=text],input[type=date],input[type=time],select{ box-sizing:border-box; height:38px; }\n'
     '.row > .field > input, .row > .field > select{ margin-top:auto; }\n'),
    ('<div class="card"><h3>허가 사항</h3>\n    <div class="row"><div class="field"><label>허가번호 <small style="font-weight:400">(허가일자를 고르면 다음 번호 자동)</small></label>',
     '<div class="card"><h3>허가 사항 <small>허가일자를 고르면 허가번호가 자동으로 매겨져요</small></h3>\n    <div class="row"><div class="field"><label>허가번호</label>'),
]
