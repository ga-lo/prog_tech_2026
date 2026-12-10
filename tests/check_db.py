"""проверка БД после запуска Скрепыша
Запуск из корня проекта: python tests/check_db.py [папка с данными]"""
import os
import sqlite3
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
import info          # noqa: E402
import settings      # noqa: E402
from vseved import Vseved   # noqa: E402
from letopisec import Letopisec   # noqa: E402


def run(datadir):
    Letopisec(settings.DBFILE, settings.TABLE).sotvorit(Vseved().provedi(datadir))
    return sqlite3.connect(settings.DBFILE)


def check(name, ok, detail=""):
    print(("  OK   " if ok else "  FAIL ") + name + (f"  [{detail}]" if detail else ""))
    return ok


def main(datadir=settings.DATADIR):
    datadir = str(datadir)
    disk = sorted(os.path.join(r, f) for r, _, fs in os.walk(datadir) for f in fs)
    con = run(datadir)
    results = []

    tables = [t[0] for t in con.execute("select name from sqlite_master where type='table'")]
    results.append(check("в базе ровно одна таблица", tables == [settings.TABLE], tables))

    paths = [p[0] for p in con.execute(f"select path from {settings.TABLE}")]
    results.append(check("одна запись на каждый файл (число совпадает)", len(paths) == len(disk), f"{len(paths)} / {len(disk)}"))
    results.append(check("дублей путей нет", len(set(paths)) == len(paths)))
    results.append(check("множество путей совпадает с диском", set(paths) == set(disk)))

    con.row_factory = sqlite3.Row
    rows = con.execute(f"select * from {settings.TABLE}").fetchall()
    bad_size = [r["path"] for r in rows if r["size"] != os.path.getsize(r["path"])]
    results.append(check("размер в базе = реальный размер файла", not bad_size, bad_size[:3]))

    # неприменимые поля должны быть NULL: поле допустимо только для общих полей и своего спеца
    stray = []
    for r in rows:
        spec = getattr(info, f"get_{r['ext']}", None) if r["ext"] else None
        allowed = set(info.get_default.types) | set(getattr(spec, "types", {})) | {"error"}
        stray += [(os.path.basename(r["path"]), k) for k in r.keys() if k not in allowed and r[k] is not None]
    results.append(check("чужие поля у файлов пустые (NULL)", not stray, stray[:3]))

    # повторный запуск: подкладываем устаревшую запись, после запуска ее быть не должно
    con.execute(f"insert into {settings.TABLE} (path, name) values ('/old/deleted.file', 'deleted.file')")
    con.commit(); con.close()
    con = run(datadir)
    n = con.execute(f"select count(*) from {settings.TABLE}").fetchone()[0]
    stale = con.execute(f"select count(*) from {settings.TABLE} where path='/old/deleted.file'").fetchone()[0]
    results.append(check("после повторного запуска записей столько же", n == len(disk), f"{n} / {len(disk)}"))
    results.append(check("устаревшая запись удалена", stale == 0))
    con.close()
    print("ИТОГ:", "всё хорошо" if all(results) else "ЕСТЬ ОШИБКИ")
    return all(results)


if __name__ == "__main__":
    sys.exit(0 if main(*sys.argv[1:2]) else 1)
