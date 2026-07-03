# 深交所债券下载参数

## 概述
深交所债券数据从 https://bond.szse.cn 信息披露 > 产品基本信息 获取。
通过 REST API 直接下载 .xlsx 文件，无需浏览器交互。

## API 格式

```
https://bond.szse.cn/api/report/ShowReport?SHOWTYPE=xlsx&TABKEY=tab1&<品类参数>&random=<随机数>
```

公共参数: `SHOWTYPE=xlsx`, `TABKEY=tab1`, `jyztdm=N%2CS`

## 14 类债券 API 参数映射

| # | 债券类别 | URL 路径 | API 特有参数 |
|---|---------|---------|-------------|
| 1 | 国债 | /disclosure/productinfo/tb/ | CATALOGID=1907_zq&zqlbdm=GX&jyztdm=N%2CS |
| 2 | 地方政府债券 | /disclosure/productinfo/ltb/ | CATALOGID=1907_zfz&zqlbdm=DZ&jyztdm=N%2CS |
| 3 | 政策性金融债 | /disclosure/productinfo/fb/ | CATALOGID=1907_jrz&zqlbdm=ZJ&jyztdm=N%2CS |
| 4 | 政府支持债券 | /disclosure/productinfo/gb/ | CATALOGID=1907_zfzcz&zqlbdm=BJ&jyztdm=N%2CS |
| 5 | 公司债券(含企业债券) | /disclosure/productinfo/cb/ | CATALOGID=1907_gsz&zqlbdm=SZ%2CQX&jyztdm=N%2CS |
| 6 | 可交换公司债券 | /disclosure/productinfo/ccb/ | CATALOGID=1907_kjhz&zqlbdm=HZ&jyztdm=N%2CS |
| 7 | 非公开发行公司债券 | /disclosure/productinfo/ppb/ | CATALOGID=1900_ints&zqlbdm=SM&jyztdm=N%2CS |
| 8 | 非公开发行可交换公司债券 | /disclosure/productinfo/ppcb/ | CATALOGID=1902_ints&zqlbdm=JS&jyztdm=N%2CS |
| 9 | 创新创业可转换债券 | /disclosure/productinfo/comicMarket/ | CATALOGID=1907_cxcyz&zqlbdm=BC&jyztdm=N%2CS |
| 10 | 证券公司次级债券 | /disclosure/productinfo/sb/ | CATALOGID=1904_ints&zqlbdm=ZC&jyztdm=N%2CS |
| 11 | 证券公司短期债券 | /disclosure/productinfo/stb/ | CATALOGID=ints_dqz_cpxx&zqlbdm=ZD&jyztdm=N%2CS |
| 12 | 企业资产支持证券 | /disclosure/productinfo/eabs/ | CATALOGID=1839_xxpl_ints&zqlb=54&comparator=%3C%3D&orderby=substring(zqdh%2C%201%2C%203)%20asc%2Csubstring(zqdh%2C%204%2C%203)%20desc |
| 13 | 不动产资产支持证券 | /disclosure/productinfo/reit/ | CATALOGID=ints_reits_cplb&zqlb=85&comparator=%3C%3D&orderby=zqdh%20desc |
| 14 | 创新品种 | /disclosure/productinfo/ip/ | CATALOGID=1907_cxpz&jyztdm=N%2CS&sfcxcp=1 |

## 下载方法

使用 Python urllib 直接调用，每个 API 调一次，无需浏览器：

```python
import urllib.request
import random

base = "https://bond.szse.cn/api/report/ShowReport?SHOWTYPE=xlsx&TABKEY=tab1"
params = "CATALOGID=1907_zq&zqlbdm=GX&jyztdm=N%2CS"
url = f"{base}&{params}&random={random.random()}"

req = urllib.request.Request(url, headers={
    'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
})
with urllib.request.urlopen(req, timeout=60) as resp:
    data = resp.read()
    with open('output.xlsx', 'wb') as f:
        f.write(data)
```

## SZSE 数据格式
- 文件格式: .xlsx (openpyxl 读取)
- 列通常包含: 证券代码、证券简称、债券全称、期限（年）、发行量(亿元)、利率形式、票面利率（%）、起息日期、到期日期 等
- SZSE 数据列数通常比 SSE 多（18-19 列 vs SSE 的 13-14 列）

## 参数说明（反推，非官方文档）
| 参数 | 推测含义 |
|------|---------|
| CATALOGID | 数据集编号 |
| zqlbdm | 债券类别代码 |
| zqlb | 债券类别数字编码 |
| jyztdm | 交易状态 (N=正常, S=停牌) |
| sfcxcp | 是否创新产品 (1=是) |
