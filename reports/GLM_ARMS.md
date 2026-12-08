# GLM-4.6 五臂（48 条失败状态）

> 2026-12-05 ｜ `glm-4.6` via Zhipu API，48 条 harness 确认失败状态，10 步。

## 1. 结果

| arm | resolved | unresolved | empty | raw δ |
|---|---:|---:|---:|---:|
| **no-treatment** | **10** | 30 | 8 | **20.8%** |
| **tool-switch** | **6** | 30 | 12 | **12.5%** |
| **retry** | **5** | 33 | 10 | **10.4%** |
| **rollback** | **5** | 2 | 41 | **10.4%** |
| **rewrite** | **3** | 42 | 3 | **6.3%** |

- 五臂并集 **13/48 = 27.1%**。
- no-treatment 独有 4 个；rewrite 独有 1 个；toolswitch 独有 1 个；retry / rollback 没有独有恢复。
- rollback 41 个空 patch：回滚到 base 后模型几乎不编辑；条件 δ（5/7）虽高，但空 patch 是臂失败，不能从分母剔除。

## 2. 与 Flash 的差异（10 步）

| arm | Flash | GLM |
|---|---:|---:|
| no-treatment | 12/48 = 25.0% | 10/48 = 20.8% |
| retry | 10/48 = 20.8% | 5/48 = 10.4% |
| rollback | 4/48 = 8.3% | 5/48 = 10.4%（41 empty） |
| rewrite | 1/48 = 2.1% | 3/48 = 6.3% |
| tool-switch | 待 Flash harness | 6/48 = 12.5% |

- 两个模型上 **no-treatment 都不差**；retry 并非普遍最优。
- GLM 的 rollback/rewrite 略好于 Flash，但空 patch 率极高；工具切换在 GLM 上有 6 个 resolved。
- 结论：臂排序依赖模型，不能把 Flash 的臂排序直接外推。

## 3. 成本（GLM）

- 每臂约 **4.4–5.2M 输入 tokens**，输出 <0.02M；用户反馈 retry 48 条约 **¥4**。
- 五臂约 **¥16–20**；并集 13 个 resolved，平均 **¥1.2–1.5 / 个**。
- no-treatment 单臂约 ¥4 / 10 个 = **¥0.4 / 个**，性价比最高；retry 约 ¥0.8 / 个且无独有恢复。

## 4. 文件

- `glm_retry10_report.json`、`glm_none10_report.json`、`glm_rollback10_report.json`、`glm_rewrite10_report.json`、`glm_toolswitch10_report.json`
- ECS `/tmp/p6d0/manifest_runs/*/zhipu_*`、`toolswitch`
- 汇总：`_research/COST.md`
