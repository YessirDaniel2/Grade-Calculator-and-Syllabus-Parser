import ctypes
from pathlib import Path
import sys
import tkinter as tk
from tkinter import filedialog, messagebox, ttk

from calculator import gpa_calculator, grade_calculator
from parser import syllabus_opener
from theme import DARK_PALETTE, apply_dark_theme

MAX_COURSES = 15


def enable_windows_dpi() -> None:
    if sys.platform != "win32":
        return
    try:
        ctypes.windll.user32.SetProcessDpiAwarenessContext(ctypes.c_void_p(-4))
    except Exception:
        try:
            ctypes.windll.shcore.SetProcessDpiAwareness(2)
        except Exception:
            try:
                ctypes.windll.user32.SetProcessDPIAware()
            except Exception:
                pass


def format_weight(weight) -> str:
    if weight is None or weight == "":
        return "—"
    try:
        num = float(weight)
        pct = num * 100 if 0 <= num <= 1 else num
        return f"{pct:.1f}%"
    except (TypeError, ValueError):
        return str(weight)


def format_grade(grade) -> str:
    if grade is None or grade == "":
        return "Pending"
    try:
        return f"{float(grade):.1f}%"
    except (TypeError, ValueError):
        return str(grade)


class GradeTrackerApp:
    def __init__(self, root: tk.Tk):
        self.root = root
        self.root.title("Course Grade & GPA Tracker")
        self.root.geometry("860x560")
        self.root.minsize(720, 460)

        self.palette = DARK_PALETTE
        apply_dark_theme(self.root, self.palette)
        self._build_layout()

        self.course_trees: dict[str, ttk.Treeview] = {}
        self.course_stats: dict[str, dict[str, ttk.Label]] = {}

    def _build_layout(self) -> None:
        root_pad = ttk.Frame(self.root, style="App.TFrame", padding=20)
        root_pad.pack(fill="both", expand=True)

        top_bar = ttk.Frame(root_pad, style="App.TFrame")
        top_bar.pack(fill="x", pady=(0, 14))

        title_col = ttk.Frame(top_bar, style="App.TFrame")
        title_col.pack(side="left", anchor="w")

        ttk.Label(
            title_col, text="Course Grade & GPA Tracker", style="Title.TLabel"
        ).pack(anchor="w")
        self.status_label = ttk.Label(
            title_col,
            text="No syllabus selected yet — load a PDF to begin",
            style="Subtitle.TLabel",
        )
        self.status_label.pack(anchor="w", pady=(2, 0))

        self.browse_button = ttk.Button(
            top_bar,
            text="+ Import Syllabus PDF",
            command=self.pick_pdf,
            style="Primary.TButton",
        )
        self.browse_button.pack(side="right", anchor="center")

        self.notebook = ttk.Notebook(root_pad)
        self.notebook.pack(fill="both", expand=True)

    def _make_stat_card(
        self, parent: ttk.Frame, title: str, initial_value: str, accent: bool = False
    ) -> ttk.Label:
        card = ttk.Frame(parent, style="Card.TFrame", padding=(14, 10))
        card.pack(side="left", fill="x", expand=True, padx=(0, 10))

        ttk.Label(card, text=title.upper(), style="CardLabel.TLabel").pack(anchor="w")
        value_style = "AccentCardValue.TLabel" if accent else "CardValue.TLabel"
        val_label = ttk.Label(card, text=initial_value, style=value_style)
        val_label.pack(anchor="w", pady=(2, 0))
        return val_label

    def _create_course_tab(self, course_name: str) -> ttk.Treeview:
        tab_frame = ttk.Frame(self.notebook, style="App.TFrame", padding=(6, 12, 6, 4))
        self.notebook.add(tab_frame, text=f"  {course_name}  ")

        cards_row = ttk.Frame(tab_frame, style="App.TFrame")
        cards_row.pack(fill="x", pady=(0, 12))

        assignments_lbl = self._make_stat_card(cards_row, "Assignments", "0")
        weight_lbl = self._make_stat_card(cards_row, "Total Weight", "0.0%", accent=True)
        cards_row.winfo_children()[-1].pack_configure(padx=(0, 0))

        table_shell = ttk.Frame(tab_frame, style="Card.TFrame", padding=2)
        table_shell.pack(fill="both", expand=True)

        columns = ("assignment", "weight", "grade")
        tree = ttk.Treeview(
            table_shell,
            columns=columns,
            show="headings",
            style="Modern.Treeview",
        )
        tree.heading("assignment", text="Assignment", anchor="w")
        tree.heading("weight", text="Weight", anchor="center")
        tree.heading("grade", text="Grade", anchor="center")

        tree.column("assignment", width=470, anchor="w")
        tree.column("weight", width=120, anchor="center", stretch=False)
        tree.column("grade", width=120, anchor="center", stretch=False)

        tree.tag_configure("even", background=self.palette["row_even"])
        tree.tag_configure("odd", background=self.palette["row_odd"])

        scrollbar = ttk.Scrollbar(
            table_shell,
            orient="vertical",
            command=tree.yview,
            style="Modern.Vertical.TScrollbar",
        )
        tree.configure(yscrollcommand=scrollbar.set)

        tree.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")

        self.course_stats[course_name] = {
            "count": assignments_lbl,
            "weight": weight_lbl,
        }

        self.notebook.select(tab_frame)
        return tree

    def populate_course_tab(self, course_name: str, assignments: dict) -> None:
        if course_name in self.course_trees:
            tree = self.course_trees[course_name]
            self.notebook.select(tree.master.master)
        else:
            if len(self.course_trees) >= MAX_COURSES:
                messagebox.showwarning(
                    f"Too many courses. Limit is {MAX_COURSES}",
                    "Please delete courses or start a new semester.",
                )
                return
            tree = self._create_course_tab(course_name)
            self.course_trees[course_name] = tree

        for row_id in tree.get_children():
            tree.delete(row_id)

        total_weight_pct = 0.0
        for idx, (name, info) in enumerate(assignments.items()):
            raw_weight = info.get("weight") if isinstance(info, dict) else None
            raw_grade = info.get("grade") if isinstance(info, dict) else None

            if raw_weight is not None:
                try:
                    w_num = float(raw_weight)
                    total_weight_pct += w_num * 100 if 0 <= w_num <= 1 else w_num
                except (TypeError, ValueError):
                    pass

            tag = "even" if idx % 2 == 0 else "odd"
            tree.insert(
                "",
                "end",
                values=(name, format_weight(raw_weight), format_grade(raw_grade)),
                tags=(tag,),
            )

        stats = self.course_stats.get(course_name)
        if stats:
            stats["count"].config(text=str(len(assignments)))
            stats["weight"].config(text=f"{total_weight_pct:.1f}%")

    def pick_pdf(self) -> None:
        file_path = filedialog.askopenfilename(
            title="Select a Syllabus PDF",
            filetypes=[("PDF files", "*.pdf"), ("All files", "*.*")],
        )
        if not file_path:
            return

        self.status_label.config(text=f"Selected: {Path(file_path).name}")

        try:
            parsed = syllabus_opener(file_path)
        except Exception as exc:
            messagebox.showerror("Parse Error", f"Could not read syllabus:\n{exc}")
            return

        if not parsed:
            self.status_label.config(text="No course data found in PDF.")
            return

        course_name, course_data = next(iter(parsed.items()))
        assignments = (
            course_data.get("assignments", {}) if isinstance(course_data, dict) else {}
        )
        count = len(assignments)
        self.status_label.config(
            text=f"Loaded {course_name} ({count} assignments) from {Path(file_path).name}"
        )
        self.populate_course_tab(course_name, assignments)


if __name__ == "__main__":
    enable_windows_dpi()
    root = tk.Tk()
    app = GradeTrackerApp(root)
    root.mainloop()