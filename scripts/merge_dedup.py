#!/usr/bin/env python3
"""
上交所 & 深交所债券数据去重合并脚本
按债券全称匹配，深交所数据优先（字段更全）
"""

import sys
import os

try:
    import xlrd
except ImportError:
    xlrd = None
try:
    import openpyxl
except ImportError:
    openpyxl = None


def read_bonds(filepath, name_col, code_col=0):
    """读取债券文件，返回 {债券全称: (代码, 简称, 行数据)} 字典"""
    ext = os.path.splitext(filepath)[1].lower()
    bonds = {}

    if ext == ".xls":
        if xlrd is None:
            raise ImportError("xlrd required for .xls files")
        wb = xlrd.open_workbook(filepath)
        ws = wb.sheet_by_index(0)
        header = [str(ws.cell_value(0, c)).strip() for c in range(ws.ncols)]
        for r in range(1, ws.nrows):
            name = str(ws.cell_value(r, name_col)).strip()
            if name and name != "合计":
                code = str(ws.cell_value(r, code_col)).strip().replace(".0", "")
                row_data = [ws.cell_value(r, c) for c in range(ws.ncols)]
                bonds[name] = (code, row_data, header, "SSE")
    else:
        if openpyxl is None:
            raise ImportError("openpyxl required for .xlsx files")
        wb = openpyxl.load_workbook(filepath)
        ws = wb.active
        rows = list(ws.iter_rows(values_only=True))
        header = [str(h).strip() if h else "" for h in rows[0]]
        for row in rows[1:]:
            if row[name_col]:
                name = str(row[name_col]).strip()
                code = str(row[code_col]).strip().replace(".0", "") if row[code_col] else ""
                bonds[name] = (code, row, header, "SZSE")
        wb.close()

    return bonds


def merge_and_dedup(sse_files, szse_files, category_map):
    """
    sse_files: {品类名: 文件路径}
    szse_files: {品类名: 文件路径}
    category_map: {品类名: (SSE_name_col, SZSE_name_col)}  or use default 2/2
    返回: merged 字典 {品类名: {债券全称: 行数据}}
    """
    result = {}

    for cat, (sse_path, szse_path) in category_map.items():
        if not sse_path or not os.path.exists(sse_path):
            sse_path = None
        if not szse_path or not os.path.exists(szse_path):
            szse_path = None

        # Default: use column index 2 (债券全称) for both
        sse_name_col = 3 if "SSE" in str(sse_path) else 2
        szse_name_col = 2

        sse_bonds = {}
        szse_bonds = {}

        if sse_path:
            sse_bonds = read_bonds(sse_path, name_col=sse_name_col)
        if szse_path:
            szse_bonds = read_bonds(szse_path, name_col=szse_name_col)

        # 深交所优先，上交所补充
        merged = dict(szse_bonds)  # 深交所数据
        for name, (code, row, header, src) in sse_bonds.items():
            if name not in merged:
                merged[name] = (code, row, header, src)

        result[cat] = merged
        print(
            f"{cat}: SSE={len(sse_bonds)}, SZSE={len(szse_bonds)}, "
            f"merged={len(merged)}, overlap={len(set(sse_bonds.keys()) & set(szse_bonds.keys()))}"
        )

    return result


if __name__ == "__main__":
    # Example usage - to be called from within the main skill workflow
    print("This script is meant to be imported and used within the bond query workflow.")
    print("Usage: from merge_dedup import merge_and_dedup")
