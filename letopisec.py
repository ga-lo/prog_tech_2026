"""Летописец: собирает мета-информацию о файлах и хранит её в SQLite.

Вся логика сбора, объединения и работы с БД - здесь. Контроллер (sp.py) только вызывает методы.
Специалистов по форматам находит динамически: функции get_<ext> в пакете info.
"""
import logging
import sqlite3
from time import time

from tqdm import tqdm

import info

log = logging.getLogger("letopisec")


class Letopisec:
    def __init__(self, dbfile, table, logfile=None):
        if logfile:
            logging.basicConfig(filename=logfile, filemode="w", level=logging.INFO, encoding="utf-8",
                                format="%(asctime)s %(levelname)s %(message)s")
        self.dbfile = dbfile
        self.table = table
        self.con = None
        self.fields = self.polya()
        self.count = 0
        self.errors = 0
        self.start = None

    # --- поля -----------------------------------------------------------
    def polya(self):
        """Собирает объявления полей (attr + types) у всех get_* -> {поле: тип}."""
        names = ["get_default"] + sorted(n for n in dir(info) if n.startswith("get_") and n != "get_default")
        fields = {}
        for name in names:
            func = getattr(info, name)
            for field in func.attr:
                typ = func.types[field]
                if fields.setdefault(field, typ) != typ:
                    raise TypeError(f"Поле {field!r}: конфликт типов {fields[field]} / {typ} ({name})")
        fields["error"] = "TEXT"
        return fields

    # --- хранилище ------------------------------------------------------
    def peretvorit_hranilishe(self):
        """Заново создаёт единственную таблицу: прошлых данных не остаётся."""
        self.con = sqlite3.connect(self.dbfile)
        columns = ", ".join(
            f"{f} {t}" + (" PRIMARY KEY" if f == "path" else "") for f, t in self.fields.items())
        self.con.execute(f'DROP TABLE IF EXISTS "{self.table}"')
        self.con.execute(f'CREATE TABLE "{self.table}" ({columns})')

    # --- сбор -----------------------------------------------------------
    def splesti(self, path):
        """Объединяет общие поля и поля специалиста по расширению в один словарь."""
        row = {"path": str(path)}
        try:
            row.update(info.get_default(path))
            specialist = getattr(info, f"get_{row['ext']}", None) if row["ext"] else None
            if specialist:
                row.update(specialist(path))
        except Exception as e:  # битый файл не должен ронять весь прогон
            row["error"] = f"{type(e).__name__}: {e}"
            self.errors += 1
            log.warning("Ошибка на %s: %s", path, row["error"])
        return row

    def preobrazit(self, value):
        """Приводит значение к тому, что принимает SQLite: числа и строки как есть, прочее - в строку."""
        return value if value is None or isinstance(value, (int, float, str)) else str(value)

    def vpisat(self, row):
        """Одна запись = один файл. Неизвестные полю ключи отбрасываются, недостающие - NULL."""
        extra = set(row) - set(self.fields)
        if extra:
            log.warning("Поля вне объявленных у %s: %s", row.get("path"), sorted(extra))
        cols = [f for f in self.fields if f in row]
        sql = f'INSERT INTO "{self.table}" ({", ".join(cols)}) VALUES ({", ".join("?" * len(cols))})'
        self.con.execute(sql, [self.preobrazit(row[c]) for c in cols])

    def sotvorit(self, files):
        """Главный метод: пересоздать хранилище, обойти файлы, собрать и записать всё заново."""
        self.start = time()
        self.count = self.errors = 0
        self.peretvorit_hranilishe()
        for path in tqdm(files, desc="Летописец", unit="файл"):
            self.vpisat(self.splesti(path))
            self.count += 1
        self.con.commit()
        self.con.close()
        return self.count

    def svod(self):
        return (f"Итого обработано: {self.count} файлов, ошибок: {self.errors}.\n"
                f"Время работы: {time() - self.start:.2f} секунд. База: {self.dbfile}")
