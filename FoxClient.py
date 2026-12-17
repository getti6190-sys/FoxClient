import json
import os
import tkinter as tk
from tkinter import ttk, messagebox, filedialog
from pathlib import Path

APP_DIR = Path(os.getenv("APPDATA", str(Path.home()))) / "FoxClient"
PROFILES_DIR = APP_DIR / "profiles"
CONFIG = APP_DIR / "config.json"
APP_DIR.mkdir(parents=True, exist_ok=True)
PROFILES_DIR.mkdir(parents=True, exist_ok=True)

DEFAULTS = {
    "accent": "#ff83b7", "menu_scale": 100,
    "show_fps": True, "show_clock": True, "show_status": True,
    "profile": "Default"
}
BG = "#100e16"
PANEL = "#191620"
PANEL2 = "#211b29"
TEXT = "#f6edf3"
MUTED = "#a99baa"
PINK = "#ff83b7"
PINK_DARK = "#59364e"

class FoxClient(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("FoxClient")
        self.geometry("900x610")
        self.minsize(820, 560)
        self.configure(bg=BG)
        self.data = DEFAULTS.copy()
        self.load_config()
        self.accent = self.data.get("accent", PINK)
        self._style()
        self._build()
        self.show_page("Общие")

    def _style(self):
        s = ttk.Style(self)
        s.theme_use("clam")
        s.configure("TFrame", background=PANEL)
        s.configure("TLabel", background=PANEL, foreground=TEXT, font=("Segoe UI", 10))
        s.configure("Title.TLabel", background=BG, foreground=self.accent, font=("Segoe UI Semibold", 25))
        s.configure("Sub.TLabel", background=BG, foreground=MUTED, font=("Segoe UI", 9))
        s.configure("Head.TLabel", background=PANEL, foreground=self.accent, font=("Segoe UI Semibold", 16))
        s.configure("Muted.TLabel", background=PANEL, foreground=MUTED, font=("Segoe UI", 9))
        s.configure("TButton", background=PINK_DARK, foreground="white", borderwidth=0, padding=(13, 9), font=("Segoe UI Semibold", 9))
        s.map("TButton", background=[("active", "#754764"), ("pressed", "#43283d")])
        s.configure("Nav.TButton", background=PANEL2, foreground=TEXT, anchor="w", padding=(14, 11))
        s.map("Nav.TButton", background=[("active", "#352638")])
        s.configure("TCheckbutton", background=PANEL, foreground=TEXT, font=("Segoe UI", 10))
        s.map("TCheckbutton", background=[("active", PANEL)])
        s.configure("TEntry", fieldbackground=PANEL2, foreground=TEXT, insertcolor=TEXT, borderwidth=0, padding=9)
        s.configure("Horizontal.TScale", background=PANEL)

    def _build(self):
        header = tk.Frame(self, bg=BG)
        header.pack(fill="x", padx=28, pady=(22, 18))
        ttk.Label(header, text="FoxClient", style="Title.TLabel").pack(anchor="w")
        ttk.Label(header, text="PERSONAL SETTINGS  •  PROFILE MANAGER", style="Sub.TLabel").pack(anchor="w", pady=(2, 0))

        body = tk.Frame(self, bg=BG)
        body.pack(fill="both", expand=True, padx=28, pady=(0, 16))
        self.sidebar = tk.Frame(body, bg=PANEL, width=190)
        self.sidebar.pack(side="left", fill="y")
        self.sidebar.pack_propagate(False)
        tk.Label(self.sidebar, text="FOX  /  MENU", bg=PANEL, fg=self.accent,
                 font=("Segoe UI Semibold", 10)).pack(anchor="w", padx=18, pady=(22, 16))
        self.nav_buttons = {}
        for name in ("Общие", "Внешний вид", "Профили", "О программе"):
            b = ttk.Button(self.sidebar, text="   " + name, style="Nav.TButton",
                           command=lambda n=name: self.show_page(n))
            b.pack(fill="x", padx=10, pady=3)
            self.nav_buttons[name] = b
        self.content = tk.Frame(body, bg=PANEL)
        self.content.pack(side="left", fill="both", expand=True, padx=(14, 0))
        self.status = tk.StringVar(value="Готово")
        footer = tk.Frame(self, bg=BG)
        footer.pack(fill="x", padx=30, pady=(0, 14))
        tk.Label(footer, textvariable=self.status, bg=BG, fg=MUTED, font=("Segoe UI", 9)).pack(side="left")
        tk.Label(footer, text="Standalone app • no game injection", bg=BG, fg="#766a79",
                 font=("Segoe UI", 8)).pack(side="right")

    def clear_content(self):
        for w in self.content.winfo_children():
            w.destroy()

    def heading(self, title, subtitle):
        ttk.Label(self.content, text=title, style="Head.TLabel").pack(anchor="w", padx=26, pady=(25, 4))
        ttk.Label(self.content, text=subtitle, style="Muted.TLabel").pack(anchor="w", padx=26, pady=(0, 22))

    def show_page(self, page):
        self.clear_content()
        self.status.set(page)
        if page == "Общие":
            self.heading("Основные настройки", "Управляй параметрами своего профиля.")
            self.fps = tk.BooleanVar(value=self.data.get("show_fps", True))
            self.clock = tk.BooleanVar(value=self.data.get("show_clock", True))
            self.status_hud = tk.BooleanVar(value=self.data.get("show_status", True))
            for label, var in (("Показывать FPS в профиле", self.fps),
                               ("Показывать часы в профиле", self.clock),
                               ("Показывать статус профиля", self.status_hud)):
                ttk.Checkbutton(self.content, text=label, variable=var).pack(anchor="w", padx=28, pady=9)
            ttk.Label(self.content, text="Масштаб интерфейса", style="TLabel").pack(anchor="w", padx=28, pady=(24, 6))
            self.scale = tk.IntVar(value=int(self.data.get("menu_scale", 100)))
            row = tk.Frame(self.content, bg=PANEL)
            row.pack(fill="x", padx=28)
            ttk.Scale(row, from_=80, to=130, variable=self.scale, orient="horizontal").pack(side="left", fill="x", expand=True)
            self.scale_label = tk.Label(row, text=f"{self.scale.get()}%", bg=PANEL, fg=self.accent, width=6)
            self.scale_label.pack(side="right", padx=(12, 0))
            self.scale.trace_add("write", lambda *_: self.scale_label.config(text=f"{self.scale.get()}%"))
            ttk.Button(self.content, text="Сохранить настройки", command=self.save_config).pack(anchor="w", padx=28, pady=28)
        elif page == "Внешний вид":
            self.heading("Внешний вид", "Настрой цвета и оформление приложения.")
            ttk.Label(self.content, text="Акцентный цвет", style="TLabel").pack(anchor="w", padx=28, pady=(0, 10))
            self.color = tk.StringVar(value=self.accent)
            for name, value in (("Rose Pink", "#ff83b7"), ("Violet", "#b99aff"), ("Ice Blue", "#83cfff")):
                ttk.Radiobutton if False else None
                tk.Radiobutton(self.content, text=name, value=value, variable=self.color,
                               bg=PANEL, fg=TEXT, selectcolor=PANEL2, activebackground=PANEL,
                               activeforeground=TEXT, font=("Segoe UI", 10)).pack(anchor="w", padx=28, pady=5)
            ttk.Button(self.content, text="Применить цвет", command=self.apply_color).pack(anchor="w", padx=28, pady=22)
            tk.Label(self.content, text="Изменения сохраняются в локальном конфиге.",
                     bg=PANEL, fg=MUTED, font=("Segoe UI", 9)).pack(anchor="w", padx=28)
        elif page == "Профили":
            self.heading("Профили", "Создавай отдельные наборы настроек и переключайся между ними.")
            row = tk.Frame(self.content, bg=PANEL)
            row.pack(fill="x", padx=28)
            self.profile_name = tk.StringVar(value=self.data.get("profile", "Default"))
            ttk.Entry(row, textvariable=self.profile_name).pack(side="left", fill="x", expand=True)
            ttk.Button(row, text="Сохранить профиль", command=self.save_profile).pack(side="left", padx=(10, 0))
            ttk.Button(self.content, text="Загрузить выбранный", command=self.load_profile).pack(anchor="w", padx=28, pady=(14, 8))
            ttk.Button(self.content, text="Удалить профиль", command=self.delete_profile).pack(anchor="w", padx=28, pady=4)
            ttk.Button(self.content, text="Экспорт JSON", command=self.export_profile).pack(anchor="w", padx=28, pady=(18, 4))
            ttk.Button(self.content, text="Импорт JSON", command=self.import_profile).pack(anchor="w", padx=28, pady=4)
            self.profile_list = tk.Listbox(self.content, bg=PANEL2, fg=TEXT, selectbackground=PINK_DARK,
                                           relief="flat", borderwidth=0, font=("Segoe UI", 10), height=6)
            self.profile_list.pack(fill="both", expand=True, padx=28, pady=(14, 20))
            self.refresh_profiles()
        else:
            self.heading("О FoxClient", "Локальный менеджер настроек и профилей.")
            tk.Label(self.content, text="FoxClient", bg=PANEL, fg=self.accent,
                     font=("Segoe UI Semibold", 22)).pack(anchor="w", padx=28, pady=(8, 5))
            tk.Label(self.content, text="Версия 1.0.0\n\nПриложение хранит настройки и профили на этом компьютере.\nОно не внедряется в Standoff 2, не читает память игры\nи не изменяет игровой процесс.",
                     justify="left", bg=PANEL, fg=TEXT, font=("Segoe UI", 10)).pack(anchor="w", padx=28, pady=8)

    def current_data(self):
        d = self.data.copy()
        if hasattr(self, "fps"): d["show_fps"] = self.fps.get()
        if hasattr(self, "clock"): d["show_clock"] = self.clock.get()
        if hasattr(self, "status_hud"): d["show_status"] = self.status_hud.get()
        if hasattr(self, "scale"): d["menu_scale"] = int(self.scale.get())
        d["accent"] = self.accent
        return d

    def save_config(self):
        self.data = self.current_data()
        self.data["profile"] = getattr(self, "profile_name", tk.StringVar(value=self.data.get("profile", "Default"))).get().strip() or "Default"
        CONFIG.write_text(json.dumps(self.data, ensure_ascii=False, indent=2), encoding="utf-8")
        self.status.set("Настройки сохранены")
        messagebox.showinfo("FoxClient", "Настройки сохранены.")

    def apply_color(self):
        self.accent = self.color.get()
        self.data["accent"] = self.accent
        self._style()
        self.status.set("Цвет интерфейса применён")
        self.show_page("Внешний вид")

    def refresh_profiles(self):
        self.profile_list.delete(0, "end")
        for p in sorted(PROFILES_DIR.glob("*.json")):
            self.profile_list.insert("end", p.stem)
        if self.profile_name.get() in self.profile_list.get(0, "end"):
            idx = self.profile_list.get(0, "end").index(self.profile_name.get())
            self.profile_list.selection_set(idx)

    def selected_profile(self):
        sel = self.profile_list.curselection()
        return self.profile_list.get(sel[0]) if sel else self.profile_name.get().strip()

    def save_profile(self):
        name = self.profile_name.get().strip()
        if not name or any(c in name for c in '\\/:*?"<>|'):
            messagebox.showerror("FoxClient", "Введи корректное имя профиля.")
            return
        self.data = self.current_data()
        self.data["profile"] = name
        (PROFILES_DIR / f"{name}.json").write_text(json.dumps(self.data, ensure_ascii=False, indent=2), encoding="utf-8")
        CONFIG.write_text(json.dumps(self.data, ensure_ascii=False, indent=2), encoding="utf-8")
        self.refresh_profiles()
        self.status.set(f"Профиль «{name}» сохранён")

    def load_profile(self):
        name = self.selected_profile()
        path = PROFILES_DIR / f"{name}.json"
        if not path.exists():
            messagebox.showwarning("FoxClient", "Сначала выбери существующий профиль.")
            return
        self.data = json.loads(path.read_text(encoding="utf-8"))
        CONFIG.write_text(json.dumps(self.data, ensure_ascii=False, indent=2), encoding="utf-8")
        self.profile_name.set(name)
        self.status.set(f"Загружен профиль «{name}»")
        self.show_page("Общие")

    def delete_profile(self):
        name = self.selected_profile()
        path = PROFILES_DIR / f"{name}.json"
        if path.exists() and messagebox.askyesno("FoxClient", f"Удалить профиль «{name}»?"):
            path.unlink()
            self.refresh_profiles()
            self.status.set("Профиль удалён")

    def export_profile(self):
        name = self.selected_profile() or "FoxClient"
        path = filedialog.asksaveasfilename(defaultextension=".json", initialfile=f"{name}.json",
                                            filetypes=[("JSON profile", "*.json")])
        if path:
            Path(path).write_text(json.dumps(self.current_data(), ensure_ascii=False, indent=2), encoding="utf-8")
            self.status.set("Профиль экспортирован")

    def import_profile(self):
        path = filedialog.askopenfilename(filetypes=[("JSON profile", "*.json")])
        if not path: return
        try:
            data = json.loads(Path(path).read_text(encoding="utf-8"))
            self.data.update({k: v for k, v in data.items() if k in DEFAULTS})
            name = str(self.data.get("profile", "Imported"))
            (PROFILES_DIR / f"{name}.json").write_text(json.dumps(self.data, ensure_ascii=False, indent=2), encoding="utf-8")
            self.profile_name.set(name)
            self.refresh_profiles()
            self.status.set("Профиль импортирован")
        except Exception as e:
            messagebox.showerror("FoxClient", f"Не удалось импортировать файл: {e}")

    def load_config(self):
        try:
            if CONFIG.exists():
                self.data.update(json.loads(CONFIG.read_text(encoding="utf-8")))
        except Exception:
            pass

if __name__ == "__main__":
    FoxClient().mainloop()
