# 没有买盘的指数纳入是否携带信息？

**研究对象：** MSCI 中国 A 股在岸指数成分调整的事件研究

**作者：** 谢雨嫣（学号：202421130226）

**课程：** 金融计量学

> **数据状态说明：** 当前 `data/mock/` 中的股票代码、日期、收益率、北向持股和结果均为**模拟数据**，只用于验证数据结构、代码流程和 GitHub 目录。模拟结果没有真实经济含义，不能写入论文结论。真实 CSMAR 数据属于商业数据库数据，**不要上传到公开 GitHub**；请按 `docs/数据替换说明.md` 在本地转换和分析。

## 研究问题

市场通常把“MSCI 纳入 A 股”理解为被动资金买入，并据此推断股价上涨。但本研究核对 MSCI 官方公告后发现，二手渠道流传的名单主要来自 **MSCI 中国 A 股在岸指数**，而不是被全球被动资金跟踪的 MSCI 中国指数。

在自由流通市值加权下，若被动资金总规模为 \(A\)、个股权重为 \(w\)、个股自由流通市值为 \(V\)、指数总自由流通市值为 \(V_{\text{total}}\)，则：

\[
\frac{A w}{V}=\frac{A}{V_{\text{total}}}
\]

同一场审议内，该买入强度对各成分股近似相同，个股层面缺少横截面处理强度差异。因此，本研究把问题从“是否有被动买盘推高价格”转为：

> 一次缺少对应大规模被动买盘的技术性指数调整，是否仍携带信息？

## 目录结构

```text
msci-onshore-event-study/
├── README.md                         # 本说明
├── docs/
│   ├── 研究计划_谢雨嫣_202421130226.docx
│   ├── 数据替换说明.md
│   └── github_upload_steps.md
├── code/
│   ├── make_mock_data.py             # 生成小规模模拟数据
│   └── run_event_study.py            # 市场模型 CAR、事前趋势、安慰剂、北向变化
├── data/
│   ├── mock/                         # 可公开的模拟数据
│   └── csmar/                        # 真实 CSMAR 数据，默认不提交
├── results/                         # 代码输出的初步结果表（模拟）
├── figures/                         # 真实结果图、Stata 图导出等
├── sources/
│   ├── msci_policy/                  # MSCI 季度审议公告和逐只名单 PDF
│   └── README.md
└── references.md                     # 参考文献与获取说明
```

## 快速运行

需要 Python 3.10 或更高版本；当前脚本只使用标准库，不需要安装 pandas。

```powershell
cd C:\Users\34018\Doubao\chats\2026-12-18\new-chat\msci-onshore-event-study

python code\make_mock_data.py
python code\run_event_study.py
```

运行后会生成：

- `results/car_by_stock.csv`：逐股、逐窗口异常收益；
- `results/car_summary.csv`：按批次、纳入/剔除、窗口汇总的 CAR、标准差和朴素 t 值；
- `results/northbound_by_stock.csv`：逐股北向持股比例变化；
- `results/northbound_summary.csv`：事件股与匹配对照组的汇总比较。

这里的 t 统计量没有处理同日事件导致的横截面相关，正式结果还需要按研究计划中的 bootstrap 或其他方法修正。

## 真实数据接入

1. 从 CSMAR 下载个股日收益率、市场收益率、沪港深通持股明细和事件名单。
2. 转换为 `data/mock/` 中相同的字段名，或修改 `code/run_event_study.py` 的读取逻辑。
3. 把原始文件放在 `data/csmar/`。该目录已被 `.gitignore` 忽略，不会被提交。
4. 运行真实数据后，建议把结果另存为 `car_summary_real.csv`、`northbound_summary_real.csv` 等，避免与模拟结果混淆。
5. 若有 Stata 脚本、日志、回归表和图片，可放入 `code/`、`results/` 和 `figures/`；上传前再次确认没有 CSMAR 原始数据、账号信息或个人信息。

## 论文与结果上传建议

当前仓库包含研究计划 Word 版。若后续有完整论文初稿，建议放在 `docs/`，并同时保留：

- 论文 Word/PDF；
- 事件名单和代码使用的清洗后数据说明；
- Stata/Python 代码与运行日志；
- 主结果表、稳健性检验表和图；
- 参考文献与 MSCI 政策原文索引。

如果真实实证结果尚未完成，不要把模拟输出表述成真实结果。可以保留“代码可复现 + 模拟数据跑通 + 待真实数据替换”的状态，并在提交说明或 `results/RESULTS_STATUS.md` 中写清楚。

## 参考文献

见 [`references.md`](references.md)。课程要求的核心论文全文和政策原文另见提交压缩包；受版权限制的期刊论文不建议直接上传到公开 GitHub。
