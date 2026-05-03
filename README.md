# FlattenPaper / PDF 展平工具

将多页 PDF 的所有页面并列排列成一个长页面，支持可视化预览和每页独立边距调整。

Arrange all pages of a multi-page PDF side by side into a single long page, with visual preview and per-page margin control.

## 功能 / Features

- **横向 / 纵向展平** — 页面可左右排列或上下排列 / Horizontal (side by side) or vertical (top to bottom) layout
- **页面选择** — 支持范围语法如 `1-5,7,9-12`，可反转顺序 / Page range selection with reverse order
- **缩略图预览** — 每页显示缩略图，直观看到页面内容 / Thumbnail preview for each page
- **每页独立边距** — 每页单独设置边距，或一键应用到全部 / Per-page margin adjustment with "apply to all"
- **整体边距** — 展平后最终页面四周加白边 / Global margin around the final page
- **分界线** — 可选在页面之间绘制分隔线 / Optional divider lines between pages
- **中英文切换** — 右上角一键切换 / One-click language toggle (中文 / English)
- **跨平台** — Windows / macOS / Linux

## 安装 / Install

```bash
# 创建 conda 环境 / Create conda environment
conda create -n py312 python=3.12
conda activate py312

# 安装依赖 / Install dependencies
pip install PyMuPDF
```

> tkinter 为 Python 内置库，无需额外安装。 / tkinter is built into Python.

## 使用 / Usage

```bash
python flattenpaper.py
```

| 步骤 Step | 操作 Action |
|---|---|
| 1 | 点击「选择...」打开 PDF / Click "Browse..." to open a PDF |
| 2 | 设置展平方向、间距、边距 / Set direction, spacing, margins |
| 3 | 在预览区查看缩略图，调整每页边距 / Preview thumbnails, tweak per-page margins |
| 4 | 点击「展平」生成输出 / Click "Flatten" to generate output |

## 截图 / Screenshot

```
┌──────────────────────────────────────────────────┐
│  PDF 展平工具                      [中文] [EN]  │
├──────────────────────────────────────────────────┤
│  📂 文件                                        │
│  输入 PDF: [____________] [选择...]              │
│  输出位置: [____________] [保存到...]            │
├──────────────────────────────────────────────────┤
│  📄 页面选择                                    │
│  页面范围: [________]  如 1-5,7,9-12            │
│  ☐ 反转页面顺序      [刷新列表]                 │
├──────────────────────────────────────────────────┤
│  ⚙ 展平设置                                    │
│  方向:  ○ 横向  ○ 纵向                          │
│  页面间距: [___] pt                             │
│  ☐ 显示页面之间分界线                           │
├──────────────────────────────────────────────────┤
│  📏 边距设置                                    │
│  整体边距: 上:[_] 下:[_] 左:[_] 右:[_] pt      │
├──────────────────────────────────────────────────┤
│  📋 每页独立边距                                │
│  默认: 左:[_] 右:[_] pt  [应用到全部页面]       │
│  ┌────────────────────────────────────────┐     │
│  │ [缩略图] 第1页 左:[_] 右:[_] pt        │     │
│  │ [缩略图] 第2页 左:[_] 右:[_] pt        │     │
│  │ [缩略图] 第3页 左:[_] 右:[_] pt        │     │
│  └────────────────────────────────────────┘     │
├──────────────────────────────────────────────────┤
│  [展平]  ████████░░░░  就绪                     │
└──────────────────────────────────────────────────┘
```

## 依赖 / Dependencies

- Python >= 3.9
- [PyMuPDF](https://pymupdf.io/) >= 1.24.0
- tkinter（Python 内置 / built-in）
