import tkinter as tk
from tkinter import ttk

DARK_PALETTE = {
    "bg": "#0b1120",
    "surface": "#111827",
    "card": "#1e293b",
    "card_hover": "#273549",
    "border": "#334155",
    "text": "#f8fafc",
    "muted": "#94a3b8",
    "accent": "#38bdf8",
    "accent_btn": "#0284c7",
    "accent_hover": "#0369a1",
    "row_even": "#111827",
    "row_odd": "#172033",
    "select_bg": "#0369a1",
    "select_fg": "#ffffff",
}


def apply_dark_theme(root: tk.Tk, palette: dict[str, str] = DARK_PALETTE) -> None:
    style = ttk.Style(root)
    if "clam" in style.theme_names():
        style.theme_use("clam")

    root.configure(bg=palette["bg"])

    # Containers & labels
    style.configure("App.TFrame", background=palette["bg"])
    style.configure(
        "Card.TFrame",
        background=palette["card"],
        bordercolor=palette["border"],
        lightcolor=palette["border"],
        darkcolor=palette["border"],
        borderwidth=1,
        relief="solid",
    )
    style.configure(
        "Title.TLabel",
        background=palette["bg"],
        foreground=palette["text"],
        font=("Segoe UI", 16, "bold"),
    )
    style.configure(
        "Subtitle.TLabel",
        background=palette["bg"],
        foreground=palette["muted"],
        font=("Segoe UI", 9),
    )
    style.configure(
        "CardLabel.TLabel",
        background=palette["card"],
        foreground=palette["muted"],
        font=("Segoe UI", 9, "bold"),
    )
    style.configure(
        "CardValue.TLabel",
        background=palette["card"],
        foreground=palette["text"],
        font=("Segoe UI", 14, "bold"),
    )
    style.configure(
        "AccentCardValue.TLabel",
        background=palette["card"],
        foreground=palette["accent"],
        font=("Segoe UI", 14, "bold"),
    )

    # Primary button
    style.configure(
        "Primary.TButton",
        background=palette["accent_btn"],
        foreground="#ffffff",
        font=("Segoe UI", 10, "bold"),
        padding=(16, 8),
        borderwidth=0,
    )
    style.map(
        "Primary.TButton",
        background=[("active", palette["accent_hover"]), ("pressed", palette["accent_hover"])],
    )

    # Tabs
    style.configure("TNotebook", background=palette["bg"], borderwidth=0, tabmargins=[0, 4, 0, 0])
    style.configure(
        "TNotebook.Tab",
        background=palette["surface"],
        foreground=palette["muted"],
        padding=(16, 9),
        font=("Segoe UI", 10, "bold"),
        borderwidth=0,
    )
    style.map(
        "TNotebook.Tab",
        background=[("selected", palette["card"]), ("active", palette["card_hover"])],
        foreground=[("selected", palette["accent"]), ("active", palette["text"])],
    )

    # Table & scrollbar
    style.configure(
        "Modern.Treeview",
        background=palette["surface"],
        fieldbackground=palette["surface"],
        foreground=palette["text"],
        bordercolor=palette["border"],
        darkcolor=palette["border"],
        lightcolor=palette["border"],
        rowheight=32,
        font=("Segoe UI", 10),
    )
    style.configure(
        "Modern.Treeview.Heading",
        background=palette["card"],
        foreground=palette["accent"],
        font=("Segoe UI", 10, "bold"),
        relief="flat",
        padding=(8, 6),
    )
    style.map("Modern.Treeview.Heading", background=[("active", palette["card_hover"])])
    style.map(
        "Modern.Treeview",
        background=[("selected", palette["select_bg"])],
        foreground=[("selected", palette["select_fg"])],
    )
    style.configure(
        "Modern.Vertical.TScrollbar",
        background=palette["card"],
        troughcolor=palette["surface"],
        bordercolor=palette["surface"],
        arrowcolor=palette["muted"],
        relief="flat",
    )