from pathlib import Path

BASE = Path(__file__).resolve().parent

DATADIR = BASE.parent / "data"     # что сканируем; можно передать папку аргументом
DBFILE = BASE / "sp.sqlite3"      # куда пишет Летописец (вне DATADIR)
TABLE = "letopis"         # единственная таблица
LOGFILE = BASE / "sp.log"         #подробности - в лог, не в консоль

MAX_TEXT_BYTES = 20 * 1024 * 1024   # текстовые файлы больше этого целиком не читаем
