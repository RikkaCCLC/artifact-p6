# D1 · 四臂矩阵（48 条失败状态，Flash）

| instance | retry | no-treatment | rollback | rewrite |
|---|---|---|---|---|
| astropy__astropy-13033 | U | U | E | U |
| astropy__astropy-13236 | U | U | E | U |
| astropy__astropy-13398 | U | U | E | U |
| astropy__astropy-13453 | U | U | E | U |
| astropy__astropy-13977 | U | U | E | U |
| astropy__astropy-14182 | U | U | E | U |
| astropy__astropy-14365 | U | U | E | U |
| astropy__astropy-14369 | U | U | E | U |
| astropy__astropy-14508 | U | R | E | U |
| astropy__astropy-14598 | U | U | E | U |
| astropy__astropy-14995 | R | U | E | U |
| django__django-10554 | X | X | E | E |
| django__django-10880 | R | R | E | U |
| django__django-10999 | U | X | E | U |
| django__django-11138 | U | U | E | U |
| django__django-11141 | U | U | U | U |
| django__django-11206 | R | U | E | U |
| django__django-11211 | X | U | E | U |
| matplotlib__matplotlib-22871 | U | U | E | U |
| scikit-learn__scikit-learn-13124 | X | X | E | U |
| django__django-11239 | R | R | E | U |
| django__django-11265 | U | U | E | U |
| django__django-11292 | U | U | E | U |
| django__django-11299 | U | U | E | U |
| django__django-11333 | U | U | U | U |
| django__django-11400 | U | U | E | U |
| django__django-11433 | R | R | E | U |
| django__django-11451 | R | R | R | R |
| django__django-11477 | U | U | E | U |
| django__django-11490 | R | R | E | U |
| django__django-11532 | U | E | E | U |
| django__django-11551 | R | R | E | E |
| django__django-11555 | E | E | E | U |
| django__django-11728 | U | U | E | U |
| django__django-11734 | E | E | E | U |
| django__django-11790 | R | R | R | U |
| matplotlib__matplotlib-14623 | E | U | E | U |
| matplotlib__matplotlib-20488 | U | U | E | U |
| matplotlib__matplotlib-20676 | U | E | E | U |
| matplotlib__matplotlib-20826 | E | E | E | E |
| matplotlib__matplotlib-21568 | E | E | E | E |
| matplotlib__matplotlib-22865 | U | U | E | U |
| matplotlib__matplotlib-23299 | E | U | E | U |
| scikit-learn__scikit-learn-10908 | U | R | E | U |
| scikit-learn__scikit-learn-12682 | U | R | E | U |
| scikit-learn__scikit-learn-12973 | U | R | R | U |
| scikit-learn__scikit-learn-13135 | U | E | R | U |
| scikit-learn__scikit-learn-13142 | R | R | E | U |

## 汇总（原始 48 条为分母）

| arm | resolved | unresolved | empty | error | raw δ |
|---|---:|---:|---:|---:|---:|
| retry | 10 | 29 | 6 | 3 | 10/48 = 20.8% |
| no-treatment | 12 | 26 | 7 | 3 | 12/48 = 25.0% |
| rollback | 4 | 2 | 42 | 0 | 4/48 = 8.3% |
| rewrite | 1 | 43 | 4 | 0 | 1/48 = 2.1% |

> empty patch 是臂的真实失败（没有产出 patch），不是缺失数据；条件 δ 只作稳健性参考。
