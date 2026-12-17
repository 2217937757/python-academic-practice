# 📘 学测通关 · 江苏信息技术练习平台

面向**江苏省普通高中学业水平合格性考试（信息技术）**的全题型练习静态网站。基于 GitHub Pages 部署，无需后端，打开即用。

## 📥 下载 Android App（APK）

**[点击这里直接下载 APK 安装包](https://github.com/2217937757/python-academic-practice/raw/main/%E5%AD%A6%E6%B5%8B%E9%80%9A%E5%85%B3.apk)**（约 0.5 MB）

下载到安卓手机后点击安装（需允许"安装未知来源应用"）。APK 内置全部 2148 题和 Python 运行环境，完全离线可用，数据持久化在手机本机。

> 也可直接访问在线网页版：**https://2217937757.github.io/python-academic-practice/**

## ✨ 功能特性

- **2100+ 道题，覆盖全部题型**：
  | 题型 | 题量 | 说明 |
  |---|---|---|
  | 信息技术基础选择题 | ~550 | 信息基础、计算机组成、网络、信息安全、软件系统 |
  | Python 知识选择题 | 500 | 语法、运算、分支循环、字符串列表、函数、算法、进制 |
  | WPS 表格 / Access 数据库 | 400 | 函数公式、排序筛选、查询、SQL 等 |
  | 综合分析题 | 400 | 智慧校园、物联网、AI、大数据等情境材料题 |
  | Python 编程题 | 300 | 填空 60 / 改错 45 / 综合 45，真实运行判分 |
- **真实运行判分**：Python 代码题在浏览器中由 [Skulpt](https://github.com/skulpt/skulpt) 执行，逐题比对标准输出（全部 150 道代码题的 `expectedOutput` 已用 Skulpt 引擎逐题校验通过）。
- **每题都有答案与解析**：选择题显示【答案】【解析】，代码题显示【答案】【思路】【考点】【易错】，答错后自动展开；语法错误会翻译成中文提示。
- **错题本与进度**：答错自动标记，可按分类练习、顺序练习、题号直达，进度存本地浏览器。
- **完全静态**：数据存 localStorage，无需服务器；首次加载题库需联网，之后缓存可用。

## 📱 Android App（APK）

本项目同时提供封装好的 Android 应用：`android_app/xuetong.apk`（约 0.5 MB）。

- **完整功能**：题库 2148 题、模拟考试、错题重练、考试记录、知识库、离线运行 Python，全部内置在 APK 中。
- **本机持久化**：答题进度、错题本、考试记录、主题等数据写入**应用私有目录**（`/data/data/com.xuetong.app/files/xuetong_data/`），不受浏览器缓存清空影响，重启 App 数据仍在。
- **完全离线**：题库、知识库、Skulpt 运行环境全部打包进 APK，无需联网。
- **数据备份**：App 内「💾 数据」面板可导出/导入 JSON 备份，换手机不丢数据。

安装：把 `xuetong.apk` 传到安卓手机，点击安装（需允许"安装未知来源应用"）。

> 源码在 `android_app/`，`build_en.py` 为构建脚本（需 JDK17 + Android SDK build-tools 36.1.0）。

## 🚀 在线访问

**https://2217937757.github.io/python-academic-practice/**

## 🛠 本地运行

```bash
python -m http.server 8000
# 浏览器打开 http://localhost:8000/index.html
```

> 由于题库用 `fetch` 加载，需通过 HTTP 服务打开；直接双击 `index.html` 无法加载题库。

## 📁 项目结构

```
.
├── index.html                 # 站点入口（全题型练习平台）
├── data/
│   ├── all_bank.json          # 1100 题主题库（当前使用）
│   └── bank.json              # 旧版 85 题题库（兼容保留）
├── questions/                 # 分类题库源文件
│   ├── choice_basic.json      # 300 信息技术基础选择题
│   ├── choice_python.json     # 250 Python 知识选择题
│   ├── office_access.json     # 200 WPS/Access 题
│   ├── comprehensive.json     # 200 综合分析题
│   └── python_code.json       # 150 Python 编程题
├── Untitled-1.html            # 旧版单页（85 题，含知识库与导入导出）
├── 题库备份_扩充版.json        # 旧版备份（85 题 + 114 知识点）
├── 信息技术小高考秘籍.pdf      # 知识库原始资料（扫描版）
└── README.md
```

## 📝 题库数据格式

选择题（JSON 对象）：
```json
{
  "id": "cb_001", "subcategory": "计算机组成",
  "stem": "CPU 的主要功能是（  ）",
  "options": ["运算和控制", "存储数据", "负责输入", "显示图像"],
  "answer": 0, "explanation": "【答案】A\n【解析】……"
}
```

Python 编程题：
```json
{
  "id": "pc_001", "type": "fill",
  "raw": "n = int(input(\"请输入整数:\"))\nif n % 2 ____ 0:",
  "answers": [["=="]], "mockInputs": "8",
  "expectedOutput": "请输入整数:8\n偶数",
  "explanation": "【答案】==\n【思路】……"
}
```

## 🔧 题库维护

- 编辑 `questions/*.json` 后，重新合并生成 `data/all_bank.json`（各文件按顺序拼接，写入 `题库` 字段）。
- 修改代码题后，务必用 Skulpt 引擎重新校验 `expectedOutput`，确保与网页判分一致。
- `answer` 为选项索引（0=A、1=B、2=C、3=D）；`mockInputs` 多个输入用**英文逗号**分隔，与代码中 `input()` 顺序对应。

## 📄 License

MIT
