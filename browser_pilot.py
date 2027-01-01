# Часть №1 | Версия v5.0: Сборка URL Режима ИИ без обрезки и безопасные клики
import os
import time
import ctypes
import subprocess
import pyautogui

AI_URL = "https://www.google.com/" + "search?udm=50"

def win_hotkey(vk_key: int):
    u = ctypes.windll.user32
    u.keybd_event(0x11, 0, 0, 0); u.keybd_event(vk_key, 0, 0, 0); time.sleep(0.05)
    u.keybd_event(vk_key, 0, 2, 0); u.keybd_event(0x11, 0, 2, 0)

def launch_and_send(chrome_path: str, sw: int, sh: int, on_url_ready):
    subprocess.Popen([chrome_path, "--window-position=0,0", f"--window-size={sw},{sh}", AI_URL], cwd=os.path.dirname(chrome_path))
    time.sleep(3.8); pyautogui.click(sw // 2, int(sh * 0.52)); time.sleep(0.3)
    win_hotkey(0x56); time.sleep(0.4); pyautogui.press("enter"); time.sleep(2.5)
    pyautogui.press("f6"); time.sleep(0.2); pyautogui.hotkey("ctrl", "insert"); time.sleep(0.3); on_url_ready()

def grab_page_text(sw: int, sh: int):
    pyautogui.click(int(sw * 0.85), int(sh * 0.22)); time.sleep(0.15)
    win_hotkey(0x41); time.sleep(0.15); win_hotkey(0x43); time.sleep(0.2)
    pyautogui.press("right")

def send_error_to_chrome(sw: int, sh: int):
    pyautogui.click(int(sw * 0.85), int(sh * 0.22)); time.sleep(0.15); pyautogui.press("end"); time.sleep(0.25)
    pyautogui.click(int(sw * 0.6), int(sh * 0.88)); time.sleep(0.25)
    win_hotkey(0x56); time.sleep(0.3); pyautogui.press("enter")
