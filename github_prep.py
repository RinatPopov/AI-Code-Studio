# Часть №1 | Версия v4.4: Умный сканер проекта, автопоиск главного файла и README.md
import os
import shutil
import subprocess
import customtkinter as ctk
from tkinter import filedialog
from studio_utils import apply_window_branding

SKIP_DIRS = {"_history", "_stable", "__pycache__", "build", "dist", ".git", ".venv", "venv"}
SKIP_EXTS = {".exe", ".spec", ".pyc", ".pyo", ".log"}

def build_gitignore(src_dir: str) -> str:
    files = os.listdir(src_dir) if os.path.exists(src_dir) else []
    has_py = any(f.endswith(".py") for f in files)
    lines = ["# System & IDE", ".DS_Store", "Thumbs.db", ".vscode/", ".idea/", "", "# Local backups & builds", "_history/", "_stable/", "build/", "dist/", "*.exe", "*.spec", "*_config.json"]
    if has_py: lines += ["", "# Python", "__pycache__/", "*.py[cod]", "*.egg-info/", ".venv/", "venv/"]
    return "\n".join(lines) + "\n"

def export_github_pack(src_dir: str, dst_dir: str, md_mode: str, desc: str) -> int:
    os.makedirs(dst_dir, exist_ok=True); copied = 0; py_files = []
    for item in os.listdir(src_dir):
        s_path = os.path.join(src_dir, item)
        if os.path.isdir(s_path) and item not in SKIP_DIRS:
            shutil.copytree(s_path, os.path.join(dst_dir, item), dirs_exist_ok=True); copied += 1
        elif os.path.isfile(s_path) and os.path.splitext(item)[1].lower() not in SKIP_EXTS and not item.endswith("_config.json"):
            shutil.copy2(s_path, os.path.join(dst_dir, item)); copied += 1
            if item.endswith(".py"): py_files.append(item)
    with open(os.path.join(dst_dir, ".gitignore"), "w", encoding="utf-8") as f: f.write(build_gitignore(src_dir))
    proj_name = os.path.basename(os.path.normpath(dst_dir))
    main_py = next((f for f in py_files if "main" in f or "studio" in f or "app" in f), py_files[0] if py_files else "main.py")
    md_txt = f"# {proj_name}\n" if md_mode == "empty" else f"# {proj_name}\n\n{desc or 'Описание проекта.'}\n\n## Запуск\n```bash\(\npython {main_py}\\)n```\n"
    with open(os.path.join(dst_dir, "README.md"), "w", encoding="utf-8") as f: f.write(md_txt)
    return copied


# Часть №2 | Версия v4.4: Окно мастера GitHub с поддержкой RU / EN
GH_TXT = {
    "ru": ("1. Откуда брать проект (исходная папка):", "2. Куда сохранить чистый пакет для GitHub:", "Формат файла README.md:", ["Пустой (заголовок)", "Шаблон с описанием"], "Краткое описание проекта для README.md:", "Собрать и открыть папку", "Открыть Git Bash здесь", "Автоисключение: _history, _stable, dist, build, *.exe, *_config.json", "Обзор..."),
    "en": ("1. Source project folder:", "2. Destination folder for GitHub pack:", "README.md format:", ["Empty (title only)", "Template with description"], "Short project description for README.md:", "Build & Open Folder", "Open Git Bash Here", "Auto-excluded: _history, _stable, dist, build, *.exe, *_config.json", "Browse...")
}

class GitHubPrepWindow(ctk.CTkToplevel):
    def __init__(self, parent, default_src: str = "", default_desc: str = "", on_log=None, lang: str = "ru"):
        super().__init__(parent)
        self.t = GH_TXT.get(lang, GH_TXT["ru"]); self.title("GitHub Release Prep — v4.4"); self.on_log = on_log
        apply_window_branding(self, parent, 650, 500); self.transient(parent); self.grab_set()
        self.bind("<Escape>", lambda e: self.destroy())

        self._row_path(self.t[0], default_src, "src_ent")
        self._row_path(self.t[1], r"D:\GITHUB", "dst_ent")

        opt_f = ctk.CTkFrame(self); opt_f.pack(fill="x", padx=16, pady=6)
        ctk.CTkLabel(opt_f, text=self.t[2], font=("Arial", 12, "bold")).pack(side="left", padx=12, pady=8)
        self.md_sw = ctk.CTkSegmentedButton(opt_f, values=self.t[3]); self.md_sw.set(self.t[3][1]); self.md_sw.pack(side="right", padx=12, pady=8)

        desc_f = ctk.CTkFrame(self); desc_f.pack(fill="x", padx=16, pady=4)
        ctk.CTkLabel(desc_f, text=self.t[4], font=("Arial", 11, "bold")).pack(anchor="w", padx=10, pady=(6, 0))
        self.desc_box = ctk.CTkTextbox(desc_f, height=58, font=("Arial", 12), wrap="word"); self.desc_box.pack(fill="x", padx=10, pady=(2, 8))
        self.desc_box.insert("1.0", default_desc)

        bf = ctk.CTkFrame(self, fg_color="transparent"); bf.pack(fill="x", padx=16, pady=6); bf.columnconfigure((0, 1), weight=1)
        ctk.CTkButton(bf, height=38, fg_color="#2E8B57", font=("Arial", 12, "bold"), text=self.t[5], command=self._run_export).grid(row=0, column=0, padx=6, sticky="ew")
        ctk.CTkButton(bf, height=38, fg_color="#2E5A88", font=("Arial", 12, "bold"), text=self.t[6], command=self._open_bash).grid(row=0, column=1, padx=6, sticky="ew")
        self.st_lbl = ctk.CTkLabel(self, text=self.t[7], font=("Arial", 11), text_color="#8899A6"); self.st_lbl.pack(pady=4)


# Часть №3 | Версия v4.4: Выбор папок, экспорт файлов и запуск Git Bash
    def _row_path(self, label: str, initial: str, attr_name: str):
        f = ctk.CTkFrame(self); f.pack(fill="x", padx=16, pady=6)
        ctk.CTkLabel(f, text=label, font=("Arial", 11, "bold")).pack(anchor="w", padx=10, pady=(6, 0))
        row = ctk.CTkFrame(f, fg_color="transparent"); row.pack(fill="x", padx=10, pady=(2, 8))
        ent = ctk.CTkEntry(row); ent.insert(0, initial); ent.pack(side="left", fill="x", expand=True, padx=(0, 6))
        setattr(self, attr_name, ent)
        ctk.CTkButton(row, text=self.t[8], width=85, command=lambda: self._browse(ent)).pack(side="right")

    def _browse(self, ent):
        folder = filedialog.askdirectory(parent=self)
        if folder: ent.delete(0, "end"); ent.insert(0, folder)

    def _run_export(self):
        src, dst = self.src_ent.get().strip(), self.dst_ent.get().strip()
        if not src or not os.path.exists(src) or not dst: self.st_lbl.configure(text="Invalid folders / Укажите папки!", text_color="#FF5555"); return
        mode = "empty" if self.md_sw.get() == self.t[3][0] else "tpl"
        desc = self.desc_box.get("1.0", "end-1c").strip()
        cnt = export_github_pack(src, dst, mode, desc)
        msg = f"Done / Готово! Files: {cnt} + .gitignore + README.md"
        self.st_lbl.configure(text=msg, text_color="#50C878")
        if self.on_log: self.on_log(f"GitHub Pack -> {dst} ({cnt} files)")
        os.startfile(dst)

    def _open_bash(self):
        dst = self.dst_ent.get().strip()
        bash = next((p for p in [r"C:\Program Files\Git\git-bash.exe", r"C:\Program Files (x86)\Git\git-bash.exe"] if os.path.exists(p)), "")
        if bash and os.path.exists(dst): subprocess.Popen([bash, f"--cd={dst}"])
        else: self.st_lbl.configure(text="Git Bash not found / не найден!", text_color="#FF5555")
