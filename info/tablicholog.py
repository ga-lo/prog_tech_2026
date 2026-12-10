import openpyxl

from ._ofis import CORE, core, app_xml
from ._polya import polya, INT, TEXT


@polya(**CORE, creator=TEXT, sheets=INT, rows=INT, cols=INT)
def get_xlsx(path):
    wb = openpyxl.load_workbook(str(path), read_only=True)
    try:
        res = core(wb.properties)
        res["creator"] = app_xml(path).get("application")
        sheets = [ws for ws in wb.worksheets if hasattr(ws, "max_row")]
        res["sheets"] = len(wb.sheetnames)
        rows = [ws.max_row or 0 for ws in sheets]
        cols = [ws.max_column or 0 for ws in sheets]
        res["rows"] = sum(rows) if sheets else None   # всего строк по всем листам
        res["cols"] = max(cols) if sheets else None   # максимум столбцов на листе
    finally:
        wb.close()
    return res
