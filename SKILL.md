---
name: sse-szse-bond-query
description: >
  上交所 & 深交所债券数据查询与统计分析技能。从 bond.sse.com.cn 和 bond.szse.cn
  下载全量债券数据，支持按债券全称去重合并，并根据数据进行分析统计。
  覆盖深交所14类 + 上交所11类债券品种。
  触发词：上交所债券、深交所债券、公司债、国债、地方债、企业债、ABS、
  债券数据下载、债券统计分析、债券排名、债券对比、bond.sse.com.cn、bond.szse.cn。
  禁止使用其他数据来源，仅限上交所和深交所官网。
agent_created: true
---

# 上交所 & 深交所债券数据查询

## 数据源

- **上交所**: http://bond.sse.com.cn（信息披露栏目，11 类）
- **深交所**: https://bond.szse.cn（信息披露 > 产品基本信息，14 类）
- **严禁使用任何其他数据来源**

## 债券品类对应关系

两个交易所的品类不完全一致，去重时按以下对应关系匹配：

| 品类组 | SSE（11类） | SZSE（14类） |
|--------|------------|-------------|
| 国债 | 记账式国债 | 国债 |
| 地方政府债 | 地方政府债券 | 地方政府债券 |
| 金融债 | 金融债 | 政策性金融债 + 政府支持债券 |
| 公司债（公开） | 公开发行公司债券 | 公司债券(含企业债券) |
| 公司债（非公开） | 非公开发行公司债券 | 非公开发行公司债券 |
| 可转债 | 可转换公司债券 | 创新创业可转换债券 |
| 分离可转债 | 分离交易可转换公司债券 | —（SZSE无此独立品类） |
| 可交换债 | 可交换公司债券 | 可交换公司债券 + 非公开发行可交换公司债券 |
| 次级债 | 次级债券 | 证券公司次级债券 |
| 短期公司债 | —（SSE包含在公司债中） | 证券公司短期债券 |
| ABS | 企业资产支持证券 | 企业资产支持证券 + 不动产资产支持证券 |
| 信贷ABS | 信贷资产支持证券 | —（SZSE无此独立品类） |
| 创新品种 | —（SSE无对应） | 创新品种 |

## 核心下载流程

### 1. 深交所下载（API 直接下载，优先使用）

使用 Python urllib 调用 SZSE API：

```
对于每个品类:
  URL = https://bond.szse.cn/api/report/ShowReport?SHOWTYPE=xlsx&TABKEY=tab1&<品类参数>&random=<随机数>
  保存为 .xlsx 文件
```

完整 API 参数见 `references/szse-params.md`，可直接执行 `scripts/download_szse.py`。

**关键参数格式**：
- `CATALOGID=1907_zq` — 数据集编号
- `zqlbdm=GX` — 债券类别代码
- `jyztdm=N%2CS` — 交易状态

### 2. 上交所下载（agent-browser 浏览器下载，必须）

使用 `agent-browser`（本地浏览器，非 Rust 无头）逐品类下载：

```
for each 品类:
  1. agent-browser open <页面URL>
  2. agent-browser wait --load networkidle
  3. agent-browser snapshot -i  (找下载按钮的 ref)
  4. agent-browser click <下载按钮ref>
  5. agent-browser close   ← 关键：每品类必须重启浏览器！
  6. 将下载的 .xls 文件移到 workspace/output/
```

完整 SSE 页面 URL 见 `references/sse-params.md`。

**为何必须用浏览器？（已逆向验证）**

SSE 下载 API 为有状态设计，无法用 curl/urllib 直调：

- API 端点：`https://query.sse.com.cn/commonExcelDd.do`
- 参数：`sqlId`, `BOND_CODE`, `BOND_TYPE`, `display`
- 即使传入正确的 BOND_TYPE + 真实债券代码，curl 直调始终返回空表头（0行数据）
- 原因是该 API 依赖浏览器 session 中已缓存的查询结果——它是"导出当前查询结果"而非"根据参数查数据"
- 对比 SZSE 的 `ShowReport` API 为无状态设计，传 CATALOGID 即可直接返回全量

详细的 BOND_TYPE 编码映射和 API 逆向分析见 `references/sse-params.md`。

**关键坑点**：
- SSE 下载是 .xls (OLE2) 格式，需用 xlrd 读取
- agent-browser 必须每品类 close 后重新 open，否则出现缓存 bug（多品类返回同一份数据）
- 下载按钮在页面 snapshot 中显示为 `button "下载"`，通过其 ref 定位
- 页面表格数据需等待 JS 渲染完成后 snapshot 才能找到按钮

## 去重规则（重要）

1. **匹配键**：债券全称（不是证券代码，两所代码体系不同）
2. **优先级**：深交所 > 上交所。深交所数据列更多（18-19列 vs 13-14列），去重时保留深交所记录，丢弃上交所同全称的记录
3. **品类映射**：按上表的对应关系匹配，不同名但同义的品类合并去重

去重示例：
```
SSE: 2025年深圳市政府专项债券（二十四期） / 代码234174
SZSE: 2025年深圳市政府专项债券（二十四期） / 代码564304
→ 全称相同，保留 SZSE 行，丢弃 SSE 行
```

## 数据分析指南

### 读取数据
- SSE .xls 文件：`xlrd.open_workbook()` → `sheet_by_index(0)`
- SZSE .xlsx 文件：`openpyxl.load_workbook()` → `.active`
- 检查 header row 确定列索引

### 常用分析场景

1. **未到期余额计算**：用「到期日期」列过滤，到日期 > 当前日期的债券，按发行人聚合发行量
2. **期限分布**：按「期限（年）」列分组统计
3. **发行人排名**：从「债券全称」中提取发行人名称，聚合发行量
4. **利率分析**：按「票面利率」列计算均值、分布
5. **跨交易所对比**：按全称去重合并后分析

### 去重合并工作流
1. 用 `scripts/merge_dedup.py` 中的 `read_bonds()` 和 `merge_and_dedup()` 函数
2. 或直接在分析脚本中实现：先读 SZSE 建 dict（key=全称），再读 SSE 补充不存在于 dict 的记录

## 文件格式注意事项

| | SSE | SZSE |
|---|-----|------|
| 格式 | .xls (OLE2) | .xlsx |
| 读取库 | xlrd | openpyxl |
| 编码 | 需注意非 UTF-8 | UTF-8 |
| 列数 | ~14 | ~18-19 |
| 代码列名 | 债券代码 | 证券代码 |
| 全称列名 | 债券全称 | 债券全称 |
| 发行量列名 | 发行量(亿) | 发行量(亿元) |

## 输出目录约定

- 下载文件存放：`{workspace}/.workbuddy/output/`
- SZSE 文件命名：`szse_{品类}.xlsx`
- SSE 文件命名：`{品类}.xls`（SSE 下载的原始文件名）
- 分析结果输出：`{workspace}/.workbuddy/output/analysis/`

## 已知局限

**交易所「产品基本信息」不包含已摘牌/终止上市的债券。**

- SZSE：API 参数 `jyztdm=N%2CS` 覆盖正常(N) + 停牌(S)，但不含摘牌
- SSE：下载数据同样不包含已摘牌债券
- 案例：万科「21万科02」（代码 149358）因停牌后摘牌，在两个交易所的下载数据中均不存在
- 影响范围：违约、展期后摘牌、到期兑付后退市的债券无法通过此技能查到
- 如需查询已摘牌债券，需通过交易所「债券公告」栏目或发行人公告等其他渠道
