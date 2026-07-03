# 上交所债券下载参数

## 概述
上交所债券数据从 http://bond.sse.com.cn 信息披露栏目获取。
每个债券品类有一个独立页面，通过页面上的"下载"按钮导出 .xls 文件。
下载使用 agent-browser 技能，在浏览器中导航到对应页面并点击下载按钮。

**关键陷阱**：agent-browser 在同一 session 内下载多个品类时会出现缓存 bug（返回第一个页面的数据）。
必须每个品类独立打开新浏览器 session 下载。

## 11 类债券及其页面 URL

| # | 债券类别 | 页面 URL |
|---|---------|----------|
| 1 | 记账式国债 | http://bond.sse.com.cn/disclosure/info/gkzq/ |
| 2 | 地方政府债券 | http://bond.sse.com.cn/disclosure/info/dfz/ |
| 3 | 金融债 | http://bond.sse.com.cn/disclosure/info/jrz/ |
| 4 | 公开发行公司债券 | http://bond.sse.com.cn/disclosure/info/gkfxzq/ |
| 5 | 非公开发行公司债券 | http://bond.sse.com.cn/disclosure/info/fgkfxzq/ |
| 6 | 可转换公司债券 | http://bond.sse.com.cn/disclosure/info/kzhzq/ |
| 7 | 分离交易可转换公司债券 | http://bond.sse.com.cn/disclosure/info/fljykzhzq/ |
| 8 | 可交换公司债券 | http://bond.sse.com.cn/disclosure/info/kjhzq/ |
| 9 | 次级债券 | http://bond.sse.com.cn/disclosure/info/cjzq/ |
| 10 | 企业资产支持证券 | http://bond.sse.com.cn/disclosure/info/qyzczq/ |
| 11 | 信贷资产支持证券 | http://bond.sse.com.cn/disclosure/info/xdzczq/ |

## 下载流程

```
for each 品类:
  1. agent-browser open <页面URL>
  2. agent-browser wait --load networkidle
  3. agent-browser snapshot -i  (找到下载按钮 ref)
  4. agent-browser click <下载按钮ref>
  5. agent-browser close
  6. 移动下载文件到 workspace/output/
```

## 下载按钮识别
下载按钮通常 class 为 `btn-default-excel`，在 snapshot 中显示为 link "下载"。
如果 snapshot 未显示表格内容（页面是 SPA），需要使用 `agent-browser eval` 等待数据表格渲染完成。

## SSE 数据格式
- 文件格式: .xls (OLE2 老格式，需用 xlrd 读取)
- 列通常包含: 债券代码、债券简称、债券全称、期限、发行量、利率等
- 列名可能因品类不同有细微差异，读取时需先检查 header row

## API 逆向分析（已验证不可直调）

### 下载 API 端点

```
https://query.sse.com.cn/commonExcelDd.do
```

### 参数

| 参数 | 说明 |
|------|------|
| `sqlId` | SQL 查询 ID。大部分品类用 `COMMON_SSE_CP_ZQ_ZQLB_JBXX_C`，可转债用 `COMMON_SSE_CP_ZQ_KZZLB_L` |
| `BOND_CODE` | 债券代码（筛选条件） |
| `BOND_TYPE` | 债券类型数字编码（见下表） |
| `display` | 固定值 `1` |
| `Referer`（Header） | 必须带 `https://bond.sse.com.cn/` |

### BOND_TYPE 编码映射

| 编码 | 债券类型 | 编码 | 债券类型 |
|:---:|---------|:---:|---------|
| 0 | 记账式国债 | 7 | 分离交易可转债 |
| 1 | 地方政府债券 | 8 | 可交换公司债券 |
| 2 | 普通金融债 | 9 | 非公开发行公司债券 |
| 3 | 企业债券 | 10 | 次级债券 |
| 4 | 中小企业私募债券 | 11 | 企业资产支持证券 |
| 5 | 公司债券 | 12 | 信贷资产支持证券 |
| 6 | 可转换公司债券 | | |

### 为何无法 curl 直调

**已验证**：传入正确的 BOND_TYPE + 真实债券代码（BOND_CODE），curl 始终返回仅含表头的空 .xls（4,608 bytes）。原因：

1. **有状态 API**：`commonExcelDd.do` 不是"根据参数查数据"，而是"导出当前页面已查询好的结果"
2. **依赖 session**：API 需要浏览器 session 中已缓存的查询结果
3. **对比 SZSE**：SZSE 的 `ShowReport` API 是无状态的，传 `CATALOGID` 即返回全量，curl 可直接调用

**结论**：SSE 下载必须走 agent-browser 浏览器方案，无法降级为纯 API 调用。
