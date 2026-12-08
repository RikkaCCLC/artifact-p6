# 五臂最终表（48 条失败状态）

> 2026-12-05 ｜ Flash 与 GLM-4.6 各 48 条，10 步，harness 判。

## 1. Flash（DeepSeek-V4.1-Flash）

| arm | resolved | unresolved | empty | raw δ |
|---|---:|---:|---:|---:|
| **tool-switch** | **14** | 24 | 10 | **29.2%** |
| **no-treatment** | **12** | 26 | 7 | **25.0%** |
| **retry** | **10** | 29 | 6 | **20.8%** |
| **rollback** | **4** | 2 | 42 | **8.3%** |
| **rewrite** | **1** | 43 | 4 | **2.1%** |

- 五臂并集 **19/48 = 39.6%**。
- 独有恢复：toolswitch **4**、none **3**、retry **1**、rollback/rewrite **0**。
- **最佳臂是 toolswitch**，不是 retry。

## 2. GLM-4.6

| arm | resolved | unresolved | empty | raw δ |
|---|---:|---:|---:|---:|
| **no-treatment** | **10** | 30 | 8 | **20.8%** |
| **tool-switch** | **6** | 30 | 12 | **12.5%** |
| **retry** | **5** | 33 | 10 | **10.4%** |
| **rollback** | **5** | 2 | 41 | **10.4%** |
| **rewrite** | **3** | 42 | 3 | **6.3%** |

- 五臂并集 **13/48 = 27.1%**。
- 独有恢复：none **4**、rewrite **1**、toolswitch **1**、retry/rollback **0**。
- **最佳臂是 no-treatment**，不是 retry。

## 2b. 第二编辑接口（toolswitch2 = edit_rewrite）

| model | resolved | unresolved | empty | raw δ |
|---|---:|---:|---:|---:|
| Flash | **11** | 30 | 7 | **22.9%** |
| GLM | **0** | 37 | 11 | **0%** |

- 同一“换编辑工具”思路，`edit_rewrite` 在 Flash 上 11/48（仍高于 retry 10/48），在 GLM 上 0/48。
- 与 `edit_anthropic`（Flash 14/48、GLM 6/48）对比：**tool-switch 的收益依赖模型 + 具体接口**，不是“换工具一定更好”。
- 论文应把 tool-switch 写成 operationalization，不写成普适结论。

## 3. 结论

1. **没有普遍最优臂**：Flash 上 toolswitch 最好（14），GLM 上 no-treatment 最好（10）。
2. **retry 在 48 条上从来不是最佳**：Flash 20.8% 排第三，GLM 10.4% 排第三/四。
3. **rollback/rewrite 的失败模式不同**：rollback 大量空 patch（Flash 42/48，GLM 41/48），rewrite 有编辑但修不对。
4. **并集 vs 单臂**：Flash 单臂最好 14，五臂并集 19，多 5 个；GLM 单臂最好 10，并集 13，多 3 个。多跑臂的边际收益有限。
5. 支持论文主张：**可修复性由“实例/模型/臂”的交互决定，而不是某个类别或某个固定臂**；按类别或固定“retry 最优”都会误导。

## 4. 与预算实验的关系

- 同一 Flash 48 条，retry 从 5 步 4.2% → 10 步 20.8% → 20 步 50% → 40 步 83.3% → 60 步 91.7%。
- 说明“剩余预算”是强状态变量；但预算不是唯一因素，臂选择同样关键。
- 论文应同时报 **预算曲线 + 五臂 × 模型矩阵**，不能只讲一面。

## 5. 文件

- `arms48.md`（Flash 实例×臂矩阵）
- `GLM_ARMS.md`（GLM 五臂）
- 各 `*_report.json`
