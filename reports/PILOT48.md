# D1 · 四臂 48 条最终矩阵（Flash）

> 2026-12-04 ｜ 48 条 harness 确认失败状态（20 旧 + 28 新），四臂各 10 步，Flash，harness 判。

## 1. 数据

- 候选 80 条（40 + 40b），harness 筛出 **48 条 unresolved**。
- 分布：astropy 少、django 多、matplotlib 7、scikit 5；都是 SWE-bench Verified 实例。
- 每臂 48 次 live 续跑；最终 outcome 由 harness 判。

## 2. 四臂矩阵

| arm | resolved | unresolved | empty | error | raw δ |
|---|---:|---:|---:|---:|---:|
| **no-treatment** | **12** | 26 | 7 | 3 | **25.0%** |
| **retry** | **10** | 29 | 6 | 3 | **20.8%** |
| **rollback** | **4** | 2 | **42** | 0 | **8.3%** |
| **context rewrite** | **1** | 43 | 4 | 0 | **2.1%** |

- 条件 δ（剔除 empty/error）只作参考：none 12/38=31.6%，retry 10/39=25.6%，rollback 4/6=66.7%（强选择偏差），rewrite 1/44=2.3%。
- **empty patch 是臂的真实失败**：rollback 的 42 个 empty 说明它几乎不产出编辑，不能从分母里剔掉。

## 3. 关键发现

1. **48 条上 no-treatment 反超 retry**：20 条时 retry 17.6% > none 11.8%，48 条时 none 25.0% > retry 20.8%。臂排序随失败状态集合变化。
2. **实例级互补**：
   - 只 no-treatment 能救：14508、10908、12682、12973
   - 只 retry 能救：14995、11206
   - 两臂都能救：10880、11239、11433、11451、11490、11551、11790、13142
3. **rollback 的主要失败模式是不编辑**（42/48 空 patch）；只有 6 个非空，其中 4 个 resolved。
4. **rewrite 有编辑但修不对**：43 个非空 patch 全 unresolved，只有 11451 resolved；与 rollback 机制不同。
5. 结论：不存在“普遍最优臂”；**臂效果依赖失败状态**，这正是 triage 的动机。

## 4. 局限

- 单模型 Flash、单 scaffold、1 rep、10 步；CI 宽。
- 3 个 error 是 1B 空 diff 的旧 bug，下一轮已修；6/7/4 个 empty 是臂真实失败。
- 48 条以 django 为主，astropy 少；跨仓库外推要谨慎。
- 还没有 Qwen3.5 跨模型对照、tool-switch 臂、人评。

## 5. 下一步

1. **triage 特征**：用 48 条四臂 outcome 做“是否值得救/选哪臂”的预测；报 AUC、precision@k、成本节省。
2. **Qwen3.5 对照**：autoDL 开机，跑 48 条 retry/none（至少 20 条）验证排序是否跨模型。
3. **tool-switch 臂**：换 edit 工具接口，补齐五臂。
4. **人评**：12–15 名 agent 开发者对 30 条失败状态做救援决策。
5. 写 results 时先讲 20→48 的排序反转，再讲实例级互补，最后给 triage。

## 6. 文件

- `arms48.md` / `arms48.json`
- `retry48/README.md`、`none48/README.md`、`rollback48/README.md`、`rewrite48/README.md`
- 各 `*48_report.json`
