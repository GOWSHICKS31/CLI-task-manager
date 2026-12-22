"""Window version of the task manager. Keep task_manager.py in the same folder."""

import argparse
import tkinter as tk
from tkinter import messagebox, ttk

from task_manager import (DEFAULT_FILE, add_task, filter_tasks, find_task,
                          load_tasks, parse_date, save_tasks)


class TaskApp:
    def __init__(self, root, path=DEFAULT_FILE):
        self.path = path
        self.tasks = load_tasks(path)
        root.title("Task Manager")

        form = ttk.Frame(root, padding=10)
        form.pack(fill="x")
        self.title_var = tk.StringVar()
        self.due_var = tk.StringVar()
        ttk.Label(form, text="Task").pack(side="left")
        ttk.Entry(form, textvariable=self.title_var, width=28).pack(side="left", padx=5)
        ttk.Label(form, text="Due (YYYY-MM-DD)").pack(side="left")
        ttk.Entry(form, textvariable=self.due_var, width=12).pack(side="left", padx=5)
        ttk.Button(form, text="Add", command=self.add).pack(side="left")

        bar = ttk.Frame(root, padding=(10, 0))
        bar.pack(fill="x")
        self.status_var = tk.StringVar(value="all")
        for value in ("all", "todo", "done"):
            ttk.Radiobutton(bar, text=value.title(), value=value,
                            variable=self.status_var, command=self.refresh).pack(side="left", padx=4)
        ttk.Button(bar, text="Delete", command=self.delete).pack(side="right")
        ttk.Button(bar, text="Mark done", command=self.done).pack(side="right", padx=5)

        self.table = ttk.Treeview(root, columns=("id", "title", "due", "status"),
                                  show="headings", height=10)
        for name, width in (("id", 50), ("title", 300), ("due", 120), ("status", 90)):
            self.table.heading(name, text=name.title())
            self.table.column(name, width=width)
        self.table.pack(fill="both", expand=True, padx=10, pady=10)
        self.refresh()

    def add(self):
        try:
            due = self.due_var.get().strip()
            add_task(self.tasks, self.title_var.get(), parse_date(due) if due else None)
        except (ValueError, argparse.ArgumentTypeError) as error:
            messagebox.showerror("Invalid input", str(error))
            return
        self.title_var.set("")
        self.due_var.set("")
        self.save()

    def selected(self):
        return [find_task(self.tasks, int(item)) for item in self.table.selection()]

    def done(self):
        for task in self.selected():
            task["status"] = "done"
        self.save()

    def delete(self):
        for task in self.selected():
            self.tasks.remove(task)
        self.save()

    def save(self):
        save_tasks(self.path, self.tasks)
        self.refresh()

    def refresh(self):
        self.table.delete(*self.table.get_children())
        status = self.status_var.get()
        for t in filter_tasks(self.tasks, None if status == "all" else status):
            self.table.insert("", "end", iid=str(t["id"]),
                              values=(t["id"], t["title"], t["due"] or "-", t["status"]))


if __name__ == "__main__":
    window = tk.Tk()
    TaskApp(window)
    window.mainloop()
