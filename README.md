# paper-translate-zh-tex

把英文学术论文 PDF 翻译成中文，并尽量保留原文版式：双栏排版、图、表、公式、参考文献、作者简介都按原文位置重排，最后用 XeLaTeX 编译成 PDF。

这是一个给 AI 编程助手用的 skill（`SKILL.md` + 辅助脚本 + LaTeX 模板），可以装在 Claude Code、OpenAI Codex 和 Google Antigravity 里。装好之后，对助手说“把这篇论文翻译成中文，保留原格式，用 tex 编译成 PDF”，它就会按 `SKILL.md` 里的流程来做。

> An agent skill that translates an English paper PDF into Chinese while keeping the original layout (two columns, figures, tables, equations, references, author bios), typesets it with XeLaTeX, and can optionally add colored figure explanations, a plain-language summary, and follow-up research ideas. Works with Claude Code, Codex and Antigravity.

## 能得到什么

- **保留版式的中文译本**：页眉、起始页码、章节编号、公式编号与原文一致；`figure*` / `table*` 放在原文对应位置附近。
- **矢量原图**：图片从原 PDF 直接裁成矢量 PDF，放大不糊；英文子标题换成中文 `\subfloat` 子标题；图里嵌的表格用 `tabular` 重排并翻译。
- **可点击的引用**：参考文献自动提取成 `thebibliography`（保留英文），正文里的 `[7]`、`[1]–[3]` 都能跳转。
- **图表解读（可选）**：每个图表下面加一段中文说明，用全角“（ ）”括起来，墨绿色小字，和正文、链接颜色区分。
- **文末附注（可选）**：
  - “讲给小学生听”：用生活中的类比解释论文讲了什么；
  - “读后延伸方向”：从原文引出的若干具体选题和起步建议。
- 编译完成后复制到桌面。

## 安装

skill 本身就是这个文件夹。把仓库克隆到对应工具的 skills 目录下即可（把 `<your-name>` 换成仓库所在的 GitHub 账号）。

Windows（PowerShell）：

```powershell
git clone https://github.com/<your-name>/paper-translate-zh-tex "$env:USERPROFILE\.claude\skills\paper-translate-zh-tex"
```

```powershell
git clone https://github.com/<your-name>/paper-translate-zh-tex "$env:USERPROFILE\.codex\skills\paper-translate-zh-tex"
```

```powershell
git clone https://github.com/<your-name>/paper-translate-zh-tex "$env:USERPROFILE\.gemini\config\skills\paper-translate-zh-tex"
```

macOS / Linux 把路径换成 `~/.claude/skills/`、`~/.codex/skills/`、`~/.gemini/config/skills/`。

| 工具 | 用户级 skills 目录 |
| --- | --- |
| Claude Code | `~/.claude/skills/` |
| OpenAI Codex | `~/.codex/skills/` |
| Google Antigravity | `~/.gemini/config/skills/` |

装好后新开一个会话，skill 才会被加载。Antigravity 的 skills 目录随版本可能变化，如果没有生效，请查看你本机 Antigravity 实际读取的目录。

## 依赖

**Python 3.9+**，需要 PyMuPDF 和 Pillow：

```powershell
pip install pymupdf pillow
```

**XeLaTeX**（TeX Live、MiKTeX 或 TinyTeX 均可），需要以下宏包：

```powershell
tlmgr install ieeetran xecjk subfig booktabs multirow lettrine hyperref
```

**字体**：模板默认使用 Windows 自带的 Times New Roman、SimSun（宋体）、SimHei（黑体）、KaiTi（楷体）。在 macOS / Linux 上需要把 `templates/main.tex` 里的 `\setmainfont`、`\setCJKmainfont` 换成本机已有的字体，例如 Noto Serif CJK SC 或 Fandol 系列。

如果你希望助手用某个特定的 Python 环境（例如某个 conda 环境），在你的全局说明文件里写明即可（Claude Code 是 `~/.claude/CLAUDE.md`，Codex 是 `~/.codex/AGENTS.md`），skill 会优先使用它。

## 使用

在 Claude Code / Codex / Antigravity 里直接说，例如：

- “把 `paper.pdf` 翻译成中文，保留原格式，用 tex 编译成 PDF 放到桌面”
- “……每个图下面再加一段对图内容的解释，用（）标出，换个颜色”
- “……翻译之后在后面加上给小学生的讲解，以及读完之后可以继续做的研究方向”

## 流程

1. **摸清结构**：`inspect_pdf.py` 把每页渲染成图片、导出文字，并打印图注、图片、矢量图形的坐标。
2. **裁图**：根据坐标写一个 `crops.json`，`crop_figures.py` 把每个子图裁成矢量 PDF，生成一张拼图供检查。作者照片也在这一步导出。
3. **参考文献**：`extract_refs.py` 按行坐标把条目归到 `[N]` 标签下，生成 `refs.tex`。
4. **翻译排版**：从 `templates/main.tex` 起步，按章节分文件写中文 LaTeX。
5. **图表解读**（可选）：在每个图表的 `\caption` 后加 `\figexplain{...}`。
6. **文末附注**（可选）：单栏附录，结构参考 `templates/appendix_example.tex`。
7. **编译检查**：`xelatex` 跑两遍，`check_output.py` 渲染每页拼图并检查日志里的错误和未定义引用。
8. **交付**：复制到桌面。

详细规则（术语统一、哪些内容保留英文、图表解读写什么）见 [`SKILL.md`](SKILL.md)。

## 脚本

脚本处理的是外部下载的 PDF，建议用 `python -I -X utf8` 运行：`-I` 避免从当前目录加载同名模块，`-X utf8` 避免 Windows 控制台的 GBK 编码报错。

| 脚本 | 作用 | 用法 |
| --- | --- | --- |
| `scripts/inspect_pdf.py` | 渲染页面、导出文字、打印图表坐标 | `inspect_pdf.py paper.pdf WORKDIR [--dpi 110]` |
| `scripts/crop_figures.py` | 按坐标裁出矢量子图，导出作者照片，生成检查拼图 | `crop_figures.py paper.pdf crops.json WORKDIR` |
| `scripts/extract_refs.py` | 编号式参考文献 → `thebibliography` | `extract_refs.py paper.pdf 首页 末页 refs.tex --stop "作者简介开头"` |
| `scripts/check_output.py` | 渲染编译结果、统计 LaTeX 错误和未定义引用 | `check_output.py main.pdf main.log OUTDIR` |

`crops.json` 的格式见 `templates/crops_example.json`：

```json
{
  "fig1a": [2, 72, 48, 345, 205],
  "fig2b": [4, 64, 244, 213, 372],
  "photo_pages": [18, 19]
}
```

每项是 `[页码, x0, y0, x1, y1]`，单位为 PDF 点，原点在页面左上角。裁剪框不要包含原图下方的英文子标题。

## 目录结构

```
paper-translate-zh-tex/
├── SKILL.md                    # 给助手看的流程说明
├── README.md
├── scripts/
│   ├── inspect_pdf.py
│   ├── crop_figures.py
│   ├── extract_refs.py
│   └── check_output.py
└── templates/
    ├── main.tex                # IEEE 双栏中文模板（字体、图表解读宏、引用宏）
    ├── appendix_example.tex    # 文末附注示例
    └── crops_example.json
```

## 已知限制

- 目前只在 Windows 11 上，用一篇 IEEE 双栏期刊综述（19 页）完整跑通过。其他期刊版式需要另写模板。
- 图片内部的英文标签无法修改，只能靠图表解读用中文说明。
- `extract_refs.py` 针对 `[N]` 编号式参考文献；作者-年份格式需要改脚本。
- 裁剪坐标由助手根据页面图片和坐标信息判断，复杂排版时可能需要你检查拼图后指出问题。
- 翻译质量取决于所用模型，专业术语建议人工复核。

## 常见问题

- **`Font \@IEEEPARstartsubfont ... not loadable`**：`\IEEEPARstart` 不支持汉字首字，模板已改用 `lettrine`。
- **英文正文字体变成 Latin Modern**：`\setmainfont` 需要加 `[NFSSFamily=ptm]`，模板已加。
- **用 sed 插入 LaTeX 命令后出现 `\Sepackage`**：GNU sed 替换串里的 `\u`、`\l` 会被当成大小写转换。修改 `.tex` 文件请用编辑器或 Python 脚本。
- **参考文献条目错位**：纯文本提取时编号常出现在条目之后，跨栏条目会被拆开；`extract_refs.py` 用行坐标归类来避免这个问题，跑完后看输出的 `missing=[]` 是否为空。

## 版权提示

本仓库只包含流程说明、脚本和模板，不包含论文原文或译文；`templates/appendix_example.tex` 是为一篇综述写的讲解和延伸思路，仅作为附注格式的示例。翻译和分发论文前，请确认你有相应的使用权限（例如开放获取许可，或仅供个人学习使用）。
