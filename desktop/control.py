"""Termux-side Tk dashboard. Only the CLI performs mutations."""

import queue
import shutil
import subprocess
import sys
import threading
import time
from pathlib import Path

from core import config, instances
from core.i18n import tr
from core.runtime import BASE
from desktop import xserver
from desktop.style import read

PAGES = {
    "Overview": [
        ("System", "info"),
        ("Diagnostics", "doctor"),
        ("Sessions", "sessions"),
        ("Logs", "logs"),
        ("Versions", "history"),
    ],
    "Instances": [
        ("List", "list"),
        ("Back up", "backup"),
        ("Create from image", "install"),
        ("Inspect", "info"),
    ],
    "Store": [
        ("Search", "store search ?"),
        ("Package", "store info ?"),
        ("Download size", "store size ?"),
        ("Installed", "store installed"),
        ("Categories", "store categories"),
        ("Dependencies", "store dependencies ?"),
        ("Install", "store install ? --yes"),
        ("Remove", "store remove ? --yes"),
        ("Update", "store update"),
        ("History", "store history"),
    ],
    "Accounts": [
        ("Users", "user list"),
        ("New user", "user add ?"),
        ("Default user", "user default ?"),
        ("Groups", "group list"),
    ],
    "Desktop": [
        ("Status", "desktop check"),
        ("Openbox", "desktop openbox"),
        ("Stop", "desktop stop"),
        ("Session log", "desktop logs"),
        ("MilkDark", "appearance --theme MilkDark"),
        ("MilkLight", "appearance --theme MilkLight"),
        ("DPI", "config set dpi ?"),
        ("Resolution", "config set resolution ?"),
        ("PulseAudio", "config set audio pulse"),
        ("Mute integration", "config set audio off"),
    ],
    "Services": [
        ("List", "service list"),
        ("Start", "service start ?"),
        ("Stop", "service stop ?"),
        ("Health", "service health ?"),
        ("Logs", "service logs ?"),
    ],
    "Settings": [
        ("Configuration", "config show"),
        ("Time zone", "config set timezone ?"),
        ("DNS", "config set dns ?"),
        ("Profiles", "profile list"),
        ("Install profile", "profile apply ?"),
        ("Updates on", "auto-update daily"),
        ("Updates off", "auto-update off"),
    ],
}
READ = {
    "store search ?",
    "store info ?",
    "store size ?",
    "store installed",
    "store categories",
    "store dependencies ?",
    "store history",
    "info",
    "doctor",
    "sessions",
    "list",
    "logs",
    "history",
    "user list",
    "group list",
    "config show",
    "profile list",
    "desktop check",
    "desktop logs",
}


def metrics(cpu):
    free = shutil.disk_usage(BASE).free / 2**30
    try:
        lines = Path("/proc/meminfo").read_text().splitlines()
        mem = {l.split(":")[0]: int(l.split()[1]) for l in lines}
        ram = (mem["MemTotal"] - mem["MemAvailable"]) / 2**20
        return (cpu, f"{ram:.1f} GiB", f"{free:.1f} GiB")
    except (OSError, KeyError, ValueError):
        return (cpu, "—", f"{free:.1f} GiB")


def arguments(template, value, name):
    args = template.split()
    if "?" in args:
        if not value.strip() or value.startswith("-"):
            raise ValueError(tr("Enter one value"))
        args[args.index("?")] = value.strip()
    if args[0] != "list":
        args[1:1] = ["--name", name]
    return [sys.executable, str(BASE / "milk"), *args]


class Center:
    def __init__(self, window, target, page):
        import tkinter as tk
        from tkinter import ttk

        self.w = window
        self.q = queue.Queue()
        self.tk = tk
        self.dark = read(target.state)["theme"] == "MilkDark"
        self.bg, self.card, self.fg, self.dim = (
            ("#131415", "#202123", "#f6f6f4", "#b7b9bd")
            if self.dark
            else ("#f3f4f4", "#ffffff", "#151617", "#53565a")
        )
        self.instance = tk.StringVar(value=target.name)
        self.input = tk.StringVar()
        w = window
        w.title("MilkLinux  /  Control Center")
        w.configure(bg=self.bg)
        w.geometry(
            f"{min(990, w.winfo_screenwidth() - 16)}x{min(640, w.winfo_screenheight() - 32)}"
        )
        nav = tk.Frame(w, bg=self.card, padx=12, pady=16)
        nav.pack(side="left", fill="y")
        mark = tk.Canvas(nav, width=38, height=45, bg=self.card, highlightthickness=0)
        mark.create_polygon(2, 13, 10, 2, 35, 2, 27, 13, fill=self.fg)
        mark.create_rectangle(2, 15, 26, 42, fill=self.fg, outline="")
        mark.create_polygon(28, 14, 35, 4, 35, 31, 28, 42, fill=self.dim)
        mark.create_line(8, 34, 8, 24, 14, 30, 20, 24, 20, 34, fill=self.card, width=2)
        mark.pack(anchor="w")
        self.label(nav, "MilkLinux", 17, True).pack(anchor="w", pady=(7, 24))
        self.nav = {}
        for title in PAGES:
            b = self.button(nav, title, lambda n=title: self.show(n))
            b.pack(fill="x", pady=2)
            self.nav[title] = b
        self.label(nav, "INSTANCE", 9).pack(anchor="w", pady=(24, 6))
        names = instances.names()
        ttk.Combobox(nav, textvariable=self.instance, values=names, width=14).pack(fill="x")
        body = tk.Frame(w, bg=self.bg, padx=18, pady=15)
        body.pack(fill="both", expand=True)
        self.title = self.label(body, "", 21, True)
        self.title.pack(anchor="w")
        stats = tk.Frame(body, bg=self.bg)
        stats.pack(fill="x", pady=13)
        self.stats = []
        for name in ("CPU · APP", "RAM · USED", "DISK · FREE"):
            box = tk.Frame(stats, bg=self.card, padx=12, pady=10)
            box.pack(side="left", fill="x", expand=True, padx=(0, 6))
            self.label(box, name, 9).pack(anchor="w")
            metric = self.label(box, "—", 15, True)
            metric.pack(anchor="w")
            self.stats.append(metric)
        self.hint = self.label(body, "", 10)
        self.hint.pack(anchor="w")
        tk.Entry(
            body,
            textvariable=self.input,
            relief="flat",
            font=("sans", 12),
            bg=self.card,
            fg=self.fg,
            insertbackground=self.fg,
        ).pack(fill="x", ipady=6, pady=6)
        self.tools = tk.Frame(body, bg=self.bg)
        self.tools.pack(fill="x")
        self.out = tk.Text(
            body,
            state="disabled",
            bg=self.card,
            fg=self.fg,
            padx=12,
            pady=10,
            relief="flat",
            font=("monospace", 10),
            wrap="word",
        )
        self.out.pack(fill="both", expand=True, pady=(12, 0))
        self.show(page)
        self.report("MilkLinux   /   " + target.name + "\n\nWelcome · Boas-vindas")
        self.prev = (time.monotonic(), time.process_time())
        self.refresh()
        self.receive()

    def label(self, parent, text, size, bold=False):
        return self.tk.Label(
            parent,
            text=tr(text),
            bg=parent["bg"],
            fg=self.fg if bold else self.dim,
            font=("sans", size, "bold" if bold else "normal"),
        )

    def button(self, parent, text, fn):
        return self.tk.Button(
            parent,
            text=tr(text),
            command=fn,
            relief="flat",
            bg=self.card,
            fg=self.fg,
            activebackground=self.fg,
            activeforeground=self.card,
            padx=8,
            pady=5,
            anchor="w",
            cursor="hand2",
        )

    def show(self, page):
        self.title.config(text=tr(page))
        for key, b in self.nav.items():
            b.config(
                bg=self.fg if key == page else self.card, fg=self.card if key == page else self.fg
            )
        self.hint.config(
            text=tr("Package or search term" if page == "Store" else "Value for actions marked +")
        )
        for old in self.tools.winfo_children():
            old.destroy()
        for n, (label, command) in enumerate(PAGES[page]):
            self.tools.columnconfigure(n % 3, weight=1, uniform="group")
            self.button(
                self.tools,
                tr(label) + (" +" if "?" in command else ""),
                lambda c=command: self.execute(c),
            ).grid(row=n // 3, column=n % 3, sticky="ew", padx=2, pady=2)

    def report(self, message):
        self.out.config(state="normal")
        self.out.delete("1.0", "end")
        self.out.insert("end", message)
        self.out.config(state="disabled")

    def execute(self, command):
        from tkinter import messagebox

        try:
            argv = arguments(command, self.input.get(), self.instance.get())
        except ValueError as e:
            return self.report(str(e))
        if command not in READ and not messagebox.askokcancel(
            "MilkLinux", "milk " + " ".join(argv[2:])
        ):
            return
        self.report(tr("Running…"))

        def job():
            try:
                result = subprocess.run(
                    argv,
                    stdin=subprocess.DEVNULL,
                    capture_output=True,
                    text=True,
                    errors="replace",
                    check=False,
                )
                self.q.put(f"Exit {result.returncode}\n" + (result.stdout + result.stderr)[-60000:])
            except OSError as e:
                self.q.put(str(e))

        threading.Thread(target=job, daemon=True).start()

    def refresh(self):
        wall, cpu = time.monotonic(), time.process_time()
        ratio = 100 * (cpu - self.prev[1]) / max(wall - self.prev[0], 0.01)
        self.prev = wall, cpu
        for field, value in zip(self.stats, metrics(f"{ratio:.1f}%")):
            field.config(text=value)
        self.w.after(3000, self.refresh)

    def receive(self):
        if not self.q.empty():
            self.report(self.q.get_nowait())
        self.w.after(150, self.receive)


def control(target, page="Overview"):
    try:
        import tkinter as tk
    except ImportError as e:
        raise ValueError("Install python-tkinter in Termux") from e
    cfg = config.read(target.config)
    with xserver(cfg["display"], cfg["dpi"], True):
        window = tk.Tk(screenName=cfg["display"])
        Center(window, target, page)
        window.mainloop()
