# Скрепыш++ - ДЗ 1

Программа обходит папку, собирает мета-информацию о каждом файле и сохраняет её в SQLite:
файл `sp.sqlite3`, одна таблица `letopis`, одна запись на файл

##Как запустить

Нужен Python 3.10+. Команды выполняются из корня репозитория

**1. установить зависимости**
```bash
python -m venv .venv
# Linux / macOS:
.venv/bin/pip install -r requirements.txt
# Windows:
.venv\Scripts\pip install -r requirements.txt
```

**2.запустить на своей папке с файлами**
```bash
python sp.py "путь/к/папке"
```
(на Windows и без активированного окружения - `.venv\Scripts\python sp.py "C:\путь\к\папке"`)

Без аргумента сканируется папка `../data` (рядом с репо), как в исходном коде

**3. Посмотреть результат**
База появится в корне репо: `sp.sqlite3`, таблица `letopis`. Подробности и ошибки по файлам пишутся в `sp.log`.
```bash
python -c "import sqlite3; c=sqlite3.connect('sp.sqlite3'); print(*c.execute('select name, ext, size, width, height, pages, duration from letopis limit 20'), sep='\n')"
```

**4. Проверить корректность базы** (одна таблица, по записи на каждый файл, нет дублей,
неприменимые поля пустые, повторный запуск не оставляет старых записей):
```bash
python tests/check_db.py "путь/к/папке"
```

## Устройство
| Файл | Роль |
|---|---|
| `sp.py` | контроллер: интро, Всевед, вызов Летописца |
| `vseved.py` | Всевед: обходит папки, отдаёт пути файлов |
| `letopisec.py` | Летописец: поля, пересоздание таблицы, сбор и объединение мета-информации, запись в БД |
| `info/` | специалисты по форматам: функции `get_<ext>(path)` с декоратором `@polya(...)` (поля и их типы) |
| `settings.py` | настройки |

Спецы (по файлу на семейство форматов):

| Модуль | Форматы | Библиотека |
|---|---|---|
| `defoltolog` | общие поля любого файла: путь, имя, расширение, размер, mime, даты | os |
| `kartinochnik` | jpg, png, gif, webp | Pillow |
| `videoved` | mp4, mkv, mov, avi, webm | pymediainfo |
| `dokumentoved` | docx, pdf | python-docx, pypdf |
| `tablicholog` | xlsx | openpyxl |
| `prezentoved` | pptx | python-pptx |
| `tekstoved` | txt, rtf | charset-normalizer, striprtf |
| `verstalnik` | html | beautifulsoup4 + lxml |

Летописец находит специалистов динамически: `getattr(info, f"get_{ext}")` (дань Ивану). Столбцы таблицы он строит из
объявлений полей всех `get_*`, поэтому для нового формата достаточно написать функцию `get_<ext>`.
Поля, неприменимые к файлу, остаются `NULL`. Если файл не удалось прочитать, причина пишется в поле `error`
и в лог, а общие поля файла всё равно сохраняются.
