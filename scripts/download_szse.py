#!/usr/bin/env python3
"""
深交所债券数据批量下载脚本
从 bond.szse.cn API 下载全部 14 类债券的 .xlsx 文件
用法: python download_szse.py [output_dir] [categories...]
      若不指定 categories，下载全部 14 类
      若不指定 output_dir，默认输出到 ./szse_output/
"""

import urllib.request
import sys
import os
import time
import random

BASE_URL = "https://bond.szse.cn/api/report/ShowReport?SHOWTYPE=xlsx&TABKEY=tab1"

BONDS = {
    "国债":                 "CATALOGID=1907_zq&zqlbdm=GX&jyztdm=N%2CS",
    "地方政府债券":         "CATALOGID=1907_zfz&zqlbdm=DZ&jyztdm=N%2CS",
    "政策性金融债":         "CATALOGID=1907_jrz&zqlbdm=ZJ&jyztdm=N%2CS",
    "政府支持债券":         "CATALOGID=1907_zfzcz&zqlbdm=BJ&jyztdm=N%2CS",
    "公司债券含企业债券":   "CATALOGID=1907_gsz&zqlbdm=SZ%2CQX&jyztdm=N%2CS",
    "可交换公司债券":       "CATALOGID=1907_kjhz&zqlbdm=HZ&jyztdm=N%2CS",
    "非公开发行公司债券":   "CATALOGID=1900_ints&zqlbdm=SM&jyztdm=N%2CS",
    "非公开发行可交换公司债": "CATALOGID=1902_ints&zqlbdm=JS&jyztdm=N%2CS",
    "创新创业可转换债券":   "CATALOGID=1907_cxcyz&zqlbdm=BC&jyztdm=N%2CS",
    "证券公司次级债券":     "CATALOGID=1904_ints&zqlbdm=ZC&jyztdm=N%2CS",
    "证券公司短期债券":     "CATALOGID=ints_dqz_cpxx&zqlbdm=ZD&jyztdm=N%2CS",
    "企业资产支持证券":     "CATALOGID=1839_xxpl_ints&zqlb=54&comparator=%3C%3D&orderby=substring(zqdh%2C%201%2C%203)%20asc%2Csubstring(zqdh%2C%204%2C%203)%20desc",
    "不动产资产支持证券":   "CATALOGID=ints_reits_cplb&zqlb=85&comparator=%3C%3D&orderby=zqdh%20desc",
    "创新品种":             "CATALOGID=1907_cxpz&jyztdm=N%2CS&sfcxcp=1",
}


def download_one(name, params, output_dir):
    url = f"{BASE_URL}&{params}&random={random.random()}"
    safe_name = name.replace("(", "").replace(")", "")
    filepath = os.path.join(output_dir, f"szse_{safe_name}.xlsx")

    req = urllib.request.Request(url, headers={
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36"
    })

    try:
        with urllib.request.urlopen(req, timeout=120) as resp:
            data = resp.read()
            with open(filepath, "wb") as f:
                f.write(data)
        size_kb = len(data) / 1024
        return True, f"OK {name}: {size_kb:.1f} KB -> {filepath}"
    except Exception as e:
        # Retry once
        time.sleep(3)
        url2 = f"{BASE_URL}&{params}&random={random.random()}"
        try:
            req2 = urllib.request.Request(url2, headers={
                "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36"
            })
            with urllib.request.urlopen(req2, timeout=120) as resp:
                data = resp.read()
                with open(filepath, "wb") as f:
                    f.write(data)
            size_kb = len(data) / 1024
            return True, f"OK {name}: {size_kb:.1f} KB -> {filepath} (retry)"
        except Exception as e2:
            return False, f"FAIL {name}: {e} / {e2}"


def main():
    output_dir = sys.argv[1] if len(sys.argv) > 1 and not sys.argv[1].startswith(
        "CATALOGID="
    ) else "./szse_output"
    os.makedirs(output_dir, exist_ok=True)

    requested = [a for a in sys.argv[1:] if a in BONDS]
    if not requested:
        requested = list(BONDS.keys())

    total = 0
    for name in requested:
        params = BONDS[name]
        success, msg = download_one(name, params, output_dir)
        print(msg)
        if success:
            total += 1
        time.sleep(1)

    print(f"\nDownloaded {total}/{len(requested)} categories to {output_dir}")


if __name__ == "__main__":
    main()
