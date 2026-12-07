---
name: paper-translate-zh-tex
description: 把英文学术论文 PDF 按原版式（双栏、图表、公式、参考文献、作者简介）翻译成中文，用 XeLaTeX 排版编译成 PDF 并放到桌面；可在每个图表下加彩色“（图表解读）”，并在文末加“给小学生的讲解”和“读后延伸研究方向”。用于“把这篇论文翻译成中文 / 保留原格式 / 用 tex 编译成 PDF / 中文译本”这类请求。不用于中英对照阅读器（用 nature-reader）或只润色译文。
---

# 论文 PDF → 保留版式的中文 LaTeX 译本

一次完整的流程：读 PDF → 提取文字、图片坐标、参考文献 → 裁出矢量子图 → 分节写中文 LaTeX →（可选）图表解读、通俗讲解、延伸方向 → XeLaTeX 编译 → 逐页目检 → 复制到桌面。

## 环境

- Python 3.9+，需 PyMuPDF（`fitz`）和 Pillow。如果用户的全局说明（CLAUDE.md、AGENTS.md 等）指定了某个 Python 解释器或 conda 环境，就用那个；否则用 PATH 上的 `python`，先确认能 `import fitz, PIL`，缺了再 `pip install pymupdf pillow`。读取下载来的 PDF 时用 `python -I -X utf8 脚本 参数`：`-I` 防止从当前目录加载同名模块，`-X utf8` 解决 Windows 控制台 GBK 编码报错（`-I` 会忽略 `PYTHONIOENCODING`）。
- TeX：PATH 上的 `xelatex`（TeX Live、MiKTeX、TinyTeX 均可）；不在 PATH 上时先找到它的安装位置再用完整路径调用。需要 IEEEtran、xeCJK、subfig、booktabs、multirow、lettrine、hyperref；缺包用 `tlmgr install 包名`（MiKTeX 会自动安装或用其包管理器）。
- 字体：Windows 自带 Times New Roman、SimSun（正文）、SimHei（粗体）、KaiTi（斜体），模板按此设置。macOS / Linux 上先用 `fc-list :lang=zh` 查本机中文字体，把 `\setCJKmainfont` 等换成已有字体（如 Noto Serif CJK SC、Fandol 系列）。
- 本 skill 的脚本在 `scripts/`，模板在 `templates/`。脚本路径以 skill 安装目录为准。
- 工作目录分开：`src/`（原 PDF 副本）、`render/`（页面图和文字）、`fig/`（裁图）、`tex/`（LaTeX 源）、`out/`（编译检查图）。

## 步骤

### 1. 摸清结构
```
python -I -X utf8 scripts/inspect_pdf.py src/paper.pdf WORK
```
看 `render/pNN.png` 了解版式（单/双栏、期刊页眉、起始页码），读 `pNN.txt` 拿正文。打印出的 TEXT/IMG/DRAW 坐标（PDF 点，左上为原点）用于定裁剪框。参考文献、作者简介所在页码也在这一步记下来。

文字很长时分页读 txt，不要一次塞进上下文。

### 2. 裁图（矢量）
写一个 `crops.json`：`{"fig1a": [页码, x0, y0, x1, y1], ..., "photo_pages": [18, 19]}`。
```
python -I -X utf8 scripts/crop_figures.py src/paper.pdf crops.json WORK
```
- 每个子图单独裁，**把原图下方的英文子标题 “(a) …” 留在框外**，用 `\subfloat[中文子标题]` 重排。
- 图里的表格（例如“(c) Comparison”）不要裁，用 `tabular` 重排并翻译。
- 打开 `render/crops_montage.png` 检查：有没有切掉边缘文字（如 “Agent n”），有没有混进相邻子图的一条边。不对就调坐标重裁。
- 图内的英文标签保持原样（无法可靠改图），靠“图表解读”用中文解释。

### 3. 参考文献
```
python -I -X utf8 scripts/extract_refs.py src/paper.pdf 首页 末页 tex/refs.tex --stop "第一位作者名 received"
```
按行坐标把每行归到它上方最近的 `[N]` 标签，能处理跨栏、跨页断开的条目。看输出的 `missing=[]` 是否为空，再抽查几条（尤其是跨页的）。参考文献保留英文，不翻译。正文用 `\C{7}` 得 [7]，`\CR{1}{3}` 得 [1]–[3]，多个写成 `\C{7}、\C{8}`。

### 4. 写中文 LaTeX
从 `templates/main.tex` 起步，按章节拆成 `main.tex`（导言、标题、摘要、前几节）、`sec4.tex`… 等多个文件，每个文件一次写完。

翻译约定：
- 术语首次出现给出英文缩写，如“演化计算（EC）”，全文统一同一个译名（先定词表：如 agent=智能体，agent-based EC=基于智能体的 EC）。
- 作者姓名、期刊名、邮箱、DOI、基金编号保持原样；不确定的中文人名不要猜。作者单位、基金名称、简介正文翻译。
- 公式照原样重排；公式里的标识符（MAS、Agent、State…）保留英文，描述性的集合元素可译成中文（`\text{网格, 立方体}`）。
- 页眉用 `\markboth`，起始页码 `\setcounter{page}{…}` 与原文一致。
- `figure*`/`table*` 放在原文该图出现的那一节开头附近，IEEEtran 会把它排到下一页顶部，与原文位置大致对应。
- 中文段落里引用写“文献\C{32}”“Zhang 等\C{107}”，不要写成“Zhang et al.”。

### 5. 图表解读（用户要求时）
在每个 `figure*`/`table*` 的 `\caption` 和 `\label` 之后加：
```
\figexplain{图表解读：……}
```
模板里 `\figexplain` 用全角“（）”包住、墨绿色小字。内容要具体：坐标轴是什么、曲线走势和大致数值、各子图分别画了什么、颜色/箭头/虚线代表什么、和正文哪一节对应。只写图里看得到的东西，不臆测数据。

### 6. 文末附注（用户要求时）
在作者简介之后 `\input{appendix}`，用 `\onecolumn` 单栏，开头注明“以下内容不属于原文”。参考 `templates/appendix_example.tex` 的结构：
- **附注一：讲给小学生听**——用生活中的类比（猜数字、操场上的机器人等）讲清核心概念、论文分了哪几类、还剩哪些难题，最后一句话总结。短句，不用术语堆砌，必要时指回“见表 I / 图 3”。
- **附注二：读后延伸方向**——6–8 个具体选题，每条写清：从原文哪里引出来、要解决什么问题、可以先做什么实验/对比哪篇文献。说明“未逐一查证是否已有人做过”。最后给一段起步建议。
- 附注中的文献编号也用 `\C{N}`，保证可点击。

### 7. 编译与检查
```
cd tex
xelatex -interaction=nonstopmode -halt-on-error main.tex   # 跑两遍，解决交叉引用
python -I -X utf8 ../scripts/check_output.py main.pdf main.log ../out
```
看 `errors=0`、`undefined_refs=[]`，再打开 `out/montage_*.png` 逐页看：图是否完整、表格是否溢出、图表解读颜色、附注是否在最后。

### 8. 交付
复制到桌面（`[Environment]::GetFolderPath('Desktop')`），文件名用中文标题，如 `论文中文标题_中文译本.pdf`。回复里说明：页数、哪些部分保留英文（图内标签、参考文献、人名）、附注在第几页。

## 踩过的坑

- `\IEEEPARstart{在}{…}` 用汉字会报 `Font \@IEEEPARstartsubfont ... not loadable`，改用 `lettrine`。
- 不加 `[NFSSFamily=ptm]` 时 IEEEtran 的部分文字退回 Latin Modern。
- Git Bash 里用 `sed` 插入 LaTeX 命令：替换串里的 `\u`、`\l` 会被当成大小写转换（`\usepackage` 变成 `Sepackage`，`\lettrine` 丢掉 `l`）。改 LaTeX 源用编辑工具或写成 `.py` 文件再运行，不要在 sed 替换串或 heredoc 里写反斜杠命令。
- 纯文本提取的参考文献编号在条目之后、跨栏条目被拆开，用 `extract_refs.py` 的坐标法。
- 子图裁剪框右边界要留够，否则会切掉 “Agent n”“individual n” 这类靠边标签；也别太宽，会带进相邻子图的线条。
- 作者照片用 `crop_figures.py` 的 `photo_pages` 导出，按 PDF 中的位置（文件名里的 x、y）对应到各位作者。
