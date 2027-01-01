# AI Code Studio v5.1
## Скриншот интерфейса / Interface Screenshot
![AI Code Studio v5.1](images/screenshots.png)


Десктопная утилита на Python (`CustomTkinter`) для автоматизации разработки программ в связке с веб-чатом Google AI Mode и текстовым редактором (Notepad++ / Блокнот).

*Desktop Python (`CustomTkinter`) utility to automate AI-assisted code generation, multi-part assembly via `[ДАЛЬШЕ]`/`[КОНЕЦ]` tags, AST syntax validation, and version snapshots.*

---

## Возможности / Features
- **Автозапуск браузера с промптом**: открывает Google AI Mode на левой половине экрана и вставляет задачу вместе с правилами генерации.
- **Умный автоцикл дочитывания**: автоматически отправляет команду продолжения при наличии метки `[ДАЛЬШЕ]` до получения `[КОНЕЦ]`.
- **Пошаговая сборка кода**: парсит блоки по заголовкам `# Часть N` и обновляет только изменённые фрагменты без затирания остального файла.
- **Контроль синтаксиса AST и страховка версий**: проверяет код через `ast.parse()` перед записью, сохраняет историю правок в `_history/` и рабочие релизы в `_stable/`.
- **Тестирование и цикл исправления ошибок**: запускает скрипт в отдельном процессе и в один клик отправляет `Traceback` обратно в чат ИИ.
- **Мастер подготовки релиза для GitHub**: встроенный экспорт чистых исходников с автогенерацией `.gitignore` и `README.md`.
- **Двуязычный интерфейс (RU / EN)** и менеджер пользовательских шаблонов запросов.

---

## Структура проекта / Project Structure
- `ai_code_studio.py` — главный модуль интерфейса, управления циклом сборки и тестами.
- `studio_lang.py` — правила генерации промптов, базовые шаблоны и словари локализации (`RU` / `EN`).
- `studio_utils.py` — проверка синтаксиса `AST`, менеджер версий `VersionVault` (`_history` / `_stable`), парсер и склейщик частей кода.
- `browser_pilot.py` — управление окном браузера и аппаратная работа с буфером обмена через Win32 API.
- `github_prep.py` — встроенный мастер фильтрации файлов и подготовки пакета для публикации на GitHub.

---

## Требования / Requirements
- **ОС**: Windows 10 / 11
- **Браузер**: Google Chrome (или Microsoft Edge на базе Chromium)
- **Редактор**: Notepad++ (при отсутствии автоматически используется стандартный Блокнот Windows)
- **Python 3.10+**: необходим для запуска исходников и работы кнопки тестового запуска скриптов

---

## Установка и запуск / Installation & Run
```bash
pip install customtkinter pyautogui pyinstaller
python ai_code_studio.py
```

## Сборка в автономный `.exe` / Build Standalone `.exe`
```bash
pyinstaller --noconsole --onefile --icon="icon_R_bright.ico" --add-data "icon_R_bright.ico;." --collect-all customtkinter --name "AI_Code_Studio_v5.1" ai_code_studio.py
```
> **Примечание:** при переносе скомпилированного `.exe` на другой ПК копируйте только сам `.exe` файл (без локального `studio_config.json`), чтобы программа при первом запуске автоматически определила пути на новой системе.

---

## Автор / Author
**Попов Ринат Рашитович (Rinat Popov)**
- GitHub: [https://github.com](https://github.com/RinatPopov)
- YouTube: [@RinatPopovIT](https://www.youtube.com/@RinatPopovIT)
- Telegram: [@RinatPopovI_IT](https://t.me/RinatPopovI_IT)
- Email: rinatgul@gmail.com
