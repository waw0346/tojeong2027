"""data 폴더의 성인 문장을 index.html 안에 넣는다.
  data/adult-data-v0.3.json  -> id="adultData"
  data/saju-ilgan-v0.2.json  -> id="sajuData"
  data/saju-time-v0.2.json   -> id="sajuTimeData"
  data/saju-20s-v0.2.json    -> id="saju20Data" (30세 미만에게 원문 대신 보이는 문장)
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

# v0.2부터 사주 문장은 파일에 적힌 그대로 화면에 나온다. 학생 전용 말이나 금지한 말이 섞이면 멈춘다
BANNED = re.compile('공부|시험|학원|원장|교재|복습|합격|승진|이혼|복권|(?<!세)부적|흉|최악|치료|효능')


def saju_file(name):
    data = load(name)
    bad = BANNED.search(json.dumps(data, ensure_ascii=False))
    if bad:
        sys.exit(name + ' 에 성인 화면에 쓰지 않는 말이 있습니다: ' + bad.group())
    return data


saju, saju_time = saju_file('saju-ilgan-v0.2.json'), saju_file('saju-time-v0.2.json')

# 30세 미만용 문장은 원문과 같은 자리에 있어야 하고, 자녀·노년 이야기가 남으면 안 된다
OLD = '자녀|손주|노년|말년|후반|나이가? ?들'


def check20(new, base, path):
    for k, v in new.items():
        if k not in base:
            sys.exit('30세 미만용 문장의 자리가 원문에 없습니다: ' + '/'.join(path + [k]))
        if isinstance(v, dict):
            check20(v, base[k], path + [k])
        elif re.search(OLD, v):
            sys.exit('30세 미만용 문장에 자녀·노년 이야기가 있습니다: ' + '/'.join(path + [k]))


saju20 = saju_file('saju-20s-v0.2.json')
check20(saju20, {'시간': saju_time, '일간': saju}, [])


def need20(base, new, path):  # 거꾸로, 원문에 그런 이야기가 있으면 30세 미만용 문장이 꼭 있어야 한다
    for k, v in base.items():
        if isinstance(v, dict):
            need20(v, new.get(k, {}), path + [k])
        elif re.search(OLD, v) and k not in new:
            sys.exit('30세 미만용 문장이 빠졌습니다: ' + '/'.join(path + [k]))


need20({'시간': saju_time, '일간': saju}, saju20, [])

page = ROOT / 'index.html'
with open(page, encoding='utf-8', newline='') as f:
    html = old = f.read()
for id_, body in (('adultData', pack(adult)), ('sajuData', pack(saju)), ('sajuTimeData', pack(saju_time)), ('saju20Data', pack(saju20))):
    pat = re.compile(r'(<script type="application/json" id="%s">)(.*?)(</script>)' % id_, re.S)
    if len(pat.findall(html)) != 1:
        sys.exit('index.html 에 %s 칸이 하나여야 합니다.' % id_)
    html = pat.sub(lambda m: m.group(1) + body + m.group(3), html)
if '--check' in sys.argv:
    sys.exit(0 if html == old else 'index.html 의 문장이 data 파일과 다릅니다. 다시 넣어 주세요.')
with open(page, 'w', encoding='utf-8', newline='') as f:
    f.write(html)
print('넣기 완료')
