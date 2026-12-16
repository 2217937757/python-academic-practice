# -*- coding: utf-8 -*-
"""生成扩充题库：自动计算 expectedOutput，写 JSON 备份并更新 HTML。"""
import json, re, builtins, contextlib, io, os

BASE = r"D:\study_hz\Python随堂练 · 学业水平练习"
HTML = os.path.join(BASE, "Untitled-1.html")
OUT = os.path.join(BASE, "题库备份_扩充版.json")
VERIFY_JS = os.path.join(BASE, "_verify.js")


def F(qid, raw, answers, mock=''):
    norm = [[a] if isinstance(a, str) else a for a in answers]
    return {'id': qid, 'type': 'fill', 'raw': raw, 'answers': norm, 'mockInputs': mock}


def M(qid, raw, correct, mock=''):
    return {'id': qid, 'type': 'modify', 'raw': raw, 'correctCode': correct, 'mockInputs': mock}


def C(qid, raw, answers, correct, mock=''):
    norm = [[a] if isinstance(a, str) else a for a in answers]
    return {'id': qid, 'type': 'comprehensive', 'raw': raw, 'fillAnswers': norm,
            'correctCode': correct, 'mockInputs': mock}


Q = []

# ---------- 顺序结构 / 输入输出 / 运算 ----------
Q.append(F('f1', '''money = int(____("输入单价"))
print("总价:", money * 2)''', ['input'], '5'))
Q.append(F('f2', '''r = int(input("请输入边长:"))
s = r ____ r
print("面积:", s)''', ['*'], '4'))
Q.append(F('f3', '''n = int(input("请输入一个三位整数:"))
a = ____ // 100
b = n // 10 ____ 10
c = n % ____
print("各位数字之和:", a + b + c)''', ['n', '%', '10'], '123'))
Q.append(F('f4', '''a = int(input("a:"))
b = int(input("b:"))
print("整除结果:", a ____ b)''', ['//'], '17,5'))
Q.append(F('f5', '''n = int(input("请输入一个两位整数:"))
print("十位:", n ____ 10)
print("个位:", n % 10)''', ['//'], '37'))
Q.append(F('f6', '''a = ____(input("请输入整数:"))
print("2倍:", a * 2)''', ['int'], '6'))
Q.append(F('f7', '''name = input("请输入姓名:")
print("你好，" ____ name)''', ['+'], '小明'))
Q.append(F('f8', '''a = 3
b = 5
t = a
a = b
b = ____
print("交换后:", a, b)''', ['t']))
Q.append(F('f9', '''x = int(input("x="))
if x < 0:
    x = ____x
print("绝对值:", x)''', ['-'], '-7'))
Q.append(F('f10', '''price = int(input("单价:"))
num = int(input("数量:"))
print("总价:", price ____ num)''', ['*'], '2,4'))
Q.append(F('f11', '''a = int(input("语文:"))
b = int(input("数学:"))
c = int(input("英语:"))
print("平均分:", (a + b + c) ____ 3)''', ['//'], '80,90,100'))
Q.append(F('f12', '''for i in range(3):
    print(i, end=____)''', ['""']))

# ---------- 分支结构 ----------
Q.append(F('f13', '''n = int(input("请输入整数:"))
if n % 2 ____ 0:
    print("偶数")
else:
    print("奇数")''', ['=='], '8'))
Q.append(F('f14', '''a = int(input("a:"))
b = int(input("b:"))
if a ____ b:
    print("最大值:", a)
else:
    print("最大值:", b)''', ['>'], '7,3'))
Q.append(F('f15', '''s = int(input("成绩:"))
if s >= 90:
    print("A")
____ s >= 60:
    print("B")
else:
    print("C")''', ['elif'], '75'))
Q.append(F('f16', '''ph = ____(input("请输入雨水的PH值:"))
if ph < 4.7:
    print("重度酸雨")
____ ph <= 5.6:
    print("轻度酸雨")
else:
    print("非酸雨")''', ['float', 'elif'], '5.0'))
Q.append(F('f17', '''n = int(input("请输入中国码:"))
if n == 36 ____ n == 37:
    print("推荐国际码:S")
elif n in [38, 39]:
    print("推荐国际码:M")
else:
    print("暂无推荐")''', ['or'], '37'))
Q.append(F('f18', '''t = int(input("请输入骑行时间(分钟):"))
c = input("请输入是否超出停车范围(是/否):")
if t % 30 == ____:
    m = t // 30 * 2
else:
    m = (t // 30 + ____) * 2
if c == "是":
    m = m + ____
print("本次骑行应付款为:", m, "元。")''', ['0', '1', '20'], '31,是'))
Q.append(F('f19', '''y = int(input("请输入年份:"))
if y % 400 == 0 ____ (y % 4 == 0 and y % 100 != 0):
    print("闰年")
else:
    print("平年")''', ['or'], '2024'))
Q.append(F('f20', '''a = int(input("a:"))
if a > 0 ____ a < 10:
    print("1到9之间的数")''', ['and'], '5'))
Q.append(M('m1', '''money= int(print("输入单价"))
print("总价:", money * 2)''', '''money= int(input("输入单价"))
print("总价:", money * 2)''', '5'))
Q.append(M('m2', '''x = int(input("请输入"))
if x = 5:
    print("five")''', '''x = int(input("请输入"))
if x == 5:
    print("five")''', '5'))
Q.append(M('m3', '''score = int(input("请输入分数:"))
if score >= 60:
print("及格")
else:
    print("不及格")''', '''score = int(input("请输入分数:"))
if score >= 60:
    print("及格")
else:
    print("不及格")''', '75'))
Q.append(M('m4', '''x＝int(input("请输入"))
print("x=", x)''', '''x=int(input("请输入"))
print("x=", x)''', '5'))

# ---------- 循环结构 ----------
Q.append(F('f21', '''s = 0
for i in range(1, ____):
    s += i
print("1到100的和:", s)''', ['101']))
Q.append(F('f22', '''n = int(input("请输入一个整数:"))
cnt = 0
while n > 0:
    n = n // 10
    ____ 1
print("位数:", cnt)''', [['cnt +=', 'cnt = cnt +']], '1234'))
Q.append(F('f23', '''n = int(input("请输入项数:"))
s = 0
for i in range(1, n + 1):
    s = s ____ i * 2
print("和:", s)''', ['+'], '5'))
Q.append(F('f24', '''for n in range(100, 1000):
    a = n // 100
    b = n // 10 % 10
    c = n % 10
    if a**3 + b**3 + c**3 ____ n:
        print(n, end=" ")''', ['==']))
Q.append(F('f25', '''for n in range(2, 101):
    s = 0
    for i in range(1, n):
        if n % i == 0:
            s = s + i
    if s ____ n:
        print(n)''', ['==']))
Q.append(F('f26', '''n = int(input("请输入整数:"))
flag = True
for i in range(2, int(n ** 0.5) + 1):
    if n % i == ____:
        flag = False
        break
if flag:
    print("素数")
else:
    print("不是素数")''', ['0'], '17'))
Q.append(F('f27', '''n = int(input("请输入整数:"))
cnt = 0
while n > 0:
    if n % 10 == 3:
        cnt += 1
    n = n ____ 10
print("数字3的个数:", cnt)''', ['//'], '303173'))
Q.append(C('c2', '''rate = 5
money = 1000
for year in range(1, ____):
    money = money * (100 + rate) ____ 100
print("5年后的存款总额为:", ____, "元")''', ['6', '//', 'money'], '''rate = 5
money = 1000
for year in range(1, 6):
    money = money * (100 + rate) // 100
print("5年后的存款总额为:", money, "元")'''))
Q.append(F('f29', '''s = 0
i = 1
while i ____ 10:
    s += i
    i += 1
print("1到10的和:", s)''', ['<=']))
Q.append(F('f30', '''for i in range(1, 10):
    if i == 5:
        ____
    print(i, end=" ")''', ['break']))
Q.append(F('f31', '''s = 0
for i in range(1, 6):
    if i % 2 == 0:
        ____
    s += i
print("奇数和:", s)''', ['continue']))
Q.append(F('f32', '''n = int(input("请输入行数:"))
for i in range(n):
    print("*" ____ n)''', ['*'], '3'))
Q.append(F('f33', '''n = int(input("请输入n:"))
s = 1
for i in range(1, n + 1):
    s ____ i
print("阶乘:", s)''', ['*='], '5'))
Q.append(F('f34', '''m = int(input("m:"))
n = int(input("n:"))
while n != 0:
    t = m ____ n
    m = n
    n = t
print("最大公约数:", m)''', ['%'], '12,18'))
Q.append(M('m5', '''scores = [85, 92, 56, 78]
s = 0
for x in scores:
s = s + x
print("总分:", s)''', '''scores = [85, 92, 56, 78]
s = 0
for x in scores:
    s = s + x
print("总分:", s)'''))

# ---------- 字符串 / 列表 ----------
Q.append(F('f35', '''s = input("请输入一串字符:")
print("长度:", ____(s))''', ['len'], 'hello'))
Q.append(F('f36', '''s = "Python"
print("首字母:", s[____])''', ['0']))
Q.append(F('f37', '''a = [1, 2]
a.____(3)
print(a)''', ['append']))
Q.append(C('c3', '''a = input("输入一个字符串:")
list1 = []
for i in ____:
    list1.append(i)
list1.reverse()
opp_a = ""
for j in ____:
    opp_a = opp_a ____ j
print(____)''', ['a', 'list1', '+', 'opp_a'], '''a = input("输入一个字符串:")
list1 = []
for i in a:
    list1.append(i)
list1.reverse()
opp_a = ""
for j in list1:
    opp_a = opp_a + j
print(opp_a)''', 'abc'))
Q.append(F('f39', '''s = "Python"
print("切片:", s[____])''', ['1:4']))
Q.append(F('f40', '''s = input("请输入字符串:")
ch = input("请输入字符:")
print("出现次数:", s.____(ch))''', ['count'], 'banana,a'))
Q.append(F('f41', '''a = [3, 5, 7, 9]
s = 0
for x in a:
    s ____ x
print("列表和:", s)''', ['+=']))
Q.append(F('f42', '''a = [3, 9, 2, 7]
print("最大值:", ____(a))''', ['max']))
Q.append(F('f43', '''a = [3, 1, 2]
a.____()
print(a)''', ['sort']))
Q.append(F('f44', '''s = "a,b,c"
print(s.____(","))''', ['split']))
Q.append(F('f45', '''a = ["a", "b", "c"]
print(",".____(a))''', ['join']))
Q.append(F('f46', '''a = [1, 2, 3]
if 2 ____ a:
    print("存在")''', ['in']))
Q.append(F('f52', '''s = "hello"
print("最后一个字符:", s[____])''', ['-1']))
Q.append(F('f53', '''a = [1, 2, 3, 4, 5, 6]
s = 0
for x in a:
    if x % 2 == 0:
        s ____ x
print("偶数和:", s)''', ['+=']))
Q.append(F('f54', '''n = int(input("请输入整数:"))
if n % 2 == ____:
    print("奇数")
else:
    print("偶数")''', ['1'], '7'))
Q.append(F('f55', '''word = input("请输入单词:")
print(word.____())''', ['upper'], 'abc'))
Q.append(F('f56', '''a = [5, 3, 8, 1]
print("最小值:", ____(a))''', ['min']))
Q.append(F('f59', '''a = [10, 20, 30]
print("元素个数:", ____(a))''', ['len']))
Q.append(F('f60', '''s = "python"
print(s.____())''', ['capitalize']))

# ---------- 函数 / 综合 ----------
Q.append(F('f47', '''def add(a, b):
    ____ a + b
print(add(3, 4))''', ['return']))
Q.append(F('f48', '''def f(n):
    if n <= 2:
        return 1
    return f(n-1) ____ f(n-2)
print("第7项:", f(7))''', ['+']))
Q.append(F('f49', '''def a(x):
    if x == 1:
        an = 1
    elif x == 2:
        an = 2
    else:
        an = a(x-1) + a(____)
    return an
n = int(input("请输入项数n:"))
print("第n项:", a(n))''', ['x-2'], '6'))
Q.append(F('f50', '''def mx(a, b):
    if a > b:
        ____ a
    else:
        return b
print("较大值:", mx(3, 8))''', ['return']))
Q.append(F('f51', '''n = int(input("请输入n:"))
s = 0
i = 1
while i ____ n + 1:
    s += i
    i += 1
print("和:", s)''', ['<='], '5'))
Q.append(F('f57', '''n = int(input("请输入n:"))
s = 1
while n > 1:
    s ____ n
    n -= 1
print("阶乘:", s)''', ['*='], '5'))
Q.append(F('f58', '''n = int(input("请输入一个正整数:"))
s = 0
for i in range(1, n + 1):
    s += i
if s ____ 100:
    print("超过100")
else:
    print("不超过100")''', ['>'], '14'))
Q.append(C('c1', '''scores = [85, 92, 56, 78]
cnt = 0
for s in scores:
    if s ____ 60:
        ____ 1
print("及格人数:", cnt)''', ['>=', 'cnt +='], '''scores = [85, 92, 56, 78]
cnt = 0
for s in scores:
    if s >= 60:
        cnt += 1
print("及格人数:", cnt)'''))
Q.append(C('c4', '''n = int(input("请输入行数:"))
for i in range(1, ____):
    for j in range(1, i + 1):
        print("*", end="")
    print()''', ['n + 1'], '''n = int(input("请输入行数:"))
for i in range(1, n + 1):
    for j in range(1, i + 1):
        print("*", end="")
    print()''', '4'))
Q.append(C('c5', '''def sum_n(n):
    s = 0
    for i in range(1, ____):
        s += i
    ____ s
n = int(input("请输入n:"))
print("1到n的和:", sum_n(n))''', ['n + 1', 'return'], '''def sum_n(n):
    s = 0
    for i in range(1, n + 1):
        s += i
    return s
n = int(input("请输入n:"))
print("1到n的和:", sum_n(n))''', '10'))
Q.append(C('c6', '''heads = int(input("请输入头数:"))
legs = int(input("请输入脚数:"))
for x in range(heads + 1):
    y = heads - x
    if x * 4 + y * 2 ____ legs:
        print("兔:", x, "鸡:", y)''', ['=='], '''heads = int(input("请输入头数:"))
legs = int(input("请输入脚数:"))
for x in range(heads + 1):
    y = heads - x
    if x * 4 + y * 2 == legs:
        print("兔:", x, "鸡:", y)''', '35,94'))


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
        if idx[0] < len(mocks):
            val = mocks[idx[0]]
            idx[0] += 1
        else:
            val = ''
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


for q in Q:
    mocks = [s for s in q['mockInputs'].split(',') if s.strip()] if q['mockInputs'] else []
    expected = run_code(correct_code(q), mocks)
    assert expected, ('空输出', q['id'])
    q['expectedOutput'] = expected

# 知识点
knowledge = [
    "1. 数据类型：整型 int、浮点型 float。区别：int 整数，float 小数。",
    "2. 输入函数：input()，一般在代码前两行，常与 int()、float() 连用。",
    "3. 输出函数：print()，一般在最后一行。",
    "4. 区分 = 和 ==：= 赋值，== 等于（比较）。",
    "5. 注意区分中英文符号：中文符号较宽 ，。；（） 英文符号较窄 ,.;()",
    "6. 分支格式：if 条件:\n    执行语句1\nelse:\n    执行语句2",
    "7. 多分支格式：if 条件1:\n    语句1\nelif 条件2:\n    语句2\nelse:\n    语句3",
    "8. 算数运算符：求余 %、整除 //、除法 /、乘方 **",
    "9. for 循环：for i in range(1, 6): 表示 i 取 1~5，不含 6。",
    "10. while 循环：while 条件: 条件成立时反复执行，注意要有让条件变化的语句。",
    "11. break 结束整个循环；continue 跳过本次循环，进入下一次。",
    "12. 列表：a = [1, 2, 3]，用 a[0] 取第一个元素，a.append(4) 追加元素。",
    "13. 字符串：len(s) 求长度，s[0] 取首字符，s[1:4] 取切片（不含第 4 位）。",
    "14. 自定义函数：def 函数名(参数): 用 return 返回结果。",
    "15. 常见算法：求和用累加变量 s = s + i；计数用 cnt = cnt + 1。",
]

data = {'题库': Q, '知识点': knowledge}
with open(OUT, 'w', encoding='utf-8') as f:
    json.dump(data, f, ensure_ascii=False, indent=2)
print('题库数量:', len(Q))
print('JSON 已写入:', OUT)

# ---------- 更新 HTML ----------
html = open(HTML, encoding='utf-8').read()

js_array = json.dumps(Q, ensure_ascii=False, indent=12)
new_block = ("            if(!题库.length) {\n"
             "                题库 = " + js_array + ";\n"
             "                保存题库();\n"
             "            }")
html, n = re.subn(r"            if\(!题库\.length\) \{.*?保存题库\(\);\s*\}",
                  lambda m: new_block, html, count=1, flags=re.S)
assert n == 1, '题库替换失败'

# 知识点列表
kb_js = "        let 知识点列表 = " + json.dumps(knowledge, ensure_ascii=False, indent=12) + ";"
html, n = re.subn(r"        let 知识点列表 = \[.*?\n        \];",
                  lambda m: kb_js, html, count=1, flags=re.S)
assert n == 1, '知识点替换失败'

# comprehensive 也按填空渲染
old = "            if(q.type === 'fill') {\n                let html = q.raw.replace"
new = "            if(q.type === 'fill' || q.type === 'comprehensive') {\n                let html = q.raw.replace"
assert html.count(old) == 1, '渲染替换失败'
html = html.replace(old, new)

old = "            if (q.type === 'fill') {\n                const inputs = questionDisplay.querySelectorAll('.fill-input');"
new = "            if (q.type === 'fill' || q.type === 'comprehensive') {\n                const inputs = questionDisplay.querySelectorAll('.fill-input');"
assert html.count(old) == 1, '校验替换失败'
html = html.replace(old, new)

# 输出规范化函数
anchor = "        async function 运行校验() {"
helper = r'''        function 规范化输出(s) {
            return (s || '').replace(/\r\n/g, '\n').replace(/[ \t]+$/gm, '').trim();
        }

'''
assert html.count(anchor) == 1
html = html.replace(anchor, helper + anchor)

# 判分逻辑
old = '''            if(result.success) {
                本次已答对ID.add(q.id);
                outputArea.textContent = `✅ 运行成功\\n输出:\\n${result.output}`;
                outputArea.classList.remove('error-box');
            } else {
                错题ID集合.add(q.id);
                outputArea.textContent = `❌ ${result.error}`;
                outputArea.classList.add('error-box');
            }'''
new = '''            let 判定正确 = result.success;
            let 提示信息 = '';
            if (result.success && q.expectedOutput) {
                判定正确 = 规范化输出(result.output) === 规范化输出(q.expectedOutput);
                if (!判定正确) 提示信息 = `\\n\\n【期望输出】\\n${q.expectedOutput}`;
            }
            if(判定正确) {
                本次已答对ID.add(q.id);
                错题ID集合.delete(q.id);
                outputArea.textContent = `✅ ${q.expectedOutput ? '答案正确' : '运行成功'}\\n输出:\\n${result.output}`;
                outputArea.classList.remove('error-box');
            } else {
                错题ID集合.add(q.id);
                outputArea.textContent = result.success ? `❌ 运行结果不正确${提示信息}` : `❌ ${result.error}`;
                outputArea.classList.add('error-box');
            }'''
assert html.count(old) == 1, '判分替换失败'
html = html.replace(old, new)

# 题型说明
old = "                fill: '📝 填空题：在下划线处填入答案，多个答案用 ; 分隔（如 input;raw_input）',"
new = "                fill: '📝 填空题：在下划线处填入答案，程序输出与标准答案一致才算正确',"
assert html.count(old) == 1
html = html.replace(old, new)
old = "                comprehensive: '🧩 综合题：包含两处填空和两处改错，在编辑器中修改错误并填写下划线答案，运行成功即正确'"
new = "                comprehensive: '🧩 综合题：多处填空，在下划线处填入答案，输出正确才算通过'"
assert html.count(old) == 1
html = html.replace(old, new)

# 录入表单增加期望输出
m = re.search(r'(<input type="text" id="mockInputs"[^>]*>)', html)
assert m, 'mockInputs 输入框未找到'
old = m.group(1)
new = old + '\n            <textarea id="expectedOutputInput" rows="2" placeholder="期望输出（可选；填写后按输出比对判分，留空则只要能运行就算正确）" style="width:100%; margin-top:12px;"></textarea>'
html = html.replace(old, new, 1)

old = "        const mockInputs = document.getElementById('mockInputs');"
new = old + "\n        const expectedOutputInput = document.getElementById('expectedOutputInput');"
assert html.count(old) == 1
html = html.replace(old, new)

m = re.search(r"(newType\.value = q\.type; newQuestionRaw\.value = q\.raw; mockInputs\.value = q\.mockInputs \|\| '';)", html)
assert m, '编辑题目回填行未找到'
old = m.group(1)
new = old + "\n            expectedOutputInput.value = q.expectedOutput || '';"
html = html.replace(old, new, 1)

old = "            newQuestionRaw.value = ''; fillAnswersInput.value = ''; modifyCorrectCode.value = ''; compFillAnswers.value = ''; compCorrectCode.value = ''; mockInputs.value = '';"
new = old + " expectedOutputInput.value = '';"
assert html.count(old) == 1
html = html.replace(old, new)

old = "            let qData = { type, raw, mockInputs: mockInputs.value.trim() };"
new = "            let qData = { type, raw, mockInputs: mockInputs.value.trim(), expectedOutput: expectedOutputInput.value.trim() };"
assert html.count(old) == 1
html = html.replace(old, new)

open(HTML, 'w', encoding='utf-8').write(html)
print('HTML 已更新:', HTML)

# 导出内联脚本供 node 语法检查
m = re.search(r'<script>\s*(\(function\(\)\{.*?\}\)\(\);)\s*</script>', html, re.S)
assert m, '脚本提取失败'
open(VERIFY_JS, 'w', encoding='utf-8').write(m.group(1))
print('校验脚本:', VERIFY_JS)

for q in Q[:8] + Q[-3:]:
    print(q['id'], '=>', repr(q['expectedOutput'][:60]))
