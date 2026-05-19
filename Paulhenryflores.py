import tkinter as tk
from tkinter import messagebox, ttk
import re
import math
import time

students = []

# ================= COLORS =================
BG         = "#f0f4f0"
SIDEBAR_BG = "#2f4f2f"
SIDEBAR_ACC= "#4a7c4a"
HEADER_BG  = "#2f4f2f"
CARD_BG    = "#ffffff"
BTN        = "#6f8f6f"
BTN_HOVER  = "#4a7c4a"
TEXT       = "#2f4f4f"
TEXT_LIGHT = "#ffffff"
ACCENT     = "#a8d5a2"
BORDER     = "#c8dcc8"
ROW_ALT    = "#eef4ee"

# ================= WINDOW =================
root = tk.Tk()
root.title("Student Record System")
root.geometry("1280x780")
root.configure(bg=BG)
root.resizable(True, True)

style = ttk.Style()
style.theme_use("clam")
style.configure(
    "Treeview",
    background=CARD_BG,
    fieldbackground=CARD_BG,
    foreground=TEXT,
    rowheight=32,
    font=("Segoe UI", 10)
)
style.configure(
    "Treeview.Heading",
    background=SIDEBAR_BG,
    foreground="white",
    font=("Segoe UI", 10, "bold"),
    relief="flat"
)
style.map("Treeview", background=[("selected", SIDEBAR_ACC)])

# ================= LAYOUT FRAMES =================
sidebar_frame = tk.Frame(root, bg=SIDEBAR_BG, width=220)
sidebar_frame.pack(side="left", fill="y")
sidebar_frame.pack_propagate(False)

main_area = tk.Frame(root, bg=BG)
main_area.pack(side="left", fill="both", expand=True)

header_frame = tk.Frame(main_area, bg=HEADER_BG, height=64)
header_frame.pack(fill="x")
header_frame.pack_propagate(False)

content_frame = tk.Frame(main_area, bg=BG)
content_frame.pack(fill="both", expand=True)

# ================= HEADER =================
header_icon = tk.Label(
    header_frame, text="🎓",
    font=("Segoe UI", 22),
    bg=HEADER_BG, fg="white"
)
header_icon.pack(side="left", padx=(20, 6), pady=10)

header_title = tk.Label(
    header_frame,
    text="Student Record System",
    font=("Segoe UI", 18, "bold"),
    bg=HEADER_BG, fg="white"
)
header_title.pack(side="left", pady=10)

# live clock
clock_label = tk.Label(
    header_frame,
    text="",
    font=("Segoe UI", 11),
    bg=HEADER_BG, fg="#a8d5a2"
)
clock_label.pack(side="right", padx=24)

def update_clock():
    now = time.strftime("%I:%M:%S %p  |  %A, %B %d %Y")
    clock_label.config(text=now)
    root.after(1000, update_clock)

update_clock()

# ================= SIDEBAR =================
tk.Label(
    sidebar_frame,
    text="NAVIGATION",
    font=("Segoe UI", 8, "bold"),
    bg=SIDEBAR_BG, fg="#7aab7a",
    anchor="w"
).pack(fill="x", padx=20, pady=(24, 4))

tk.Frame(sidebar_frame, bg=SIDEBAR_ACC, height=1).pack(fill="x", padx=16, pady=(0, 10))

active_btn = [None]

def make_nav_btn(icon, label_text, cmd):
    f = tk.Frame(sidebar_frame, bg=SIDEBAR_BG, cursor="hand2")
    f.pack(fill="x", padx=8, pady=3)

    inner = tk.Frame(f, bg=SIDEBAR_BG, cursor="hand2")
    inner.pack(fill="x")

    icon_lbl = tk.Label(inner, text=icon, font=("Segoe UI", 14),
                        bg=SIDEBAR_BG, fg="white", width=3, anchor="center")
    icon_lbl.pack(side="left", pady=10, padx=(8, 4))

    txt_lbl = tk.Label(inner, text=label_text, font=("Segoe UI", 11),
                        bg=SIDEBAR_BG, fg="#d4e8d4", anchor="w")
    txt_lbl.pack(side="left", pady=10)

    indicator = tk.Frame(f, bg=SIDEBAR_BG, width=4)
    indicator.pack(side="right", fill="y")

    def on_enter(e):
        if active_btn[0] != f:
            for w in [f, inner, icon_lbl, txt_lbl]:
                w.config(bg="#3d6e3d")
            indicator.config(bg="#3d6e3d")

    def on_leave(e):
        if active_btn[0] != f:
            for w in [f, inner, icon_lbl, txt_lbl]:
                w.config(bg=SIDEBAR_BG)
            indicator.config(bg=SIDEBAR_BG)

    def on_click(e=None):
        if active_btn[0] and active_btn[0] != f:
            old = active_btn[0]
            old._reset()
        active_btn[0] = f
        for w in [f, inner, icon_lbl, txt_lbl]:
            w.config(bg=SIDEBAR_ACC)
        indicator.config(bg=ACCENT)
        cmd()

    def _reset():
        for w in [f, inner, icon_lbl, txt_lbl]:
            w.config(bg=SIDEBAR_BG)
        indicator.config(bg=SIDEBAR_BG)

    f._reset = _reset
    for w in [f, inner, icon_lbl, txt_lbl, indicator]:
        w.bind("<Enter>", on_enter)
        w.bind("<Leave>", on_leave)
        w.bind("<Button-1>", on_click)

    return on_click

# will be wired after functions are defined
nav_callbacks = {}

def nav(key):
    def _cmd():
        nav_callbacks[key]()
    return _cmd

nav_dashboard = make_nav_btn("🏠", "Dashboard", nav("dashboard"))
nav_add       = make_nav_btn("➕", "Add Student", nav("add"))
nav_manage    = make_nav_btn("📋", "Manage Students", nav("manage"))
nav_grades    = make_nav_btn("📝", "Enter Grades", nav("grades"))
nav_records   = make_nav_btn("📊", "Student Records", nav("records"))

tk.Frame(sidebar_frame, bg=SIDEBAR_ACC, height=1).pack(fill="x", padx=16, pady=16)

# footer
tk.Label(
    sidebar_frame,
    text="SRS v2.0",
    font=("Segoe UI", 8),
    bg=SIDEBAR_BG, fg="#5a7a5a"
).pack(side="bottom", pady=12)

# ================= SECTIONS =================
sections = [
    "1A", "1B", "1C",
    "2A", "2B", "2C",
    "3A", "3B", "3C",
    "4A", "4B", "4C"
]

# ================= UTIL =================
def clear():
    for w in content_frame.winfo_children():
        w.destroy()

def page_title(text, subtitle=""):
    hdr = tk.Frame(content_frame, bg=BG)
    hdr.pack(fill="x", padx=30, pady=(24, 0))
    tk.Label(
        hdr, text=text,
        font=("Segoe UI", 20, "bold"),
        bg=BG, fg="#2f4f2f"
    ).pack(side="left")
    if subtitle:
        tk.Label(
            hdr, text=subtitle,
            font=("Segoe UI", 10),
            bg=BG, fg="#7a9a7a"
        ).pack(side="left", padx=(12, 0), pady=(8, 0))
    tk.Frame(content_frame, bg=BORDER, height=2).pack(fill="x", padx=30, pady=(8, 20))

def form_label(parent, text):
    tk.Label(
        parent, text=text,
        bg=CARD_BG, fg=TEXT,
        font=("Segoe UI", 10, "bold"),
        anchor="w"
    ).pack(fill="x", padx=24, pady=(12, 2))

def form_entry(parent):
    e = tk.Entry(
        parent, width=40,
        bg="#f5f9f5", fg=TEXT,
        relief="solid", bd=1,
        font=("Segoe UI", 11),
        insertbackground=TEXT
    )
    e.pack(fill="x", padx=24, ipady=8, pady=(0, 2))
    return e

def card(parent, **kwargs):
    f = tk.Frame(
        parent, bg=CARD_BG,
        relief="solid", bd=1,
        **kwargs
    )
    # soft shadow illusion
    return f

def action_btn(parent, text, cmd, color=None, width=18):
    c = color or BTN
    b = tk.Button(
        parent, text=text, command=cmd,
        bg=c, fg="white",
        font=("Segoe UI", 10, "bold"),
        relief="flat", cursor="hand2",
        width=width, pady=8
    )
    b.bind("<Enter>", lambda e: b.config(bg=BTN_HOVER))
    b.bind("<Leave>", lambda e: b.config(bg=c))
    return b

# ================= DASHBOARD =================
def main_menu():
    clear()
    page_title("Dashboard", "Overview & Quick Actions")

    # ---- stat cards ----
    total = len(students)
    passed = sum(1 for s in students if s.get("remarks") == "PASSED")
    failed = sum(1 for s in students if s.get("remarks") == "FAILED")
    no_grades = sum(1 for s in students if not s.get("gwa"))

    stats_row = tk.Frame(content_frame, bg=BG)
    stats_row.pack(fill="x", padx=30, pady=(0, 20))

    stat_data = [
        ("👥", "Total Students", total, "#2f6f2f"),
        ("✅", "Total Passes",   passed, "#2f7f5f"),
        ("❌", "Total Fails",    failed, "#8f3f3f"),
        ("📋", "No Grades Yet", no_grades, "#6f6f2f"),
    ]

    for icon, label_txt, val, color in stat_data:
        c = tk.Frame(stats_row, bg=color, relief="flat")
        c.pack(side="left", expand=True, fill="x", padx=8, ipady=14)
        tk.Label(c, text=icon, font=("Segoe UI", 26), bg=color, fg="white").pack(pady=(14, 0))
        tk.Label(c, text=str(val), font=("Segoe UI", 28, "bold"), bg=color, fg="white").pack()
        tk.Label(c, text=label_txt, font=("Segoe UI", 10), bg=color, fg="#ccffcc").pack(pady=(0, 14))

    # ---- quick actions ----
    mid = tk.Frame(content_frame, bg=BG)
    mid.pack(fill="x", padx=30, pady=4)

    tk.Label(mid, text="Quick Actions", font=("Segoe UI", 13, "bold"),
             bg=BG, fg=TEXT).pack(anchor="w", pady=(0, 10))

    qa_row = tk.Frame(mid, bg=BG)
    qa_row.pack(fill="x")

    qa_items = [
        ("➕  Add Student",      add_student, BTN),
        ("📝  Enter Grades",     grades_screen, "#5a7a8a"),
        ("📊  View Records",     record_screen, "#7a5a8a"),
        ("📋  Manage Students",  manage_students, "#8a6a3a"),
    ]

    for label_text, fn, col in qa_items:
        b = tk.Button(
            qa_row, text=label_text, command=fn,
            bg=col, fg="white",
            font=("Segoe UI", 11, "bold"),
            relief="flat", cursor="hand2",
            width=20, pady=14
        )
        b.pack(side="left", padx=8, expand=True, fill="x")
        b.bind("<Enter>", lambda e, w=b, c=col: w.config(bg=BTN_HOVER))
        b.bind("<Leave>", lambda e, w=b, c=col: w.config(bg=c))

    # ---- recent students ----
    if students:
        bot = tk.Frame(content_frame, bg=CARD_BG, relief="solid", bd=1)
        bot.pack(fill="both", expand=True, padx=30, pady=(16, 20))

        tk.Label(bot, text="Recent Students", font=("Segoe UI", 12, "bold"),
                 bg=CARD_BG, fg=TEXT, anchor="w").pack(fill="x", padx=16, pady=(12, 4))

        rec_table = ttk.Treeview(
            bot,
            columns=("Name", "SR Code", "Program", "Section", "GWA", "Remarks"),
            show="headings", height=7
        )
        cols = {"Name": 220, "SR Code": 130, "Program": 200, "Section": 90, "GWA": 80, "Remarks": 110}
        for col, w in cols.items():
            rec_table.heading(col, text=col)
            rec_table.column(col, width=w, anchor="center")

        for s in students[-7:][::-1]:
            rec_table.insert("", "end", values=(
                s["name"], s["id"], s["program"],
                s["section"], s["gwa"], s["remarks"]
            ))
        rec_table.pack(fill="both", expand=True, padx=10, pady=(0, 12))

# ================= ADD STUDENT =================
def add_student():
    clear()
    page_title("Add Student", "Register a new student")

    wrapper = tk.Frame(content_frame, bg=BG)
    wrapper.pack(fill="both", expand=True, padx=30)

    c = card(wrapper)
    c.pack(side="left", fill="both", expand=True, padx=(0, 12), pady=4)

    tk.Label(c, text="Student Information", font=("Segoe UI", 12, "bold"),
             bg=CARD_BG, fg=TEXT, anchor="w").pack(fill="x", padx=24, pady=(16, 0))
    tk.Frame(c, bg=BORDER, height=1).pack(fill="x", padx=24, pady=(6, 0))

    form_label(c, "Full Name")
    name_entry = form_entry(c)

    form_label(c, "SR Code  (##-#####)")
    id_entry = form_entry(c)

    form_label(c, "Program")
    prog_entry = form_entry(c)

    form_label(c, "Section")
    sec_combo = ttk.Combobox(
        c, values=sections, state="readonly",
        font=("Segoe UI", 11), width=37
    )
    sec_combo.pack(fill="x", padx=24, ipady=6, pady=(0, 16))

    btn_row = tk.Frame(c, bg=CARD_BG)
    btn_row.pack(fill="x", padx=24, pady=(4, 20))

    def save():
        name = name_entry.get().strip().title()
        sid  = id_entry.get().strip()
        prog = prog_entry.get().strip().title()
        sec  = sec_combo.get()

        if not name:
            return messagebox.showerror("Error", "Invalid Name")
        if not re.match(r"^\d{2}-\d{5}$", sid):
            return messagebox.showerror("Error", "SR Code format: 25-12345")
        if not prog:
            return messagebox.showerror("Error", "Program Required")
        if not sec:
            return messagebox.showerror("Error", "Select Section")
        for s in students:
            if s["id"] == sid:
                return messagebox.showerror("Error", "Duplicate SR Code")

        students.append({
            "name": name, "id": sid,
            "program": prog, "section": sec,
            "grades": [], "gwa": "", "remarks": ""
        })

        again = messagebox.askyesno(
            "Saved", "Student Added Successfully!\n\nAdd Another Student?"
        )
        if again:
            add_student()
        else:
            main_menu()

    save_btn = action_btn(btn_row, "💾  Save Student", save)
    save_btn.pack(side="left", padx=(0, 10))
    back_btn = action_btn(btn_row, "← Back", main_menu, color="#888")
    back_btn.pack(side="left")

    # info panel
    info = card(wrapper, width=220)
    info.pack(side="left", fill="y", pady=4)
    info.pack_propagate(False)

    tk.Label(info, text="ℹ️ Tips", font=("Segoe UI", 11, "bold"),
             bg=CARD_BG, fg=TEXT).pack(pady=(16, 8))
    tips = [
        "SR Code format:\n25-12345",
        "Name will be\nautomatically\ntitle-cased",
        "Select section\nfrom the dropdown",
    ]
    for t in tips:
        tf = tk.Frame(info, bg="#f0f7f0", relief="flat", bd=0)
        tf.pack(fill="x", padx=12, pady=6, ipady=8)
        tk.Label(tf, text=t, font=("Segoe UI", 9), bg="#f0f7f0",
                 fg=TEXT, justify="center", wraplength=180).pack()

# ================= MANAGE STUDENTS =================
def manage_students():
    clear()
    page_title("Manage Students", f"{len(students)} student(s) registered")

    c = card(content_frame)
    c.pack(fill="both", expand=True, padx=30, pady=(0, 20))

    frame = tk.Frame(c, bg=CARD_BG)
    frame.pack(fill="both", expand=True, padx=12, pady=12)

    table = ttk.Treeview(
        frame,
        columns=("Name", "SR", "Program", "Section"),
        show="headings", height=18
    )
    columns = {"Name": 280, "SR": 160, "Program": 280, "Section": 120}
    for col, width in columns.items():
        table.heading(col, text=col)
        table.column(col, width=width, anchor="center")

    scroll = ttk.Scrollbar(frame, command=table.yview)
    table.configure(yscrollcommand=scroll.set)
    table.pack(side="left", fill="both", expand=True)
    scroll.pack(side="right", fill="y")

    for i, s in enumerate(students):
        tag = "alt" if i % 2 else "norm"
        table.insert("", "end", values=(s["name"], s["id"], s["program"], s["section"]), tags=(tag,))
    table.tag_configure("alt", background=ROW_ALT)

    def get_index():
        sel = table.selection()
        return table.index(sel[0]) if sel else None

    def delete():
        i = get_index()
        if i is None:
            return messagebox.showwarning("Warning", "Select Student First")
        confirm = messagebox.askyesno("Confirm Delete", "Are you sure you want to delete this student?")
        if confirm:
            students.pop(i)
            messagebox.showinfo("Deleted", "Student Deleted Successfully")
            manage_students()

    btn_row = tk.Frame(c, bg=CARD_BG)
    btn_row.pack(fill="x", padx=12, pady=(0, 12))

    action_btn(btn_row, "🗑️  Delete Selected", delete, color="#8f3f3f").pack(side="left", padx=(0, 8))
    action_btn(btn_row, "← Back", main_menu, color="#888").pack(side="left")

# ================= GRADES =================
def grades_screen():
    clear()
    page_title("Enter Course & Grades", "Assign grades to a student")

    outer = tk.Frame(content_frame, bg=BG)
    outer.pack(fill="both", expand=True, padx=30, pady=(0, 20))

    left = card(outer)
    left.pack(side="left", fill="both", expand=True, padx=(0, 12))

    tk.Label(left, text="Student & Courses", font=("Segoe UI", 12, "bold"),
             bg=CARD_BG, fg=TEXT, anchor="w").pack(fill="x", padx=24, pady=(16, 0))
    tk.Frame(left, bg=BORDER, height=1).pack(fill="x", padx=24, pady=(6, 0))

    form_label(left, "Student Name")
    name_entry = form_entry(left)

    form_label(left, "Number of Courses")
    num_entry = form_entry(left)

    canvas = tk.Canvas(left, bg=CARD_BG, highlightthickness=0)
    scrollbar = tk.Scrollbar(left, orient="vertical", command=canvas.yview)
    form = tk.Frame(canvas, bg=CARD_BG)

    form.bind("<Configure>", lambda e: canvas.configure(scrollregion=canvas.bbox("all")))
    canvas_window = canvas.create_window((0, 0), window=form, anchor="n")

    def resize(event):
        canvas.itemconfig(canvas_window, width=event.width)
    canvas.bind("<Configure>", resize)
    canvas.configure(yscrollcommand=scrollbar.set)
    canvas.pack(fill="both", expand=True, padx=12)
    scrollbar.pack(side="right", fill="y")

    course_entries = []

    def generate():
        for w in form.winfo_children():
            w.destroy()
        course_entries.clear()

        try:
            n = int(num_entry.get())
            if n <= 0:
                raise ValueError
        except:
            return messagebox.showerror("Error", "Invalid Number")

        for i in range(n):
            block = tk.Frame(form, bg="#f5f9f5", relief="solid", bd=1)
            block.pack(fill="x", padx=16, pady=8, ipady=6)

            tk.Label(block, text=f"Course {i+1}", bg="#f5f9f5",
                     font=("Segoe UI", 10, "bold"), fg=TEXT, anchor="w").pack(fill="x", padx=12, pady=(8, 2))

            cname = tk.Entry(block, width=40, bg="white", fg=TEXT, relief="solid", bd=1,
                             font=("Segoe UI", 10), insertbackground=TEXT)
            cname.pack(fill="x", padx=12, ipady=6, pady=2)
            cname.insert(0, "Course Name")
            cname.bind("<FocusIn>", lambda e, w=cname: w.delete(0, "end") if w.get() == "Course Name" else None)

            tk.Label(block, text="Average Grade (1.00 – 5.00)", bg="#f5f9f5",
                     font=("Segoe UI", 9), fg="#5a7a5a", anchor="w").pack(fill="x", padx=12)

            cgrade = tk.Entry(block, width=40, bg="white", fg=TEXT, relief="solid", bd=1,
                              font=("Segoe UI", 10), insertbackground=TEXT)
            cgrade.pack(fill="x", padx=12, ipady=6, pady=(2, 8))
            course_entries.append((cname, cgrade))

        save_btn = action_btn(left, "💾  Save Grades", save)
        save_btn.pack(pady=12, padx=24, fill="x")

    def save():
        name = name_entry.get().strip().title()
        for s in students:
            if s["name"] == name:
                total = 0
                grades = []
                for cname, cgrade in course_entries:
                    try:
                        g = float(cgrade.get())
                        if 1 <= g <= 5:
                            grades.append((cname.get(), g))
                            total += g
                        else:
                            raise ValueError
                    except:
                        return messagebox.showerror("Error", "Grade must be 1.00 - 5.00")

                gwa = round(total / len(grades), 2)
                s["grades"] = grades
                s["gwa"]    = gwa
                s["remarks"]= "PASSED" if gwa <= 3 else "FAILED"

                messagebox.showinfo("Saved", "Grades Saved Successfully")
                main_menu()
                return
        messagebox.showerror("Error", "Student Not Found")

    btn_row2 = tk.Frame(left, bg=CARD_BG)
    btn_row2.pack(fill="x", padx=24, pady=(0, 16))
    action_btn(btn_row2, "⚙️  Generate Fields", generate).pack(side="left", padx=(0, 8))
    action_btn(btn_row2, "← Back", main_menu, color="#888").pack(side="left")

    # right panel
    right = card(outer, width=200)
    right.pack(side="left", fill="y")
    right.pack_propagate(False)

    tk.Label(right, text="📘 Grade Scale", font=("Segoe UI", 11, "bold"),
             bg=CARD_BG, fg=TEXT).pack(pady=(16, 8))

    scale_data = [
        ("1.00", "Excellent"),
        ("1.25", "Superior"),
        ("1.50", "Very Good"),
        ("1.75", "Good"),
        ("2.00", "Satisfactory"),
        ("2.25", "Fair"),
        ("2.50", "Below Average"),
        ("3.00", "Passing"),
        ("5.00", "Failed"),
    ]
    for grade, desc in scale_data:
        row = tk.Frame(right, bg=CARD_BG)
        row.pack(fill="x", padx=12, pady=2)
        tk.Label(row, text=grade, font=("Segoe UI", 9, "bold"),
                 bg=CARD_BG, fg=SIDEBAR_BG, width=5, anchor="e").pack(side="left")
        tk.Label(row, text=desc, font=("Segoe UI", 9),
                 bg=CARD_BG, fg=TEXT).pack(side="left", padx=6)

# ================= STUDENT RECORDS =================
def record_screen():
    clear()
    page_title("Student Records", "Full record with GWA & remarks")

    top = tk.Frame(content_frame, bg=BG)
    top.pack(fill="x", padx=30, pady=(0, 10))

    search_entry = tk.Entry(top, width=35, font=("Segoe UI", 11),
                            bg="white", relief="solid", bd=1,
                            insertbackground=TEXT)
    search_entry.pack(side="left", ipady=8, padx=(0, 6))
    search_entry.insert(0, "🔍  Search name, SR code, program…")
    search_entry.bind("<FocusIn>",
        lambda e: search_entry.delete(0, "end")
        if search_entry.get().startswith("🔍") else None)

    c = card(content_frame)
    c.pack(fill="both", expand=True, padx=30, pady=(0, 20))

    frame = tk.Frame(c, bg=CARD_BG)
    frame.pack(fill="both", expand=True, padx=12, pady=12)

    table = ttk.Treeview(
        frame,
        columns=("No", "Name", "SR Code", "Program", "Section", "GWA", "Remarks"),
        show="headings", height=18
    )
    columns = {
        "No": 50, "Name": 220, "SR Code": 130,
        "Program": 210, "Section": 90, "GWA": 80, "Remarks": 110
    }
    for col, w in columns.items():
        table.heading(col, text=col)
        table.column(col, width=w, anchor="center")

    scroll = ttk.Scrollbar(frame, command=table.yview)
    table.configure(yscrollcommand=scroll.set)
    table.pack(side="left", fill="both", expand=True)
    scroll.pack(side="right", fill="y")

    table.tag_configure("passed", foreground="#2f6f2f")
    table.tag_configure("failed", foreground="#8f2f2f")
    table.tag_configure("alt",    background=ROW_ALT)

    def load_data(data):
        table.delete(*table.get_children())
        for i, s in enumerate(data, start=1):
            tags = []
            if s.get("remarks") == "PASSED": tags.append("passed")
            if s.get("remarks") == "FAILED": tags.append("failed")
            if i % 2 == 0: tags.append("alt")
            table.insert("", "end", values=(
                i, s["name"], s["id"], s["program"],
                s["section"], s["gwa"], s["remarks"]
            ), tags=tuple(tags))

    def search():
        keyword = search_entry.get().lower()
        if keyword.startswith("🔍"):
            load_data(students)
            return
        filtered = [
            s for s in students
            if keyword in s["name"].lower()
            or keyword in s["id"].lower()
            or keyword in s["program"].lower()
        ]
        load_data(filtered)

    search_entry.bind("<KeyRelease>", lambda e: search())

    tk.Button(top, text="Search", command=search,
              bg=BTN, fg="white", font=("Segoe UI", 10, "bold"),
              relief="flat", cursor="hand2", padx=14, pady=8).pack(side="left", padx=(0, 10))
    action_btn(top, "← Back", main_menu, color="#888", width=10).pack(side="left")

    load_data(students)

# ================= WIRE NAV =================
nav_callbacks["dashboard"] = main_menu
nav_callbacks["add"]       = add_student
nav_callbacks["manage"]    = manage_students
nav_callbacks["grades"]    = grades_screen
nav_callbacks["records"]   = record_screen

# ================= RUN =================
nav_dashboard()   # activate dashboard nav button highlight
main_menu()
root.mainloop()