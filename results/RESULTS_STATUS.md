# 结果状态说明

## 当前版本

`results/` 下的 CSV 是在 `data/mock/` 模拟数据上运行 `code/run_event_study.py` 生成的流程验证结果。

这些数字：

- 不代表真实 MSCI 成分调整的市场反应；
- 不能作为论文实证结论或摘要结果引用；
- 其中较小样本下的 t 值可能很大，且没有修正同日事件的横截面相关；
- 只说明字段、窗口、CAR 汇总和北向持股计算链路可以运行。

## 真实结果完成后建议保留

- `car_by_stock_real.csv`：逐股异常收益；
- `car_summary_real.csv`：分批次、新增/剔除、事件窗和事前趋势的汇总；
- `robustness_bootstrap.csv`：bootstrap 或其他横截面相关修正结果；
- `northbound_by_stock_real.csv`、`northbound_summary_real.csv`：北向持股结果；
- `figures/`：CAR 路径图、分组柱状图、北向持股变化图等；
- `code/`：Stata do 文件、Python 脚本和运行日志；
- `docs/`：论文初稿、数据清洗说明和结果口径说明。

如果真实数据尚未跑完，提交时可写“研究计划与可复现代码已上传；初步结果待真实 CSMAR 数据接入后更新”，不要把模拟结果写成真实发现。
