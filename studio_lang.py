# Часть №1 | Версия v4.4: Правила генерации (RU/EN) и базовые шаблоны запросов
DEFAULT_RULES = {
    "ru": (
        "дать название имени файла программы (на английском с расширением .py), "
        "код выкладывать строго по частям и строго по 30 строк можно меньше, "
        "изменение версии программы при каждом изменении, в каждой части делать "
        "в начале кода комментарий что часть 1 и т.д. и добавить название, "
        "если в какой то части произошло изменение выкладывать всю часть целиком, "
        "остальные номера версий буду исправлять сам глобально в редакторе, "
        "если есть продолжение в самом конце ответа напиши слово [ДАЛЬШЕ], "
        "а когда весь код выдан полностью в самом конце напиши слово [КОНЕЦ]."
    ),
    "en": (
        "provide an English filename with .py extension, output code strictly in parts "
        "of up to 30 lines (or fewer), increment version on every change, start each part "
        "with a comment like '# Part 1: Title', if any part changes output that entire part "
        "in full (I will update other version numbers globally in my editor), write [ДАЛЬШЕ] "
        "at the very end if more parts follow, and write [КОНЕЦ] when all code is complete."
    )
}

TEMPLATES = {
    "ru": {
        "Выбрать шаблон...": "",
        "GUI программа HELLO!": "создать программу на питоне с красивым графическим интерфейсом - программа HELLO! с полем вывода внутри окна программы, программа должна запускаться в центре экрана",
        "Конвертер / Утилита с вкладками": "создать современную утилиту на Python (CustomTkinter) с 2 вкладками, выбором файла, прогресс-баром, логом событий и запуском строго по центру экрана",
        "Парсер / Автоматизация файлов": "написать программу на Python с GUI (CustomTkinter) для пакетной обработки файлов в выбранной папке с отчетом и сохранением настроек в JSON"
    },
    "en": {
        "Select template...": "",
        "GUI App HELLO!": "create a Python program with a modern CustomTkinter GUI - HELLO! app with an output box inside the window, centered on screen at startup",
        "Tabbed Utility Tool": "create a modern Python CustomTkinter utility with 2 tabs, file picker, progress bar, event log, and centered startup window",
        "Batch File Automator": "write a Python GUI app (CustomTkinter) for batch file processing in a selected folder with report output and JSON config"
    }
}


# Часть №2 | Версия v4.4: Словарь локализации интерфейса (Русский язык)
LANG = {
    "ru": {
        "title": "AI Code Studio v4.4", "topic_lbl": "1. Запрос на создание программы (или выберите шаблон):",
        "proj_lbl": "2. Путь к файлу проекта (.py):", "url_lbl": "3. Адресная строка чата (URL):",
        "btn_rules": "Правила", "btn_help": "Инструкция", "btn_info": "О программе", "btn_tpl_mgr": "+ / Ред.",
        "btn_start_proj": "ЗАПУСТИТЬ ПРОЕКТ", "btn_grab_all": "Забрать из Chrome",
        "btn_grab_part": "Вставить из буфера", "btn_test": "Запустить тест",
        "btn_fix": "Отправить ошибку в ИИ", "btn_stable": "Зафиксировать Stable",
        "btn_rollback": "Откат к Stable", "st_ready": "Готов к запуску нового проекта",
        "st_wait_ai": "Отправлено в Chrome. Жду ответ ИИ...", "st_proj_ok": "Проект создан и открыт в Notepad++!",
        "err_no_topic": "Введите запрос в Строку 1!", "st_syn_ok": "Синтаксис Python: ЧИСТЫЙ",
        "st_syn_err": "ОШИБКА СИНТАКСИСА: {}",
        "fix_prompt": "При запуске скрипта возникла ошибка:\n{}\n\nИсправь только изменённую часть целиком (до 30 строк).",
        "about_author": "Автор проекта: Попов Ринат Рашитович", "about_tech_lbl": "Техническая информация:", "about_goal_lbl": "Назначение:",
        "about_sub": "AI Code Studio — Интеллектуальная среда автосборки кода",
        "about_ver": "Версия: 4.4 Pro (Auto-Loop & AST Guard) | Дата: 31.12.2026",
        "about_tech": "Разработано на Python 3 (CustomTkinter, Win32 API, PyAutoGUI, AST) для автоматизации генерации, пошаговой сборки и тестирования кода в связке с Google AI Mode и Notepad++.",
        "about_goal": "Автоматический запуск чата ИИ, дочитывание многочастного кода по маркерам [ДАЛЬШЕ]/[КОНЕЦ], контроль синтаксиса, резервные копии (_history/_stable) и перехват ошибок.",
        "help_text": "1. Введите задачу в Строку 1, выберите шаблон или создайте свой кнопкой «+ / Ред.».\n2. Нажмите «ЗАПУСТИТЬ ПРОЕКТ» — слева откроется Chrome с запросом, а студия попросит указать имя нового .py файла.\n3. Дождитесь первой части кода в браузере и нажмите «Забрать из Chrome» — студия сама отправит «дальше» до метки [КОНЕЦ] и соберёт весь файл.\n4. Нажмите «Запустить тест» для проверки. При ошибке нажмите «Отправить ошибку в ИИ».\n5. Удачный код закрепите кнопкой «Зафиксировать Stable»."
    },


# Часть №3 | Версия v4.4: Словарь локализации интерфейса (Английский язык)
    "en": {
        "title": "AI Code Studio v4.4", "topic_lbl": "1. Program request (or pick a template):",
        "proj_lbl": "2. Project file path (.py):", "url_lbl": "3. Chat URL:",
        "btn_rules": "Rules", "btn_help": "Guide", "btn_info": "About", "btn_tpl_mgr": "+ / Edit",
        "btn_start_proj": "LAUNCH PROJECT", "btn_grab_all": "Grab from Chrome",
        "btn_grab_part": "Paste from Clipboard", "btn_test": "Run Test",
        "btn_fix": "Send Error to AI", "btn_stable": "Mark Stable",
        "btn_rollback": "Rollback Stable", "st_ready": "Ready to launch a new project",
        "st_wait_ai": "Sent to Chrome. Waiting for AI reply...", "st_proj_ok": "Project saved and opened in Notepad++!",
        "err_no_topic": "Enter your request in Line 1!", "st_syn_ok": "Python Syntax: VALID",
        "st_syn_err": "SYNTAX ERROR: {}",
        "fix_prompt": "Running the script raised an error:\n{}\n\nFix only the changed part in full (up to 30 lines).",
        "about_author": "Project Author: Rinat Popov", "about_tech_lbl": "Technical Information:", "about_goal_lbl": "Purpose:",
        "about_sub": "AI Code Studio — Intelligent Automated Code Builder",
        "about_ver": "Version: 4.4 Pro (Auto-Loop & AST Guard) | Date: 31.12.2026",
        "about_tech": "Built with Python 3 (CustomTkinter, Win32 API, PyAutoGUI, AST) to automate AI code generation, multi-part assembly, and testing with Google AI Mode and Notepad++.",
        "about_goal": "Automates AI chat launch, multi-part code fetching via [ДАЛЬШЕ]/[КОНЕЦ] tags, syntax verification, version snapshots (_history/_stable), and error loop.",
        "help_text": "1. Enter your task in Line 1, pick a template, or add your own via «+ / Edit».\n2. Click «LAUNCH PROJECT» — Chrome opens on the left with your prompt, and you choose the new .py filename.\n3. Once the first part appears in Chrome, click «Grab from Chrome» — Studio auto-sends «дальше» until [КОНЕЦ] and merges all parts.\n4. Click «Run Test» to verify. If an error occurs, click «Send Error to AI».\n5. Save working builds with «Mark Stable»."
    }
}
