"""data 폴더의 성인 문장을 index.html 안에 넣는다.
  data/adult-data-v0.3.json  -> id="adultData"
  data/saju-ilgan-v0.1.json  -> id="sajuData"
  data/saju-time-v0.1.json   -> id="sajuTimeData"
  data/saju-20s-v0.1.json    -> id="saju20Data" (30세 미만에게 원문 대신 보이는 문장)
문장을 고칠 때: JSON을 고친 뒤  python3 tools/embed_adult_data.py
같은지 확인만:   python3 tools/embed_adult_data.py --check"""
import json, re, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


def load(name):
    return json.loads((ROOT / 'data' / name).read_text(encoding='utf-8'))


def pack(data):
    return json.dumps(data, ensure_ascii=False, separators=(',', ':')).replace('<', '\\u003c')


adult = load('adult-data-v0.3.json')
for row in adult['분야표']:
    row.pop('지킬 선', None)  # 작성자용 메모라 화면 파일에는 넣지 않는다
# '나이별_바꿔쓰기'의 원래 문장은 다른 표의 문장과 글자까지 같아야 화면에서 바뀐다
texts = {v for key, rows in adult.items() if key != '나이별_바꿔쓰기' for r in rows for v in r.values()}
for row in adult['나이별_바꿔쓰기']:
    if row['원래 문장'] not in texts:
        sys.exit("'나이별_바꿔쓰기'의 원래 문장이 다른 표에 없습니다: " + row['쓰는 곳'])

# 사주 원본 파일은 받은 그대로 두고, 학생 전용 말만 화면에 넣을 때 바꾼다
def adapt(name, pairs):
    text = pack(load(name))
    for a, b in pairs:
        if text.count(a) != 1:
            sys.exit('사주 문장에서 바꿀 말이 한 번이 아닙니다: ' + a)
        text = text.replace(a, b)
    return text


saju = adapt('saju-ilgan-v0.1.json', (
    ('공부 시간과 목표를', '배우는 시간과 목표를'),
    ('새로운 교재나 학습 방식에', '새로운 책이나 배움 방식에'),
    ('새로운 유형의 문제와 다양한 풀이 방법을', '새로운 분야와 다양한 배움 방법을'),
    ('하나의 문제를 여러 방향에서 생각하고 다른 사람의 풀이 방법도', '하나의 주제를 여러 방향에서 생각하고 다른 사람의 생각도'),
    ('충분히 복습하고', '충분히 되새기고'),
))
saju_time = adapt('saju-time-v0.1.json', (
    ('충분히 복습하며 정리해', '충분히 되새기며 정리해'),
    ('꾸준한 복습에도 시간을', '꾸준히 되새기는 일에도 시간을'),
    ('진도가 늦어지지', '배움이 늦어지지'),
))

# 30세 미만용 문장은 원문과 같은 자리에 있어야 하고, 자녀·노년 이야기가 남으면 안 된다
def check20(new, base, path):
    for k, v in new.items():
        if k not in base:
            sys.exit('30세 미만용 문장의 자리가 원문에 없습니다: ' + '/'.join(path + [k]))
        if isinstance(v, dict):
            check20(v, base[k], path + [k])
        elif re.search('자녀|손주|노년|말년|인생 후반|나이가 들', v):
            sys.exit('30세 미만용 문장에 자녀·노년 이야기가 있습니다: ' + '/'.join(path + [k]))


saju20 = load('saju-20s-v0.1.json')
check20(saju20, {'시간': json.loads(saju_time), '일간': json.loads(saju)}, [])

page = ROOT / 'index.html'
with open(page, encoding='utf-8', newline='') as f:
    html = old = f.read()
for id_, body in (('adultData', pack(adult)), ('sajuData', saju), ('sajuTimeData', saju_time), ('saju20Data', pack(saju20))):
    pat = re.compile(r'(<script type="application/json" id="%s">)(.*?)(</script>)' % id_, re.S)
    if len(pat.findall(html)) != 1:
        sys.exit('index.html 에 %s 칸이 하나여야 합니다.' % id_)
    html = pat.sub(lambda m: m.group(1) + body + m.group(3), html)
if '--check' in sys.argv:
    sys.exit(0 if html == old else 'index.html 의 문장이 data 파일과 다릅니다. 다시 넣어 주세요.')
with open(page, 'w', encoding='utf-8', newline='') as f:
    f.write(html)
print('넣기 완료')
