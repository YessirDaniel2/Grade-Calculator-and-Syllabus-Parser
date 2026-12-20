from tkinter import messagebox, ttk

from calculator import gpa_calculator, grade_calculator
from parser import syllabus_opener

from pathlib import Path
import tkinter as tk
from tkinter import filedialog

MAX_COURSES = 15

class GradeTrackerApp:
    def __init__(self, root: tk.Tk):
        self.root = root
        self.root.title("Course Grade & GPA Tracker")
        self.root.geometry("500x300")

        self.status_label = tk.Label(self.root, text="No syllabus selected yet")
        self.status_label.pack(pady=(20, 8))

        self.browse_button = tk.Button(
            self.root, text="Browse Syllabus PDF", command=self.pick_pdf
        )
        self.browse_button.pack(pady=(0, 15))

        self.notebook = ttk.Notebook(self.root)
        self.notebook.pack(padx=20, pady=(0, 16), fill="both", expand=True)
        self.course_trees: dict[str, ttk.Treeview] = {}

    def populate_course_tab(self, course_name: str, assignments: dict) -> None:
        if course_name in self.course_trees:
            assignments_tree = self.course_trees[course_name]
            tab_frame = assignments_tree.master
            self.notebook.select(tab_frame)
        else:
            if len(self.course_trees) >= MAX_COURSES:
                messagebox.showwarning(f"Too many courses. Limit is {MAX_COURSES}",
                "Please delete courses or start a new semester.")
                return
            assignments_tree = self.create_course_tab(course_name)
            self.course_trees[course_name] = assignments_tree
        for row in assignments_tree.get_children():
            row = assignments_tree.delete(row)
        for name, info in assignments.items():
            weight = info.get("weight", "") if isinstance(info, dict) else ""
            assignments_tree.insert("", "end", values=(name, weight))

    def pick_pdf(self):
        file_path = filedialog.askopenfilename(
            title="Select a Syllabus PDF",
            filetypes=[("PDF files", "*.pdf"), ("All files", "*.*")],
        )
        if not file_path:
            return
        self.status_label.config(text=f"Selected: {Path(file_path).name}")
        try:
            parsed = syllabus_opener(file_path)
            print("PARSED:", parsed)
        except Exception as exc:
            messagebox.showerror("Parse Error", f"Could not read syllabus:\n{exc}")
            return
        if not parsed:
            self.status_label.config(text="No course data found in PDF.")
            return
        course_name, course_data = next(iter(parsed.items()))
        assignments = course_data.get("assignments", {})
        self.status_label.config(text=f"Parsed {course_name}: found {len(assignments)} assignments")
        self.populate_course_tab(course_name, assignments)
        

    def create_course_tab(self, course_name: str) -> ttk.Treeview:
        tab_frame = ttk.Frame(self.notebook)
        self.notebook.add(tab_frame, text=course_name)

        columns = ("assignment", "weight")
        tree = ttk.Treeview(tab_frame, columns=columns, show="headings", height=10)
        tree.heading("assignment", text="Assignment")
        tree.heading("weight", text="Weight")
        tree.column("assignment", width=400, anchor="w")
        tree.column("weight", width=130, anchor="center")
        tree.pack(padx=12, pady=12, fill="both", expand=True)

        self.notebook.select(tab_frame)
        return tree
if __name__ == "__main__":
    root = tk.Tk()
    app = GradeTrackerApp(root)
    root.mainloop()