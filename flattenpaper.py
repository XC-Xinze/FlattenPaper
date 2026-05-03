#!/usr/bin/env python3
"""PDF Flattening Tool - 将多页 PDF 展平为一个长页面."""

import tkinter as tk
from tkinter import ttk, filedialog, messagebox
import threading
import re

import fitz  # PyMuPDF

# ═══════════════════════════════════════════════════════════════════════════════
# 国际化字符串
# ═══════════════════════════════════════════════════════════════════════════════

STRINGS = {
    "zh": {
        "title": "PDF 展平工具",
        "file": "文件",
        "input_pdf": "输入 PDF:",
        "output": "输出位置:",
        "browse": "选择...",
        "save_as": "保存到...",
        "page_selection": "页面选择",
        "page_range": "页面范围:",
        "range_hint": "如 1-5,7,9-12（留空=全部）",
        "reverse": "反转页面顺序",
        "refresh": "刷新列表",
        "flatten_settings": "展平设置",
        "direction": "方向:",
        "horizontal": "横向（左右排列）",
        "vertical": "纵向（上下排列）",
        "spacing": "页面间距:",
        "divider": "显示页面之间分界线",
        "pt": "pt",
        "margin_settings": "边距设置",
        "final_margin": "展平后整体边距:",
        "top": "上:",
        "bottom": "下:",
        "left": "左:",
        "right": "右:",
        "per_page_margin": "每页独立边距",
        "per_page_hint": "（横向仅左右生效 / 纵向仅上下生效）",
        "per_page_default": "默认:",
        "apply_all": "应用到全部页面",
        "page_label": "第 {} 页",
        "flatten": "展平",
        "ready": "就绪",
        "processing": "处理中...",
        "done": "完成",
        "failed": "失败",
        "done_msg": "展平完成!\n\n已保存至: {}",
        "error": "错误",
        "no_input": "请选择输入 PDF 文件",
        "no_output": "请指定输出文件路径",
        "no_pages": "PDF 没有页面",
        "no_selected": "没有选中任何页面",
        "invalid_range": "无效的页面范围",
        "range_out_of_bounds": "页面范围超出限制 (1-{})",
        "select_pdf": "选择 PDF 文件",
        "all_files": "所有文件",
        "save_flattened": "保存展平后的 PDF",
        "page_count": "共 {} 页",
    },
    "en": {
        "title": "PDF Flatten Tool",
        "file": "File",
        "input_pdf": "Input PDF:",
        "output": "Output:",
        "browse": "Browse...",
        "save_as": "Save As...",
        "page_selection": "Page Selection",
        "page_range": "Page Range:",
        "range_hint": "e.g. 1-5,7,9-12 (empty=all)",
        "reverse": "Reverse page order",
        "refresh": "Refresh List",
        "flatten_settings": "Flatten Settings",
        "direction": "Direction:",
        "horizontal": "Horizontal (side by side)",
        "vertical": "Vertical (top to bottom)",
        "spacing": "Spacing:",
        "divider": "Show divider lines between pages",
        "pt": "pt",
        "margin_settings": "Margin Settings",
        "final_margin": "Page Margin:",
        "top": "Top:",
        "bottom": "Bottom:",
        "left": "Left:",
        "right": "Right:",
        "per_page_margin": "Per-Page Margins",
        "per_page_hint": "(horizontal: L/R only / vertical: T/B only)",
        "per_page_default": "Default:",
        "apply_all": "Apply to All Pages",
        "page_label": "Page {}",
        "flatten": "Flatten",
        "ready": "Ready",
        "processing": "Processing...",
        "done": "Done",
        "failed": "Failed",
        "done_msg": "Flatten complete!\n\nSaved to: {}",
        "error": "Error",
        "no_input": "Please select an input PDF file",
        "no_output": "Please specify an output file path",
        "no_pages": "PDF has no pages",
        "no_selected": "No pages selected",
        "invalid_range": "Invalid page range",
        "range_out_of_bounds": "Page range out of bounds (1-{})",
        "select_pdf": "Select PDF File",
        "all_files": "All Files",
        "save_flattened": "Save Flattened PDF",
        "page_count": "{} page(s)",
    },
}


# ═══════════════════════════════════════════════════════════════════════════════
# 主应用类
# ═══════════════════════════════════════════════════════════════════════════════

class FlattenApp(tk.Tk):
    def __init__(self):
        super().__init__()
        self.lang = "zh"
        self._src_page_count = 0

        # ---- 持久状态（语言切换时保留值） ----
        self.input_var = tk.StringVar()
        self.output_var = tk.StringVar()
        self.range_var = tk.StringVar()
        self.reverse_var = tk.BooleanVar()
        self.direction_var = tk.StringVar(value="horizontal")
        self.spacing_var = tk.StringVar(value="0")
        self.divider_var = tk.BooleanVar()
        self.final_margin_vars = [tk.StringVar(value="0") for _ in range(4)]  # t, b, l, r
        self.per_default_vars = [tk.StringVar(value="0"), tk.StringVar(value="0")]
        # 页面变量将在需要时加载

        self._vcmd = (self.register(self._validate_int), "%P")
        self._setup_style()
        self._create_ui()

    # ═══════════════════════════════════════════════════════════════════════════
    # 工具方法
    # ═══════════════════════════════════════════════════════════════════════════

    def t(self, key, *args):
        s = STRINGS[self.lang].get(key, key)
        if args:
            s = s.format(*args)
        return s

    def _validate_int(self, value):
        return value == "" or re.fullmatch(r"\d*", value) is not None

    def _get_int(self, var, default=0):
        s = var.get().strip()
        return int(s) if s else default

    # ═══════════════════════════════════════════════════════════════════════════
    # 样式
    # ═══════════════════════════════════════════════════════════════════════════

    def _setup_style(self):
        style = ttk.Style()
        available = style.theme_names()
        if "clam" in available:
            style.theme_use("clam")
        elif "alt" in available:
            style.theme_use("alt")

        default_font = ("Helvetica", 11)
        bold_font = ("Helvetica", 11, "bold")

        style.configure(".", font=default_font)
        style.configure("Heading.TLabel", font=("Helvetica", 14, "bold"))
        style.configure("Bold.TLabel", font=bold_font)
        style.configure("Hint.TLabel", foreground="#888888")
        style.configure("TLabelframe.Label", font=bold_font, foreground="#333333")
        style.configure("TButton", padding=4)
        style.configure("Small.TButton", padding=2)
        style.configure("Lang.TButton", font=("Helvetica", 10), padding=2)
        style.configure("ActiveLang.TButton", font=("Helvetica", 10, "bold"), padding=2)

    # ═══════════════════════════════════════════════════════════════════════════
    # UI 构建
    # ═══════════════════════════════════════════════════════════════════════════

    def _create_ui(self):
        for w in self.winfo_children():
            w.destroy()

        self.title(self.t("title"))
        self.minsize(660, 680)
        self.geometry("660x720")

        self._build_top_bar().pack(fill="x", padx=14, pady=(12, 6))
        self._build_file_section().pack(fill="x", padx=14, pady=4)
        self._build_page_section().pack(fill="x", padx=14, pady=4)
        self._build_flatten_section().pack(fill="x", padx=14, pady=4)
        self._build_margin_section().pack(fill="x", padx=14, pady=4)
        self._build_per_page_section().pack(fill="both", padx=14, pady=4, expand=True)
        self._build_action_bar().pack(fill="x", padx=14, pady=(6, 12))

        # 刷新页面列表（需要 UI 已构建）
        self._populate_page_list()

    # ═══════════════════════════════════════════════════════════════════════════
    # 顶部栏
    # ═══════════════════════════════════════════════════════════════════════════

    def _build_top_bar(self):
        frame = ttk.Frame(self)
        ttk.Label(frame, text=self.t("title"), style="Heading.TLabel").pack(side="left")

        lang_frame = ttk.Frame(frame)
        lang_frame.pack(side="right")
        zh_style = "ActiveLang.TButton" if self.lang == "zh" else "Lang.TButton"
        en_style = "ActiveLang.TButton" if self.lang == "en" else "Lang.TButton"
        ttk.Button(lang_frame, text="中文", style=zh_style, width=4,
                   command=lambda: self._switch_lang("zh")).pack(side="left", padx=1)
        ttk.Button(lang_frame, text="EN", style=en_style, width=4,
                   command=lambda: self._switch_lang("en")).pack(side="left", padx=1)
        return frame

    # ═══════════════════════════════════════════════════════════════════════════
    # 文件选择
    # ═══════════════════════════════════════════════════════════════════════════

    def _build_file_section(self):
        frame = ttk.LabelFrame(self, text=self.t("file"), padding=10)
        ttk.Label(frame, text=self.t("input_pdf")).grid(row=0, column=0, sticky="e", pady=4)
        ttk.Entry(frame, textvariable=self.input_var, width=38).grid(
            row=0, column=1, padx=(6, 6), pady=4, sticky="ew")
        ttk.Button(frame, text=self.t("browse"), command=self._select_input).grid(row=0, column=2, pady=4)

        ttk.Label(frame, text=self.t("output")).grid(row=1, column=0, sticky="e", pady=4)
        ttk.Entry(frame, textvariable=self.output_var, width=38).grid(
            row=1, column=1, padx=(6, 6), pady=4, sticky="ew")
        ttk.Button(frame, text=self.t("save_as"), command=self._select_output).grid(row=1, column=2, pady=4)

        frame.columnconfigure(1, weight=1)
        return frame

    # ═══════════════════════════════════════════════════════════════════════════
    # 页面选择
    # ═══════════════════════════════════════════════════════════════════════════

    def _build_page_section(self):
        frame = ttk.LabelFrame(self, text=self.t("page_selection"), padding=10)

        ttk.Label(frame, text=self.t("page_range")).grid(row=0, column=0, sticky="e", pady=4)
        ttk.Entry(frame, textvariable=self.range_var, width=26).grid(
            row=0, column=1, padx=(6, 6), pady=4, sticky="w")
        ttk.Label(frame, text=self.t("range_hint"), style="Hint.TLabel").grid(
            row=0, column=2, columnspan=2, pady=4, sticky="w")

        self.page_count_label = ttk.Label(frame, text="", style="Hint.TLabel")
        self.page_count_label.grid(row=0, column=4, padx=10, pady=4, sticky="w")

        ttk.Checkbutton(frame, text=self.t("reverse"), variable=self.reverse_var).grid(
            row=1, column=1, sticky="w", padx=6, pady=2)
        ttk.Button(frame, text=self.t("refresh"), command=self._populate_page_list,
                   style="Small.TButton").grid(row=1, column=2, sticky="w", padx=6, pady=2)

        frame.columnconfigure(4, weight=1)
        return frame

    # ═══════════════════════════════════════════════════════════════════════════
    # 展平设置
    # ═══════════════════════════════════════════════════════════════════════════

    def _build_flatten_section(self):
        frame = ttk.LabelFrame(self, text=self.t("flatten_settings"), padding=10)

        ttk.Label(frame, text=self.t("direction")).grid(row=0, column=0, sticky="e", pady=4)
        ttk.Radiobutton(frame, text=self.t("horizontal"), variable=self.direction_var,
                        value="horizontal", command=self._on_direction_changed).grid(
            row=0, column=1, sticky="w", padx=6, pady=2)
        ttk.Radiobutton(frame, text=self.t("vertical"), variable=self.direction_var,
                        value="vertical", command=self._on_direction_changed).grid(
            row=0, column=2, sticky="w", padx=6, pady=2)

        ttk.Label(frame, text=self.t("spacing")).grid(row=1, column=0, sticky="e", pady=4)
        ttk.Entry(frame, textvariable=self.spacing_var, width=7,
                  validate="key", validatecommand=self._vcmd).grid(row=1, column=1, sticky="w", padx=6, pady=4)
        ttk.Label(frame, text=self.t("pt"), style="Hint.TLabel").grid(row=1, column=1, sticky="e", padx=(0, 8))

        ttk.Checkbutton(frame, text=self.t("divider"), variable=self.divider_var).grid(
            row=2, column=1, columnspan=2, sticky="w", padx=6, pady=2)

        frame.columnconfigure(3, weight=1)
        return frame

    # ═══════════════════════════════════════════════════════════════════════════
    # 整体边距
    # ═══════════════════════════════════════════════════════════════════════════

    def _build_margin_section(self):
        frame = ttk.LabelFrame(self, text=self.t("margin_settings"), padding=10)

        ttk.Label(frame, text=self.t("final_margin"), style="Bold.TLabel").grid(
            row=0, column=0, columnspan=8, sticky="w", pady=(0, 4))

        labels = [self.t("top"), self.t("bottom"), self.t("left"), self.t("right")]
        for i, label in enumerate(labels):
            col = i * 2
            ttk.Label(frame, text=label).grid(row=1, column=col, sticky="e", padx=(0, 3), pady=2)
            ttk.Entry(frame, textvariable=self.final_margin_vars[i], width=6,
                      validate="key", validatecommand=self._vcmd).grid(
                row=1, column=col + 1, sticky="w", pady=2)
            ttk.Label(frame, text=self.t("pt"), style="Hint.TLabel").grid(
                row=1, column=col + 1, sticky="e", padx=(0, 12))

        frame.columnconfigure(7, weight=1)
        return frame

    # ═══════════════════════════════════════════════════════════════════════════
    # 每页独立边距（可滚动）
    # ═══════════════════════════════════════════════════════════════════════════

    def _build_per_page_section(self):
        frame = ttk.LabelFrame(self, text=self.t("per_page_margin"), padding=10)

        # 提示文字
        hint_row = ttk.Frame(frame)
        hint_row.pack(fill="x")
        ttk.Label(hint_row, text=self.t("per_page_hint"), style="Hint.TLabel").pack(side="left")

        # 默认值行
        default_row = ttk.Frame(frame)
        default_row.pack(fill="x", pady=(4, 4))
        ttk.Label(default_row, text=self.t("per_page_default"), style="Bold.TLabel").pack(
            side="left", padx=(0, 4))

        self.per_label_1 = ttk.Label(default_row, text="", width=3)
        self.per_label_1.pack(side="left", padx=(0, 2))
        self.per_entry_1 = ttk.Entry(default_row, textvariable=self.per_default_vars[0],
                                     width=6, validate="key", validatecommand=self._vcmd)
        self.per_entry_1.pack(side="left")
        ttk.Label(default_row, text=self.t("pt"), style="Hint.TLabel").pack(side="left", padx=(2, 14))

        self.per_label_2 = ttk.Label(default_row, text="", width=3)
        self.per_label_2.pack(side="left", padx=(0, 2))
        self.per_entry_2 = ttk.Entry(default_row, textvariable=self.per_default_vars[1],
                                     width=6, validate="key", validatecommand=self._vcmd)
        self.per_entry_2.pack(side="left")
        ttk.Label(default_row, text=self.t("pt"), style="Hint.TLabel").pack(side="left", padx=(2, 14))

        ttk.Button(default_row, text=self.t("apply_all"), command=self._apply_all_margins).pack(side="left")
        self._update_per_margin_labels()

        # 分隔线
        ttk.Separator(frame, orient="horizontal").pack(fill="x", pady=(4, 4))

        # 可滚动画布
        list_frame = ttk.Frame(frame)
        list_frame.pack(fill="both", expand=True)

        self.per_canvas = tk.Canvas(list_frame, highlightthickness=0, height=120)
        self.per_scrollbar = ttk.Scrollbar(list_frame, orient="vertical", command=self.per_canvas.yview)

        self.per_inner = ttk.Frame(self.per_canvas)
        self.per_inner_id = self.per_canvas.create_window(
            (0, 0), window=self.per_inner, anchor="nw", tags=("inner",))

        self.per_canvas.configure(yscrollcommand=self.per_scrollbar.set)
        self.per_canvas.pack(side="left", fill="both", expand=True)
        self.per_scrollbar.pack(side="right", fill="y")

        self.per_inner.bind("<Configure>", lambda e: self.per_canvas.configure(
            scrollregion=self.per_canvas.bbox("all")))
        self.per_canvas.bind("<Configure>", lambda e: self.per_canvas.itemconfig(
            self.per_inner_id, width=e.width))

        # 鼠标滚轮
        def _bind_wheel(event):
            self.per_canvas.bind_all("<MouseWheel>",
                                     lambda e: self.per_canvas.yview_scroll(-1 * (e.delta // 120), "units"))
        def _unbind_wheel(event):
            self.per_canvas.unbind_all("<MouseWheel>")
        self.per_canvas.bind("<Enter>", _bind_wheel)
        self.per_canvas.bind("<Leave>", _unbind_wheel)

        return frame

    def _update_per_margin_labels(self):
        """根据方向更新每页边距标签文本。"""
        is_h = self.direction_var.get() == "horizontal"
        self.per_label_1.config(text=self.t("left") if is_h else self.t("top"))
        self.per_label_2.config(text=self.t("right") if is_h else self.t("bottom"))

    def _render_thumbnail(self, src, page_idx, max_width=120):
        """将 PDF 页面渲染为 tkinter PhotoImage 缩略图。"""
        page = src[page_idx]
        rect = page.rect
        scale = max_width / rect.width
        mat = fitz.Matrix(scale, scale)
        pix = page.get_pixmap(matrix=mat)
        return tk.PhotoImage(data=pix.tobytes("png"))

    # ═══════════════════════════════════════════════════════════════════════════
    # 操作栏
    # ═══════════════════════════════════════════════════════════════════════════

    def _build_action_bar(self):
        frame = ttk.Frame(self, padding=6)
        self.go_btn = ttk.Button(frame, text=self.t("flatten"), command=self._start_flatten)
        self.go_btn.pack(side="left", padx=(0, 10))
        self.progress = ttk.Progressbar(frame, mode="indeterminate", length=300)
        self.progress.pack(side="left", padx=6, fill="x", expand=True)
        self.status_var = tk.StringVar(value=self.t("ready"))
        ttk.Label(frame, textvariable=self.status_var, style="Hint.TLabel").pack(side="right", padx=6)
        return frame

    # ═══════════════════════════════════════════════════════════════════════════
    # 语言切换
    # ═══════════════════════════════════════════════════════════════════════════

    def _switch_lang(self, lang):
        if self.lang == lang:
            return
        self.lang = lang

        # 读取当前页面边距值（将在重建后恢复）
        saved_per_page = []
        if hasattr(self, "per_page_rows"):
            for row in self.per_page_rows:
                saved_per_page.append((row["page_idx"], row["var1"].get(), row["var2"].get()))

        # 重建整个 UI
        self._create_ui()

        # 恢复页面边距值
        if saved_per_page and hasattr(self, "per_page_rows"):
            for ri, (pidx, v1, v2) in zip(self.per_page_rows, saved_per_page):
                if ri["page_idx"] == pidx:
                    ri["var1"].set(v1)
                    ri["var2"].set(v2)

    # ═══════════════════════════════════════════════════════════════════════════
    # 文件选择
    # ═══════════════════════════════════════════════════════════════════════════

    def _select_input(self):
        path = filedialog.askopenfilename(
            title=self.t("select_pdf"),
            filetypes=[("PDF files", "*.pdf"), (self.t("all_files"), "*.*")],
        )
        if not path:
            return
        self.input_var.set(path)
        if not self.output_var.get():
            self.output_var.set(path.replace(".pdf", "_flattened.pdf"))
        try:
            doc = fitz.open(path)
            self._src_page_count = len(doc)
            doc.close()
            self.page_count_label.config(text=self.t("page_count", self._src_page_count))
        except Exception:
            self._src_page_count = 0
            self.page_count_label.config(text="")
        self._populate_page_list()

    def _select_output(self):
        path = filedialog.asksaveasfilename(
            title=self.t("save_flattened"),
            defaultextension=".pdf",
            filetypes=[("PDF files", "*.pdf")],
        )
        if path:
            self.output_var.set(path)

    # ═══════════════════════════════════════════════════════════════════════════
    # 页面列表管理
    # ═══════════════════════════════════════════════════════════════════════════

    def _on_direction_changed(self):
        self._update_per_margin_labels()
        self._populate_page_list()

    def _get_selected_indices(self):
        text = self.range_var.get().strip()
        total = self._src_page_count
        if total == 0:
            return []
        if not text:
            indices = list(range(total))
        else:
            indices = self._parse_pages(text, total)
        if self.reverse_var.get():
            indices = list(reversed(indices))
        return indices

    def _populate_page_list(self):
        """清除并重建每页边距列表（含缩略图预览）。"""
        # 清除旧行
        if hasattr(self, "per_page_rows"):
            for row in self.per_page_rows:
                row["frame"].destroy()
        self.per_page_rows = []

        # 释放旧缩略图引用
        if hasattr(self, "_thumbnail_refs"):
            self._thumbnail_refs.clear()
        self._thumbnail_refs = []

        indices = self._get_selected_indices()
        is_h = self.direction_var.get() == "horizontal"
        src_path = self.input_var.get().strip()

        # 打开源 PDF 渲染缩略图
        src = None
        if src_path:
            try:
                src = fitz.open(src_path)
            except Exception:
                pass

        for i, page_idx in enumerate(indices):
            row_frame = ttk.Frame(self.per_inner)
            row_frame.pack(fill="x", pady=2, padx=4)

            # 缩略图
            if src and page_idx < len(src):
                try:
                    thumb = self._render_thumbnail(src, page_idx, max_width=120)
                    self._thumbnail_refs.append(thumb)
                    thumb_label = ttk.Label(row_frame, image=thumb)
                    thumb_label.pack(side="left", padx=(0, 10))
                except Exception:
                    pass

            # 页码 + 边距控件
            controls = ttk.Frame(row_frame)
            controls.pack(side="left")

            label1 = self.t("left") if is_h else self.t("top")
            label2 = self.t("right") if is_h else self.t("bottom")

            ttk.Label(controls, text=self.t("page_label", page_idx + 1), width=10).pack(
                side="left", padx=(0, 8))
            ttk.Label(controls, text=label1, width=3).pack(side="left")
            var1 = tk.StringVar(value=self.per_default_vars[0].get())
            e1 = ttk.Entry(controls, textvariable=var1, width=6,
                           validate="key", validatecommand=self._vcmd)
            e1.pack(side="left", padx=(2, 2))
            ttk.Label(controls, text=self.t("pt"), style="Hint.TLabel").pack(
                side="left", padx=(0, 14))
            ttk.Label(controls, text=label2, width=3).pack(side="left")
            var2 = tk.StringVar(value=self.per_default_vars[1].get())
            e2 = ttk.Entry(controls, textvariable=var2, width=6,
                           validate="key", validatecommand=self._vcmd)
            e2.pack(side="left", padx=(2, 2))
            ttk.Label(controls, text=self.t("pt"), style="Hint.TLabel").pack(side="left")

            self.per_page_rows.append({
                "frame": row_frame,
                "page_idx": page_idx,
                "var1": var1,
                "var2": var2,
            })

        if src:
            src.close()

    def _apply_all_margins(self):
        v1 = self.per_default_vars[0].get()
        v2 = self.per_default_vars[1].get()
        for row in self.per_page_rows:
            row["var1"].set(v1)
            row["var2"].set(v2)

    # ═══════════════════════════════════════════════════════════════════════════
    # 解析页面范围
    # ═══════════════════════════════════════════════════════════════════════════

    def _parse_pages(self, text, total):
        pages = []
        for part in text.split(","):
            part = part.strip()
            if not part:
                continue
            m = re.fullmatch(r"(\d+)(?:-(\d+))?", part)
            if not m:
                raise ValueError(self.t("invalid_range"))
            start = int(m.group(1))
            end = int(m.group(2)) if m.group(2) else start
            if start < 1 or end > total or start > end:
                raise ValueError(self.t("range_out_of_bounds", total))
            pages.extend(range(start - 1, end))
        # 去重保持顺序
        seen = set()
        result = []
        for p in pages:
            if p not in seen:
                seen.add(p)
                result.append(p)
        return result

    # ═══════════════════════════════════════════════════════════════════════════
    # 展平核心逻辑
    # ═══════════════════════════════════════════════════════════════════════════

    def _flatten(self):
        input_path = self.input_var.get().strip()
        output_path = self.output_var.get().strip()
        if not input_path:
            raise ValueError(self.t("no_input"))
        if not output_path:
            raise ValueError(self.t("no_output"))

        is_h = self.direction_var.get() == "horizontal"
        spacing = self._get_int(self.spacing_var)
        show_divider = self.divider_var.get()

        # 整体边距: top, bottom, left, right
        ft_m = self._get_int(self.final_margin_vars[0])
        fb_m = self._get_int(self.final_margin_vars[1])
        fl_m = self._get_int(self.final_margin_vars[2])
        fr_m = self._get_int(self.final_margin_vars[3])

        # 打开源 PDF
        src = fitz.open(input_path)
        total = len(src)
        if total == 0:
            src.close()
            raise ValueError(self.t("no_pages"))

        indices = self._get_selected_indices()
        if not indices:
            src.close()
            raise ValueError(self.t("no_selected"))

        n = len(indices)

        # 默认每页边距
        dv1 = int(self.per_default_vars[0].get() or 0)
        dv2 = int(self.per_default_vars[1].get() or 0)
        if is_h:
            default_pm = (0, 0, dv1, dv2)  # top, bottom, left, right
        else:
            default_pm = (dv1, dv2, 0, 0)

        # 每页边距字典
        per_m = {}
        if hasattr(self, "per_page_rows"):
            for row in self.per_page_rows:
                pidx = row["page_idx"]
                v1 = int(row["var1"].get() or 0)
                v2 = int(row["var2"].get() or 0)
                if is_h:
                    per_m[pidx] = (0, 0, v1, v2)
                else:
                    per_m[pidx] = (v1, v2, 0, 0)

        # 计算每页有效尺寸
        page_sizes = []   # (w, h) - 含边距
        page_offsets = []  # (ox, oy) - 内容边距偏移
        for idx in indices:
            pm = per_m.get(idx, default_pm)
            pt_m, pb_m, pl_m, pr_m = pm
            rect = src[idx].rect
            pw = rect.width + pl_m + pr_m
            ph = rect.height + pt_m + pb_m
            page_sizes.append((pw, ph))
            page_offsets.append((pl_m, pt_m))

        # 计算画布尺寸（不含整体边距）
        if is_h:
            content_w = sum(pw for pw, _ in page_sizes) + spacing * (n - 1)
            content_h = max(ph for _, ph in page_sizes)
        else:
            content_w = max(pw for pw, _ in page_sizes)
            content_h = sum(ph for _, ph in page_sizes) + spacing * (n - 1)

        final_w = content_w + fl_m + fr_m
        final_h = content_h + ft_m + fb_m

        # 创建输出
        out = fitz.open()
        out_page = out.new_page(-1, width=final_w, height=final_h)

        # 逐页放置并记录位置
        page_rects = []  # 每页在最终画布上的分配区域
        if is_h:
            x = fl_m
            for i in range(n):
                pw, ph = page_sizes[i]
                y = ft_m + (content_h - ph) / 2.0
                page_rects.append(fitz.Rect(x, y, x + pw, y + ph))
                x += pw + spacing
        else:
            y = ft_m
            for i in range(n):
                pw, ph = page_sizes[i]
                x = fl_m + (content_w - pw) / 2.0
                page_rects.append(fitz.Rect(x, y, x + pw, y + ph))
                y += ph + spacing

        # 放置源页面内容
        for i, idx in enumerate(indices):
            alloc = page_rects[i]
            ox, oy = page_offsets[i]
            src_rect = src[idx].rect
            dest = fitz.Rect(
                alloc.x0 + ox, alloc.y0 + oy,
                alloc.x0 + ox + src_rect.width, alloc.y0 + oy + src_rect.height,
            )
            out_page.show_pdf_page(dest, src, idx)

        # 绘制分界线
        if show_divider and n > 1:
            divider_color = (0.4, 0.4, 0.4)
            for i in range(n - 1):
                r1 = page_rects[i]
                r2 = page_rects[i + 1]
                if is_h:
                    mid_x = (r1.x1 + r2.x0) / 2.0
                    out_page.draw_line(
                        fitz.Point(mid_x, r1.y0),
                        fitz.Point(mid_x, r1.y1),
                        color=divider_color, width=1.0,
                    )
                else:
                    mid_y = (r1.y1 + r2.y0) / 2.0
                    out_page.draw_line(
                        fitz.Point(r1.x0, mid_y),
                        fitz.Point(r1.x1, mid_y),
                        color=divider_color, width=1.0,
                    )

        out.save(output_path)
        out.close()
        src.close()

    # ═══════════════════════════════════════════════════════════════════════════
    # 线程调度
    # ═══════════════════════════════════════════════════════════════════════════

    def _start_flatten(self):
        self.go_btn.config(state="disabled")
        self.progress.start()
        self.status_var.set(self.t("processing"))
        threading.Thread(target=self._run_flatten, daemon=True).start()

    def _run_flatten(self):
        try:
            self._flatten()
            self.after(0, self._on_done, None)
        except Exception as e:
            self.after(0, self._on_done, str(e))

    def _on_done(self, error):
        self.progress.stop()
        self.go_btn.config(state="normal")
        if error:
            self.status_var.set(self.t("failed"))
            messagebox.showerror(self.t("error"), str(error))
        else:
            self.status_var.set(self.t("done"))
            messagebox.showinfo(self.t("done"), self.t("done_msg", self.output_var.get()))


# ═══════════════════════════════════════════════════════════════════════════════

if __name__ == "__main__":
    app = FlattenApp()
    app.mainloop()
