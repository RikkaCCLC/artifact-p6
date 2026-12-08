# D1 · 四臂 pilot 总结（20 条失败状态，Flash）

> 2026-12-03 ｜ 这是论文 Route B（state-aware triage + benchmark）的第一组 pilot 数据，不是最终实验。

## 1. 数据

- 从 P3 选 40 条候选失败轨迹（DeepSeek-chat），全部过 harness：
  - **20 条 resolved**（不是失败状态，剔除）
  - **20 条 unresolved**（有效失败状态，保留）
- 20 条覆盖 astropy / django / matplotlib / scikit-learn；每条 10 步上限、Flash、function_calling。
- 最终 outcome 全部由 SWE-bench harness 判；空 patch 记 `empty_patch`。

## 2. 四臂结果

| arm | resolved | unresolved | empty/error | valid δ |
|---|---:|---:|---:|---:|
| retry | **3** | 14 | 3 | **3/17 = 17.6%** |
| no-treatment | **2** | 15 | 3 | **2/17 = 11.8%** |
| rollback | **0** | 1 | 19 empty | **0/20 = 0%** |
| context rewrite | **0** | 19 | 1 empty | **0/19 = 0%** |

resolved 实例：
- retry：astropy-14995、django-10880、django-11206
- no-treatment：astropy-14508、django-10880
- rollback / rewrite：无

## 3. 关键观察

1. **retry > no-treatment > rollback ≈ rewrite**；臂选择本身有强效应。
2. **arm × instance 交互**：
   - 14995 / 11206 只 retry 可救
   - 14508 只 no-treatment 可救
   - 10880 retry + no-treatment 都可救
   - 其余 16 个所有臂都救不了
3. **rollback 的 0 不是“修了没过”，而是 19/20 空 patch**：回滚到 base 后模型几乎不编辑；这是负结果，也是“状态依赖”的强证据。
4. **context rewrite 有编辑但修不对**：19 个非空 patch 全 unresolved；说明“压缩上下文”不等于“会修”。
5. 全量 test-touch 里大多是 agent 新建测试，严口径 dataset_test_touch 只有 2.0%；validity 不做主发现。

## 4. 与现有工作的关系

- 盲重跑先验 18.7% / 12.73%；retry 17.6% 同量级，说明 harness/协议可信。
- PROBE/Wink 只报“按类别恢复率”；这里给出**按臂、按实例、配对**的 δ，并显示类别不是充分统计量。
- rollback/rewrite 的 0 结果对“多试几次就行”是直接反例。

## 5. 局限

- 20 条失败状态、单模型（Flash）、1 rep；CI 会很宽。
- 3 个 empty error 是空 diff 的 1B 表示问题，已在 runner 修复；下一轮记 `empty_patch`。
- 失败状态来自 P3 DeepSeek-chat 轨迹，不能直接外推到其它模型/仓库。
- 还没有 tool-switch 臂；五臂表暂缺一格。

## 6. 下一步

1. **扩到 40–60 条失败状态**：再选 40–60 条候选，harness 筛 unresolved；ECS 磁盘 182G 够。
2. **补 Qwen3.5 模型**（autoDL 开机后）做跨模型对照；Flash 为主模型。
3. **tool-switch 臂**：换 edit/test 工具接口，补齐五臂。
4. **triage 特征**：剩余预算、step_idx、patch 大小、失败前测试通过率、编辑距离、工具错误数；用 40–60 条做 AUC/precision@k。
5. **人评**：12–15 名 agent 开发者对 30 个失败状态做“救/不救/用哪臂”决策，和 triage 比。

## 7. 文件

- `arms20.md`（实例 × 臂矩阵）
- `retry20/README.md`、`none20/README.md`、`rollback20/README.md`、`rewrite20/README.md`
- 各 `*20_report.json`
