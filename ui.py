import tkinter as tk
from parser import parse_query
from sql_builder import build_sql
from metadata import build_metadata


# ---------------- STATE ---------------- #

schema = {}
metadata = None
current_columns = []


# ---------------- FUNCTIONS ---------------- #

def add_column():
    col = column_entry.get().strip()

    if not col:
        return

    current_columns.append(col)
    column_list.insert(tk.END, col)
    column_entry.delete(0, tk.END)


def remove_column():
    selected = column_list.curselection()

    if not selected:
        return

    index = selected[0]
    column_list.delete(index)
    current_columns.pop(index)


def add_table():
    global current_columns

    table = table_entry.get().strip()

    if not table or not current_columns:
        return

    schema[table] = current_columns.copy()

    table_entry.delete(0, tk.END)
    column_list.delete(0, tk.END)
    current_columns = []

    update_schema_preview()


def update_schema_preview():
    schema_preview.delete("1.0", tk.END)

    if schema:
        text = "Current Schema:\n\n"
        for table, cols in schema.items():
            text += f"• {table} ({', '.join(cols)})\n"

        schema_preview.insert(tk.END, text)
    else:
        schema_preview.insert(tk.END, "No tables created yet.")


def build_schema():
    global metadata

    if not schema:
        output_box.delete("1.0", tk.END)
        output_box.insert(tk.END, "⚠️ Please create at least one table.")
        return

    metadata = build_metadata(schema)

    output_box.delete("1.0", tk.END)
    output_box.insert(tk.END, "✅ Schema built successfully.\nYou can now write natural language queries.")


def generate_sql():

    if not metadata:
        output_box.delete("1.0", tk.END)
        output_box.insert(tk.END, "⚠️ Build the schema first.")
        return

    query = query_box.get("1.0", tk.END).strip()

    if not query:
        return

    try:
        parsed = parse_query(query, metadata)
        sql = build_sql(parsed, metadata)

        output_box.delete("1.0", tk.END)
        output_box.insert(tk.END, "Generated SQL:\n\n" + sql)

    except Exception as e:
        output_box.delete("1.0", tk.END)
        output_box.insert(tk.END, f"Error:\n{str(e)}")


# ---------------- WINDOW ---------------- #

root = tk.Tk()
root.title("Natural Language → SQL Translator")

# ⭐ Safer height (prevents taskbar collision)
root.geometry("1280x680")
root.minsize(1150, 620)

root.configure(bg="#0f172a")

# ⭐ FIXED FONT (tuple format — prevents Tcl crash)
root.option_add("*Font", ("Segoe UI", 11))


# ---------------- GRID ---------------- #

root.grid_rowconfigure(1, weight=1)
root.grid_columnconfigure(0, weight=1)
root.grid_columnconfigure(1, weight=3)


# ---------------- HEADER ---------------- #

header_frame = tk.Frame(root, bg="#0f172a")
header_frame.grid(row=0, column=0, columnspan=2, pady=(18, 10))

title = tk.Label(
    header_frame,
    text="Natural Language → SQL Translator",
    font=("Segoe UI", 22, "bold"),
    bg="#0f172a",
    fg="#60a5fa"
)
title.pack()

subtitle = tk.Label(
    header_frame,
    text="Define schema • Ask questions • Generate SQL instantly",
    font=("Segoe UI", 10),
    bg="#0f172a",
    fg="#94a3b8"
)
subtitle.pack(pady=(4, 0))


# ---------------- MAIN CONTAINER ---------------- #

main_frame = tk.Frame(root, bg="#0f172a")
main_frame.grid(row=1, column=0, columnspan=2, sticky="nsew", padx=20, pady=(0, 20))

main_frame.grid_rowconfigure(0, weight=1)
main_frame.grid_columnconfigure(0, weight=1)
main_frame.grid_columnconfigure(1, weight=3)


# =================================================
# LEFT PANEL — SCHEMA BUILDER
# =================================================

left_panel = tk.LabelFrame(
    main_frame,
    text=" Schema Builder ",
    bg="#1e293b",
    fg="#cbd5e1",
    font=("Segoe UI", 13, "bold"),
    padx=16,
    pady=16,
    bd=1,
    relief="flat",
    highlightbackground="#334155",
    highlightthickness=1
)
left_panel.grid(row=0, column=0, sticky="nsew", padx=(0, 12))

left_panel.grid_columnconfigure(0, weight=1)
left_panel.grid_rowconfigure(5, weight=1)


# TABLE ENTRY
tk.Label(left_panel, text="Table name", bg="#1e293b", fg="#94a3b8", font=("Segoe UI", 9)).grid(row=0, column=0, sticky="w")
table_entry = tk.Entry(left_panel, bg="#0f172a", fg="white", insertbackground="white", relief="flat")
table_entry.grid(row=1, column=0, sticky="ew", pady=(0,10))


# COLUMN ENTRY
tk.Label(left_panel, text="Column name", bg="#1e293b", fg="#94a3b8", font=("Segoe UI", 9)).grid(row=2, column=0, sticky="w")
column_entry = tk.Entry(left_panel, bg="#0f172a", fg="white", insertbackground="white", relief="flat")
column_entry.grid(row=3, column=0, sticky="ew", pady=(0,8))


# BUTTON ROW
btn_frame = tk.Frame(left_panel, bg="#1e293b")
btn_frame.grid(row=4, column=0, sticky="ew", pady=(0,10))

btn_frame.grid_columnconfigure(0, weight=1)
btn_frame.grid_columnconfigure(1, weight=1)

tk.Button(btn_frame, text="Add Column",
          command=add_column,
          bg="#22c55e", fg="white",
          relief="flat", pady=6).grid(row=0, column=0, sticky="ew", padx=(0,6))

tk.Button(btn_frame, text="Remove",
          command=remove_column,
          bg="#ef4444", fg="white",
          relief="flat", pady=6).grid(row=0, column=1, sticky="ew", padx=(6,0))


# ⭐ EXPANDING LISTBOX
column_list = tk.Listbox(
    left_panel,
    bg="#0f172a",
    fg="#a5b4fc",
    selectbackground="#312e81",
    relief="flat",
    highlightthickness=1,
    highlightbackground="#334155"
)
column_list.grid(row=5, column=0, sticky="nsew", pady=(4,10))


tk.Button(left_panel, text="Create Table",
          command=add_table,
          bg="#3b82f6", fg="white",
          relief="flat", pady=8).grid(row=6, column=0, sticky="ew")


# =================================================
# RIGHT PANEL — QUERY WORKSPACE
# =================================================

right_panel = tk.LabelFrame(
    main_frame,
    text=" Query Workspace ",
    bg="#1e293b",
    fg="#cbd5e1",
    font=("Segoe UI", 13, "bold"),
    padx=16,
    pady=16,
    bd=1,
    relief="flat",
    highlightbackground="#334155",
    highlightthickness=1
)
right_panel.grid(row=0, column=1, sticky="nsew", padx=(12, 0))

right_panel.grid_columnconfigure(0, weight=1)
right_panel.grid_rowconfigure(7, weight=1)


tk.Label(right_panel, text="Defined Schema", bg="#1e293b", fg="#94a3b8").grid(row=0, column=0, sticky="w")
schema_preview = tk.Text(right_panel, height=5, bg="#0f172a", fg="#a5b4fc",
                         relief="flat", insertbackground="white")
schema_preview.grid(row=1, column=0, sticky="ew", pady=(0,10))


tk.Button(right_panel, text="Build Schema",
          command=build_schema,
          bg="#8b5cf6", fg="white",
          relief="flat", pady=8).grid(row=2, column=0, sticky="ew", pady=(0,14))


tk.Label(right_panel, text="Your Question", bg="#1e293b", fg="#94a3b8").grid(row=3, column=0, sticky="w")
query_box = tk.Text(right_panel, height=4, bg="#0f172a", fg="white",
                    relief="flat", insertbackground="white")
query_box.grid(row=4, column=0, sticky="ew", pady=(0,10))


tk.Button(right_panel, text="Generate SQL",
          command=generate_sql,
          bg="#f97316", fg="white",
          relief="flat", pady=8).grid(row=5, column=0, sticky="ew", pady=(0,12))


tk.Label(right_panel, text="Generated SQL", bg="#1e293b", fg="#94a3b8").grid(row=6, column=0, sticky="w")

output_box = tk.Text(
    right_panel,
    bg="#000000",
    fg="#67e8f9",
    font=("Consolas", 12),
    relief="flat",
    insertbackground="white"
)
output_box.grid(row=7, column=0, sticky="nsew")


root.mainloop()
