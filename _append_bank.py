# -*- coding: utf-8 -*-
"""从秘籍中的典型算法/公式追加一批题，重算输出，更新 JSON 与 HTML。"""
import json, re, builtins, contextlib, io, os

BASE = r'D:\study_hz\Python随堂练 · 学业水平练习'
HTML = os.path.join(BASE, 'Untitled-1.html')
JSONF = os.path.join(BASE, '题库备份_扩充版.json')


def F(qid, raw, answers, mock=''):
    return {'id': qid, 'type': 'fill', 'raw': raw,
            'answers': [[a] if isinstance(a, str) else a for a in answers], 'mockInputs': mock}


def C(qid, raw, answers, correct, mock=''):
    return {'id': qid, 'type': 'comprehensive', 'raw': raw,
            'fillAnswers': [[a] if isinstance(a, str) else a for a in answers],
            'correctCode': correct, 'mockInputs': mock}


NEW = []

# ---- 秘籍：整除取余的典型应用 ----
NEW.append(F('f61', '''n = int(input("请输入一个三位数:"))
a = n // 100
b = n // 10 ____ 10
c = n % 10
print("反转后:", c * 100 + b * 10 + a)''', ['%'], '123'))
NEW.append(F('f62', '''n = int(input("请输入整数:"))
if n ____ 17 == 0:
    print("能被17整除")
else:
    print("不能被17整除")''', ['%'], '34'))

# ---- 秘籍：迭代法 / 递归法 ----
NEW.append(F('f63', '''n = int(input("请输入月份数:"))
a, b = 1, 1
for i in range(3, n + 1):
    a, b = b, a + b
print("兔子总对数:", ____)''', ['b'], '6'))
NEW.append(F('f64', '''def hanoi(n, a, b, c):
    if n == ____:
        print(a, "->", c)
    else:
        hanoi(n - 1, a, c, b)
        print(a, "->", c)
        hanoi(n - 1, b, a, c)
hanoi(2, "A", "B", "C")''', ['1']))
NEW.append(F('f65', '''n = int(input("请输入n:"))
s = 0
i = 1
while i <= n:
    s += i
    ____ += 1
print("和:", s)''', ['i'], '10'))

# ---- 秘籍：二分查找 ----
NEW.append(F('f66', '''nums = [2, 4, 8, 9, 10, 20, 30, 77, 88, 100]
x = int(input("请输入要查找的数:"))
low, high = 0, len(nums) - 1
while low <= high:
    mid = (low + high) // 2
    if nums[mid] == x:
        print("位置:", ____)
        break
    elif nums[mid] < x:
        low = mid + 1
    else:
        high = mid - 1''', ['mid'], '20'))

# ---- 秘籍：列表操作 ----
NEW.append(F('f67', '''city = ["北京", "上海", "广州"]
city.____(1, "南京")
print(city)''', ['insert']))
NEW.append(F('f68', '''city = ["北京", "上海", "广州"]
city.____(1)
print(city)''', ['pop']))
NEW.append(F('f69', '''a = [3, -5, 7, -2, 9]
pos = 0
neg = 0
for x in a:
    if x > 0:
        ____ += 1
    else:
        neg += 1
print("正数:", pos, "负数:", neg)''', ['pos']))
NEW.append(F('f70', '''for i in range(1, 4):
    print(i, end=____)''', ['""']))

# ---- 秘籍：常考计算类公式（用 Python 表达式算） ----
NEW.append(F('f71', '''freq = 44100
bits = 16
channels = 2
seconds = 5
size = freq * bits * channels * seconds ____ 8
print("声音数据量(Byte):", size)''', ['//']))
NEW.append(F('f72', '''w = 1920
h = 1080
bits = 24
size = w * h * bits // 8 // 1024 // 1024
print("图像大小(MB):", ____)''', ['size']))
NEW.append(F('f73', '''n = 16
size = n * n ____ 8
print("一个16x16点阵汉字占:", size, "字节")''', ['//']))

# ---- 秘籍：进制转换函数 ----
NEW.append(F('f74', '''n = int(input("请输入十进制数:"))
print("二进制:", ____(n))
print("八进制:", oct(n))
print("十六进制:", hex(n))''', ['bin'], '10'))
NEW.append(F('f75', '''s = input("请输入二进制数:")
print("十进制:", int(s, ____))''', ['2'], '10110'))

# ---- 秘籍：枚举法（评分统计） ----
NEW.append(C('c7', '''data = [("小明", 9, 8, 9), ("小红", 8, 9, 8)]
for item in data:
    total = item[1] + item[2] + ____[3]
    print(item[0], "总分:", total)''', ['item'], '''data = [("小明", 9, 8, 9), ("小红", 8, 9, 8)]
for item in data:
    total = item[1] + item[2] + item[3]
    print(item[0], "总分:", total)'''))


def correct_code(q):
    if q['type'] == 'modify':
        return q['correctCode']
    groups = q['fillAnswers'] if q['type'] == 'comprehensive' else q['answers']
    code = q['raw']
    assert code.count('____') == len(groups), (q['id'], code.count('____'), len(groups))
    for g in groups:
        code = code.replace('____', g[0], 1)
    return code


def run_code(code, mocks):
    out = io.StringIO()
    idx = [0]

    def fake_input(prompt=''):
        val = mocks[idx[0]] if idx[0] < len(mocks) else ''
        idx[0] += 1
        out.write((prompt or '') + val + '\n')
        return val

    old = builtins.input
    builtins.input = fake_input
    try:
        with contextlib.redirect_stdout(out):
            exec(compile(code, '<stdin>', 'exec'), {'__builtins__': builtins})
        return out.getvalue().strip()
    finally:
        builtins.input = old


for q in NEW:
    mocks = [s for s in q['mockInputs'].split(',') if s.strip()] if q['mockInputs'] else []
    q['expectedOutput'] = run_code(correct_code(q), mocks)

data = json.load(open(JSONF, encoding='utf-8'))
existing = {q['id'] for q in data['题库']}
add = [q for q in NEW if q['id'] not in existing]
data['题库'].extend(add)
json.dump(data, open(JSONF, 'w', encoding='utf-8'), ensure_ascii=False, indent=2)
print('新增', len(add), '题，总计', len(data['题库']), '题')

# 更新 HTML 内置题库数组
html = open(HTML, encoding='utf-8').read()
js = json.dumps(data['题库'], ensure_ascii=False, indent=12)
html2 = re.sub(r'(if\(!题库\.length\) \{\s*\n\s*题库 = )\[.*?\n\s*\];',
               lambda m: m.group(1) + js + '\n                ];',
               html, count=1, flags=re.S)
assert html2 != html, '题库数组替换失败'
open(HTML, 'w', encoding='utf-8').write(html2)
print('HTML 已更新')
for q in add:
    print(q['id'], '=>', repr(q['expectedOutput'][:70]))
