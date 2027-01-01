# Часть №1 | Версия v5.1: Импорты, инициализация окна, шаблоны и модуль GitHub
import os
import sys
import time
import threading
import subprocess
import webbrowser
from datetime import datetime
import customtkinter as ctk
from tkinter import filedialog
from studio_lang import DEFAULT_RULES, TEMPLATES, LANG
from studio_utils import load_json, save_json, DEFAULT_CHROME, DEFAULT_NPP, apply_window_branding, check_python_syntax, VersionVault, extract_code_blocks, merge_code_parts, needs_continuation
from browser_pilot import launch_and_send, grab_page_text, send_error_to_chrome
from github_prep import GitHubPrepWindow

APP_VERSION = "v5.1"
CONFIG_FILE = "studio_config.json"

class AICodeStudioApp(ctk.CTk):
    def __init__(self):
        super().__init__()
        self.cfg = load_json(CONFIG_FILE, {"topic": "", "project_file": "", "chat_url": "https://google.com", "npp_path": DEFAULT_NPP, "chrome_path": DEFAULT_CHROME, "rules": DEFAULT_RULES, "lang": "ru"})
        self.lang = self.cfg.get("lang", "ru"); self.last_error = ""
        if not isinstance(self.cfg.get("rules"), dict): self.cfg["rules"] = dict(DEFAULT_RULES)
        if "custom_templates" not in self.cfg: self.cfg["custom_templates"] = {"ru": dict(TEMPLATES["ru"]), "en": dict(TEMPLATES["en"])}
        ctk.set_appearance_mode("dark"); apply_window_branding(self, None, 840, 780)
        self._build_ui(); self._apply_lang(); self._auto_resize_topic()

    def tr(self, key: str) -> str:
        return LANG.get(self.lang, LANG["ru"]).get(key, key)

# Часть №2 | Версия v5.1: Интерфейс с кнопкой GitHub (RU/EN), полем запроса и логом
    def _build_ui(self):
        hdr = ctk.CTkFrame(self); hdr.pack(fill="x", padx=12, pady=(10, 6))
        self.lbl_title = ctk.CTkLabel(hdr, font=("Arial", 15, "bold"), text_color="#4DA8DA"); self.lbl_title.pack(side="left", padx=10, pady=6)
        self.btn_info = ctk.CTkButton(hdr, width=90, fg_color="#2E5A88", command=self._show_about); self.btn_info.pack(side="right", padx=3)
        self.btn_help = ctk.CTkButton(hdr, width=90, fg_color="#3B6978", command=self._show_help); self.btn_help.pack(side="right", padx=3)
        self.btn_rules = ctk.CTkButton(hdr, width=78, fg_color="#3B6978", command=self._edit_rules); self.btn_rules.pack(side="right", padx=3)
        ctk.CTkButton(hdr, width=72, text="GitHub", fg_color="#238636", font=("Arial", 12, "bold"), command=lambda: GitHubPrepWindow(self, os.path.dirname(self.proj_ent.get().strip()), self.topic_box.get("1.0", "end-1c").strip(), self.log, self.lang)).pack(side="right", padx=3)
        self.lang_sw = ctk.CTkSegmentedButton(hdr, values=["RU", "EN"], width=64, command=self._switch_lang); self.lang_sw.set("EN" if self.lang == "en" else "RU"); self.lang_sw.pack(side="right", padx=3)

        top = ctk.CTkFrame(self); top.pack(fill="x", padx=12, pady=4)
        row_t = ctk.CTkFrame(top, fg_color="transparent"); row_t.pack(fill="x", padx=10, pady=(6, 0))
        self.lbl_topic = ctk.CTkLabel(row_t, font=("Arial", 11, "bold")); self.lbl_topic.pack(side="left")
        self.btn_tpl_mgr = ctk.CTkButton(row_t, width=68, height=24, fg_color="#3B6978", command=self._manage_templates); self.btn_tpl_mgr.pack(side="right", padx=(4, 0))
        self.tpl_menu = ctk.CTkOptionMenu(row_t, width=220, height=24, command=self._apply_template); self.tpl_menu.pack(side="right")
        self.topic_box = ctk.CTkTextbox(top, height=54, font=("Arial", 13), wrap="word"); self.topic_box.insert("1.0", self.cfg.get("topic", ""))
        self.topic_box.pack(fill="x", padx=10, pady=(4, 6)); self.topic_box.bind("<KeyRelease>", lambda e: self._auto_resize_topic())

        self.btn_start_proj = ctk.CTkButton(top, height=38, fg_color="#1F6AA5", font=("Arial", 13, "bold"), command=self._launch_project); self.btn_start_proj.pack(fill="x", padx=10, pady=(2, 8))
        self.lbl_proj = ctk.CTkLabel(top, font=("Arial", 11)); self.lbl_proj.pack(anchor="w", padx=10)
        self.proj_ent = ctk.CTkEntry(top); self.proj_ent.insert(0, self.cfg.get("project_file", "")); self.proj_ent.pack(fill="x", padx=10, pady=(2, 6))
        self.lbl_url = ctk.CTkLabel(top, font=("Arial", 11)); self.lbl_url.pack(anchor="w", padx=10)
        self.url_ent = ctk.CTkEntry(top); self.url_ent.insert(0, self.cfg.get("chat_url", "")); self.url_ent.pack(fill="x", padx=10, pady=(2, 10))

        act_f = ctk.CTkFrame(self); act_f.pack(fill="x", padx=12, pady=4); act_f.columnconfigure((0, 1), weight=1)
        self.btn_grab_all = ctk.CTkButton(act_f, height=36, fg_color="#2E8B57", font=("Arial", 12, "bold"), command=lambda: self._grab_code(False)); self.btn_grab_all.grid(row=0, column=0, padx=6, pady=6, sticky="ew")
        self.btn_grab_part = ctk.CTkButton(act_f, height=36, fg_color="#2B7A78", font=("Arial", 12, "bold"), command=lambda: self._grab_code(True)); self.btn_grab_part.grid(row=0, column=1, padx=6, pady=6, sticky="ew")
        self.btn_test = ctk.CTkButton(act_f, height=34, fg_color="#D97706", font=("Arial", 12, "bold"), command=self._run_test); self.btn_test.grid(row=1, column=0, padx=6, pady=4, sticky="ew")
        self.btn_fix = ctk.CTkButton(act_f, height=34, fg_color="#B22222", font=("Arial", 12, "bold"), command=self._send_error_to_ai); self.btn_fix.grid(row=1, column=1, padx=6, pady=4, sticky="ew")
        self.btn_stable = ctk.CTkButton(act_f, height=32, fg_color="#228B22", command=self._mark_stable); self.btn_stable.grid(row=2, column=0, padx=6, pady=(4, 8), sticky="ew")
        self.btn_rollback = ctk.CTkButton(act_f, height=32, fg_color="#6B4226", command=self._rollback_stable); self.btn_rollback.grid(row=2, column=1, padx=6, pady=(4, 8), sticky="ew")

# Часть №3 | Версия v5.1: Авторасширение строки ввода, чистые шаблоны и цветной лог
    def _auto_resize_topic(self):
        txt = self.topic_box.get("1.0", "end-1c")
        lines = max(2, min(5, sum(max(1, len(line) // 75 + 1) for line in txt.splitlines()) if txt else 2))
        self.topic_box.configure(height=lines * 24 + 8)

    def _switch_lang(self, val: str):
        self.lang = "en" if val == "EN" else "ru"; self.cfg["lang"] = self.lang; save_json(CONFIG_FILE, self.cfg); self._apply_lang()

    def _apply_lang(self, select_tpl: str = ""):
        t_str = f"AI Code Studio v5.1"
        self.title(t_str); self.lbl_title.configure(text=t_str); self.btn_rules.configure(text=self.tr("btn_rules"))
        self.btn_help.configure(text=self.tr("btn_help")); self.btn_info.configure(text=self.tr("btn_info"))
        self.btn_tpl_mgr.configure(text=self.tr("btn_tpl_mgr")); self.lbl_topic.configure(text=self.tr("topic_lbl"))
        self.btn_start_proj.configure(text=self.tr("btn_start_proj")); self.lbl_proj.configure(text=self.tr("proj_lbl"))
        self.lbl_url.configure(text=self.tr("url_lbl")); self.btn_grab_all.configure(text=self.tr("btn_grab_all"))
        self.btn_grab_part.configure(text=self.tr("btn_grab_part")); self.btn_test.configure(text=self.tr("btn_test"))
        self.btn_fix.configure(text=self.tr("btn_fix")); self.btn_stable.configure(text=self.tr("btn_stable"))
        self.btn_rollback.configure(text=self.tr("btn_rollback"))
        new_item = "+ Создать новый шаблон..." if self.lang == "ru" else "+ Create new template..."
        tpl_keys = list(self.cfg["custom_templates"].get(self.lang, {}).keys()) + [new_item]
        self.tpl_menu.configure(values=tpl_keys); self.tpl_menu.set(select_tpl if select_tpl in tpl_keys else tpl_keys[0])
        if not hasattr(self, "status_lbl"):
            self.status_lbl = ctk.CTkLabel(self, font=("Arial", 13, "bold"), text_color="#50C878"); self.status_lbl.pack(anchor="w", padx=16, pady=(4, 2))
            self.log_box = ctk.CTkTextbox(self, font=("Consolas", 14), state="disabled"); self.log_box.pack(fill="both", expand=True, padx=12, pady=(2, 12))
            for tag, col in [("ok", "#50C878"), ("err", "#FF5555"), ("info", "#4DA8DA")]: self.log_box._textbox.tag_config(tag, foreground=col)
        self.status_lbl.configure(text=self.tr("st_ready"))

    def _apply_template(self, choice: str):
        if choice.startswith("+ "): self._manage_templates(force_new=True); return
        val = self.cfg["custom_templates"].get(self.lang, {}).get(choice, "")
        if val: self.topic_box.delete("1.0", "end"); self.topic_box.insert("1.0", val); self._auto_resize_topic()

# Часть №4 | Версия v5.1: Редактор шаблонов без привязки к старым, Правила и Инструкция
    def _modal(self, title: str, w: int, h: int):
        win = ctk.CTkToplevel(self); win.title(title); apply_window_branding(win, self, w, h)
        win.transient(self); win.grab_set(); win.bind("<Escape>", lambda e: win.destroy()); return win

    def _manage_templates(self, force_new: bool = False):
        win = self._modal(self.tr("btn_tpl_mgr"), 560, 350); tpls = self.cfg["custom_templates"][self.lang]
        names = [k for k in tpls.keys() if tpls[k]]
        cb = ctk.CTkComboBox(win, values=names or [""]); cb.pack(fill="x", padx=14, pady=(14, 6))
        tb = ctk.CTkTextbox(win, font=("Arial", 12), wrap="word"); tb.pack(fill="both", expand=True, padx=14, pady=6)
        if force_new: cb.set(""); tb.delete("1.0", "end")
        else: cur = self.tpl_menu.get(); cb.set(cur if cur in names else (names[0] if names else "")); tb.insert("1.0", tpls.get(cb.get(), ""))
        cb.configure(command=lambda c: (tb.delete("1.0", "end"), tb.insert("1.0", tpls.get(c, ""))))
        bf = ctk.CTkFrame(win, fg_color="transparent"); bf.pack(pady=(4, 12))
        def save_t():
            k, v = cb.get().strip(), tb.get("1.0", "end-1c").strip()
            if k and v:
                tpls[k] = v; save_json(CONFIG_FILE, self.cfg); self._apply_lang(k)
                self.topic_box.delete("1.0", "end"); self.topic_box.insert("1.0", v); self._auto_resize_topic(); win.destroy()
        def del_t():
            k = cb.get().strip()
            if k in tpls and tpls[k]: del tpls[k]; save_json(CONFIG_FILE, self.cfg); self._apply_lang(); win.destroy()
        ctk.CTkButton(bf, text="New / Clear", fg_color="#3B6978", command=lambda: (cb.set(""), tb.delete("1.0", "end"))).pack(side="left", padx=6)
        ctk.CTkButton(bf, text="Save / Add", fg_color="#2E8B57", command=save_t).pack(side="left", padx=6)
        ctk.CTkButton(bf, text="Delete", fg_color="#B22222", command=del_t).pack(side="left", padx=6)

    def _edit_rules(self):
        win = self._modal(self.tr("btn_rules"), 560, 340)
        tb = ctk.CTkTextbox(win, font=("Consolas", 12)); tb.pack(fill="both", expand=True, padx=14, pady=14); tb.insert("1.0", self.cfg["rules"].get(self.lang, DEFAULT_RULES[self.lang]))
        ctk.CTkButton(win, text="OK / Save", command=lambda: (self.cfg["rules"].update({self.lang: tb.get("1.0", "end").strip()}), save_json(CONFIG_FILE, self.cfg), win.destroy())).pack(pady=(0, 14))

    def _show_help(self):
        win = self._modal(self.tr("btn_help"), 600, 380)
        tb = ctk.CTkTextbox(win, font=("Arial", 13), wrap="word"); tb.pack(fill="both", expand=True, padx=16, pady=14)
        tb.insert("1.0", self.tr("help_text")); tb.configure(state="disabled"); ctk.CTkButton(win, text="OK / Close [Esc]", command=win.destroy).pack(pady=(0, 14))


# Часть №5 | Версия v5.1: Окно О программе (RU/EN + полные ссылки) и запуск
    def _show_about(self):
        win = self._modal(self.tr("btn_info"), 640, 490)
        ctk.CTkLabel(win, text=self.tr("about_sub"), font=("Arial", 16, "bold"), text_color="#4DA8DA").pack(pady=(14, 2))
        ctk.CTkLabel(win, text=self.tr("about_ver"), font=("Arial", 11), text_color="#AAAAAA").pack(pady=(0, 8))
        c1 = ctk.CTkFrame(win); c1.pack(fill="x", padx=20, pady=4)
        ctk.CTkLabel(c1, text=self.tr("about_author"), font=("Arial", 13, "bold"), text_color="#50C878").pack(anchor="w", padx=12, pady=(8, 4))
        lf = ctk.CTkFrame(c1, fg_color="transparent"); lf.pack(fill="x", padx=10, pady=(0, 8))
        for txt, url in [("GitHub", "https://github.com"), ("YouTube", "https://youtube.com"), ("Telegram", "https://t.me"), ("Email", "mailto:rinatgul@gmail.com")]:
            ctk.CTkButton(lf, text=txt, width=110, height=26, fg_color="#2E5A88", command=lambda u=url: webbrowser.open(u)).pack(side="left", padx=4)
        for title, body in [(self.tr("about_tech_lbl"), self.tr("about_tech")), (self.tr("about_goal_lbl"), self.tr("about_goal"))]:
            card = ctk.CTkFrame(win); card.pack(fill="x", padx=20, pady=4)
            ctk.CTkLabel(card, text=title, font=("Arial", 11, "bold"), text_color="#8899A6").pack(anchor="w", padx=12, pady=(6, 0))
            ctk.CTkLabel(card, text=body, font=("Arial", 12), text_color="#E0E0E0", justify="left", wraplength=570).pack(anchor="w", padx=12, pady=(2, 8))
        ctk.CTkButton(win, text="OK / Close [Esc]", width=160, command=win.destroy).pack(pady=10)

    def _set_clip(self, text: str):
        self.clipboard_clear(); self.clipboard_append(text); self.update()

    def log(self, msg: str, tag: str = ""):
        if not tag: tag = "err" if any(w in msg for w in ("ERROR", "ОШИБКА", "No ")) else ("ok" if any(w in msg for w in ("PASSED", "ЧИСТЫЙ", "VALID", "Stable", "Restored")) else "info")
        self.log_box.configure(state="normal"); self.log_box._textbox.insert("end", f"[{datetime.now().strftime('%H:%M:%S')}] {msg}\n", tag); self.log_box.see("end"); self.log_box.configure(state="disabled")

    def _open_in_npp(self, f_path: str):
        npp = self.cfg.get("npp_path") or DEFAULT_NPP
        if f_path and os.path.exists(f_path) and npp and os.path.exists(npp): subprocess.Popen([npp, f_path])

    def _launch_project(self):
        topic = self.topic_box.get("1.0", "end-1c").strip()
        if not topic: self.log(self.tr("err_no_topic")); return
        self.cfg["topic"] = topic; save_json(CONFIG_FILE, self.cfg); rules_txt = self.cfg["rules"].get(self.lang, DEFAULT_RULES[self.lang])
        self._set_clip(f"{topic}\n\nRules / Правила:\n{rules_txt}")
        sw, sh = self.winfo_screenwidth() // 2, self.winfo_screenheight() - 40; self.geometry(f"{sw}x{sh - 30}+{sw}+0")
        threading.Thread(target=launch_and_send, args=(self.cfg.get("chrome_path") or DEFAULT_CHROME, sw, sh, lambda: self.after(0, self._ask_project_path)), daemon=True).start()


# Часть №6 | Версия v5.1: Тихая потоковая запись, открытие редактора в финале и тест
    def _ask_project_path(self):
        try:
            url = self.clipboard_get().strip()
            if url.startswith("http"): self.url_ent.delete(0, "end"); self.url_ent.insert(0, url); self.cfg["chat_url"] = url
        except Exception: pass
        save_path = filedialog.asksaveasfilename(parent=self, initialfile="new_project.py", defaultextension=".py", filetypes=[("Python", "*.py")])
        if not save_path: return
        self.proj_ent.delete(0, "end"); self.proj_ent.insert(0, save_path); self.cfg["project_file"] = save_path; save_json(CONFIG_FILE, self.cfg)
        if not os.path.exists(save_path): open(save_path, "w", encoding="utf-8").write("# Новый проект\n")
        self.status_lbl.configure(text=self.tr("st_proj_ok")); self.log(f"Project: {save_path}"); self._open_in_npp(save_path)

    def _save_blocks_now(self, f_path: str, blocks: list, open_editor: bool = False):
        VersionVault.save_snapshot(f_path); old_txt = open(f_path, "r", encoding="utf-8").read() if os.path.exists(f_path) else ""
        final_code = merge_code_parts(old_txt, blocks); open(f_path, "w", encoding="utf-8").write(final_code)
        ok, err = check_python_syntax(final_code); st = self.tr("st_syn_ok") if ok else self.tr("st_syn_err").format(err)
        self.after(0, lambda: (self.status_lbl.configure(text=st, text_color="#50C878" if ok else "#FF5555"), self.log(st), self._open_in_npp(f_path) if open_editor else None))

    def _grab_code(self, from_clip_only: bool):
        f_path = self.proj_ent.get().strip()
        if not f_path: return
        sw, sh = self.winfo_screenwidth() // 2, self.winfo_screenheight() - 40
        def worker():
            for step in range(15):
                prev, raw = "", ""
                for _ in range(14 if not from_clip_only else 1):
                    if not from_clip_only: grab_page_text(sw, sh)
                    try: raw = self.clipboard_get()
                    except Exception: raw = ""
                    if from_clip_only or (len(raw) > 150 and raw == prev and (extract_code_blocks(raw) or needs_continuation(raw))): break
                    prev = raw; time.sleep(1.5)
                blocks, more = extract_code_blocks(raw), (not from_clip_only and needs_continuation(raw))
                if blocks: self._save_blocks_now(f_path, blocks, open_editor=not more)
                if more:
                    self.after(0, lambda s=step+1: self.log(f"Part saved -> Auto-continue [ДАЛЬШЕ] {s}/15..."))
                    self.after(0, lambda: self._set_clip("дальше")); time.sleep(0.2); send_error_to_chrome(sw, sh); time.sleep(2.5); continue
                if not blocks: self.after(0, lambda: self.log("No Python code found!"))
                return
        threading.Thread(target=worker, daemon=True).start()

    def _run_test(self):
        f_path = self.proj_ent.get().strip()
        if not f_path or not os.path.exists(f_path): return
        def worker():
            py_cmd = "python" if getattr(sys, "frozen", False) else sys.executable
            res = subprocess.run([py_cmd, f_path], capture_output=True, text=True)
            if res.returncode == 0: self.last_error = ""; self.log("TEST PASSED (Exit Code 0)")
            else: self.last_error = "\n".join(res.stderr.strip().splitlines()[-15:]); self.log(f"TEST ERROR:\n{self.last_error}")
        threading.Thread(target=worker, daemon=True).start()

    def _send_error_to_ai(self):
        if not self.last_error: self.log("No error captured."); return
        self._set_clip(self.tr("fix_prompt").format(self.last_error)); send_error_to_chrome(self.winfo_screenwidth() // 2, self.winfo_screenheight() - 40); self.log("Error sent to Chrome!")

    def _mark_stable(self):
        if VersionVault.save_stable(self.proj_ent.get().strip()): self.log("Stable saved in _stable/")

    def _rollback_stable(self):
        f_path = self.proj_ent.get().strip()
        if VersionVault.rollback_stable(f_path): self.log("Restored from _stable/"); self._open_in_npp(f_path)

if __name__ == "__main__":
    AICodeStudioApp().mainloop()
