"""data/adult-data-v0.3.json 의 문장을 index.html 안(id="adultData")에 넣는다.
문장을 고칠 때: JSON을 고친 뒤  python3 tools/embed_adult_data.py
같은지 확인만:   python3 tools/embed_adult_data.py --check
'지킬 선'은 작성자용 메모라 화면 파일에는 넣지 않는다."""
import json, re, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
data = json.loads((ROOT / 'data/adult-data-v0.3.json').read_text(encoding='utf-8'))
for row in data['분야표']:
    row.pop('지킬 선', None)
body = json.dumps(data, ensure_ascii=False, separators=(',', ':')).replace('<', '\\u003c')

page = ROOT / 'index.html'
with open(page, encoding='utf-8', newline='') as f:
    html = f.read()
pat = re.compile(r'(<script type="application/json" id="adultData">)(.*?)(</script>)', re.S)
found = pat.findall(html)
if len(found) != 1:
    sys.exit('index.html 에 adultData 칸이 하나여야 합니다: %d개' % len(found))
if '--check' in sys.argv:
    sys.exit(0 if found[0][1] == body else 'index.html 의 문장이 data 파일과 다릅니다. 다시 넣어 주세요.')
with open(page, 'w', encoding='utf-8', newline='') as f:
    f.write(pat.sub(lambda m: m.group(1) + body + m.group(3), html))
print('넣기 완료')
