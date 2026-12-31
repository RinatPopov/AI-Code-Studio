# Часть №1 | Версия v4.4: Утилиты JSON, иконка (включая EXE), центрирование и AST
import os
import re
import ast
import sys
import json
import ctypes
import shutil
from datetime import datetime

def load_json(path: str, default: dict) -> dict:
    if os.path.exists(path):
        with open(path, "r", encoding="utf-8") as f: return json.load(f)
    return default

def save_json(path: str, data: dict):
    with open(path, "w", encoding="utf-8") as f: json.dump(data, f, ensure_ascii=False, indent=2)

def find_exe(candidates: list) -> str:
    return next((p for p in candidates if p and os.path.exists(p)), "")

DEFAULT_CHROME = find_exe([r"C:\Program Files\Google\Chrome\Application\chrome.exe", r"C:\Program Files (x86)\Google\Chrome\Application\chrome.exe", os.path.expandvars(r"%LOCALAPPDATA%\Google\Chrome\Application\chrome.exe")])
DEFAULT_NPP = find_exe([r"C:\Program Files\Notepad++\notepad++.exe", r"C:\Program Files (x86)\Notepad++\notepad++.exe"])
_BASE_DIR = getattr(sys, "_MEIPASS", os.path.dirname(os.path.abspath(__file__)))
ICON_PATH = find_exe([os.path.join(_BASE_DIR, "icon_R_bright.ico"), os.path.join(os.path.dirname(os.path.abspath(__file__)), "icon_R_bright.ico"), "icon_R_bright.ico"])

def apply_window_branding(win, parent=None, w: int = 0, h: int = 0):
    try: ctypes.windll.shell32.SetCurrentProcessExplicitAppUserModelID("RinatPopov.AICodeStudio.4.4")
    except Exception: pass
    if ICON_PATH: win.after(50, lambda: win.iconbitmap(ICON_PATH))
    if w and h:
        win.update_idletasks()
        x = (parent.winfo_x() + (parent.winfo_width() - w) // 2) if parent else (win.winfo_screenwidth() - w) // 2
        y = (parent.winfo_y() + (parent.winfo_height() - h) // 2) if parent else (win.winfo_screenheight() - h) // 2
        win.geometry(f"{w}x{h}+{max(0, x)}+{max(0, y)}")

def check_python_syntax(code: str) -> tuple[bool, str]:
    try: ast.parse(code); return True, "OK"
    except SyntaxError as e: return False, f"Line {e.lineno}: {e.msg}"

# Часть №2 | Версия v4.4: Менеджер страховки версий (_history и _stable)
class VersionVault:
    @staticmethod
    def _ensure_dirs(target_file: str):
        base = os.path.dirname(os.path.abspath(target_file))
        h_dir, s_dir = os.path.join(base, "_history"), os.path.join(base, "_stable")
        os.makedirs(h_dir, exist_ok=True); os.makedirs(s_dir, exist_ok=True)
        return h_dir, s_dir

    @classmethod
    def save_snapshot(cls, target_file: str) -> str:
        if not os.path.exists(target_file): return ""
        h_dir, _ = cls._ensure_dirs(target_file)
        name, ext = os.path.splitext(os.path.basename(target_file))
        dst = os.path.join(h_dir, f"{name}_{datetime.now().strftime('%Y%m%d_%H%M%S')}{ext}")
        shutil.copy2(target_file, dst); return dst

    @classmethod
    def save_stable(cls, target_file: str) -> str:
        if not os.path.exists(target_file): return ""
        _, s_dir = cls._ensure_dirs(target_file)
        dst = os.path.join(s_dir, f"{os.path.basename(target_file)}.stable")
        shutil.copy2(target_file, dst); return dst

    @classmethod
    def rollback_stable(cls, target_file: str) -> bool:
        _, s_dir = cls._ensure_dirs(target_file)
        src = os.path.join(s_dir, f"{os.path.basename(target_file)}.stable")
        if os.path.exists(src): cls.save_snapshot(target_file); shutil.copy2(src, target_file); return True
        return False

# Часть №3 | Версия v4.4: Приоритет маркера [ДАЛЬШЕ] над [КОНЕЦ] и парсер блоков
def needs_continuation(text: str) -> bool:
    head = re.split(r"Задайте вопрос|Ask a follow-up", text, maxsplit=1)[0]
    tail = head[-400:].lower()
    if "[дальше]" in tail: return True
    if "[конец]" in tail: return False
    return bool(re.search(r"напишите\s*[«\"']?(?:продолжай|продолжить|дальше|часть\s*\d+|continue)|выдал\s+следующую|next\s+part", tail))

def extract_code_blocks(text: str) -> list[str]:
    clean_text = re.split(r"Задайте вопрос|Ask a follow-up|Все потоки|© 2006", text, maxsplit=1)[0]
    blocks = re.findall(r"```(?:python|py)?\s*\n(.*?)```", clean_text, re.DOTALL | re.IGNORECASE)
    if blocks: return [b.strip() for b in blocks if b.strip()]
    stops = r"(?=\n\s*(?:Используйте код|Use code with caution|Напишите|\[ДАЛЬШЕ\]|\[КОНЕЦ\]|Видео|Все|Режим ИИ|Теперь|После|Запустите|Если\s+нужно|#[^\n]*?(?:Часть|Part)\s*№?\s*\d+)|\Z)"
    page_blocks = re.findall(r"(?im)^(#[^\n]*?(?:Часть|Part)\s*№?\s*\d+[^\n]*\n.*?)" + stops, clean_text, re.DOTALL)
    return [b.strip() for b in page_blocks if b.strip()]

def split_into_parts(code: str) -> dict:
    pattern = re.compile(r"(?im)^(#[^\n]*?(?:Часть|Part)\s*№?\s*(\d+)[^\n]*\n)")
    matches = list(pattern.finditer(code))
    if not matches: return {}
    parts = {}
    for i, m in enumerate(matches):
        num, start = int(m.group(2)), m.start()
        end = matches[i + 1].start() if i + 1 < len(matches) else len(code)
        parts[num] = code[start:end].rstrip() + "\n"
    return parts

def merge_code_parts(old_code: str, new_blocks: list[str]) -> str:
    combined_new = "\n\n".join(new_blocks).strip()
    clean_old = "" if old_code.strip() == "# Новый проект" else old_code.strip()
    if not clean_old: return combined_new + "\n"
    new_parts, old_parts = split_into_parts(combined_new), split_into_parts(clean_old)
    if new_parts and old_parts:
        old_parts.update(new_parts); return "\n".join(old_parts[k] for k in sorted(old_parts.keys()))
    return clean_old + "\n" if combined_new in clean_old else f"{clean_old}\n\n{combined_new}\n"
