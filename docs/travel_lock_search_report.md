# Travel Lock Search Assignment Report / 旅行密码锁搜索作业报告

## 1. Introduction / 引言

**English.** This report documents the design and evaluation of graph-search strategies for a three-dial travel lock whose correct combination is set to 123. The project implements breadth-first search (BFS), depth-limited depth-first search (DFS), and iterative deepening depth-first search (IDDFS). The objective is to compare the algorithms by the number of node expansions (search steps) needed to locate the goal state when starting from random initial combinations.

**中文。** 本报告记录了针对三位旅行密码锁的图搜索策略设计与评估，正确组合为 123。项目实现了广度优先搜索（BFS）、限定深度的深度优先搜索（DFS）以及迭代加深深度优先搜索（IDDFS），目标是比较在随机初始化状态下寻找目标状态时各算法的结点展开次数（搜索步数）。

## 2. Travel Lock Graph Design / 旅行锁图建模

**English.** Each state is a tuple `(d1, d2, d3)` where each dial value ranges from 0 to 9. The graph uses six bidirectional edges per state, representing rotating a single dial up or down by one position with wrap-around (9 wraps to 0, 0 wraps to 9). This choice mirrors the two-digit example from the assignment and reflects how physical travel locks operate.

**中文。** 每个状态用三元组 `(d1, d2, d3)` 表示，三位数字均取值于 0 至 9。图中每个状态拥有六条无向边，对应一次旋转其中一个刻度盘向上或向下移动一位，并在 9 与 0 之间循环。该建模方法继承了作业给出的两位锁示例，也符合实际旅行密码锁的操作方式。

### 2.1 Graph Properties / 图的性质

- **English.** Branching factor: 6. Diameter: 15 moves from any state to the goal, because each dial may differ by at most 9 steps and wrap-around shortens long distances.
- **中文。** 分支因子：6。图的直径：任意状态到目标的最大步数为 15，因为每个刻度与目标最多差 9 步且可环绕缩短距离。

## 3. Algorithm Implementations / 算法实现

### 3.1 Breadth-First Search / 广度优先搜索

**English.** BFS expands nodes in layers from the start state, ensuring the first time the goal is dequeued corresponds to the shortest path. The implementation uses a queue, a parent map for path reconstruction, and a visited dictionary to avoid revisiting states.

**中文。** BFS 按照层级从起始状态逐层扩展，确保首次出队的目标状态即为最短路径。实现使用队列、父节点字典以重建路径，并利用访问记录避免重复搜索。

### 3.2 Depth-Limited DFS / 限定深度 DFS

**English.** The depth-limited DFS performs recursive exploration up to a specified depth limit. To control redundant exploration in the cyclic lock graph, the algorithm tracks the shallowest depth visited for each state and skips branches that would revisit a state at an equal or greater depth, while also preventing re-entering nodes already on the current recursion path.

**中文。** 限定深度 DFS 以递归方式在给定深度限制内搜索。为了抑制循环图中的冗余探索，算法记录每个状态被访问的最浅深度，对于等于或大于该深度的重复访问直接剪枝，同时确保不会重新进入当前路径上的节点。

### 3.3 Iterative Deepening DFS / 迭代加深 DFS

**English.** IDDFS repeatedly invokes the depth-limited DFS with increasing depth bounds from 0 to a user-specified maximum. The total node expansions are accumulated across iterations. This hybrid retains the memory efficiency of DFS while achieving BFS-like optimality once the goal depth is reached.

**中文。** IDDFS 通过逐步增加深度界限（从 0 到用户设定的最大值）多次调用限定深度 DFS，并累计各次迭代的结点展开数。该混合策略在保持 DFS 低内存占用的同时，一旦达到目标深度即可获得与 BFS 等效的最优解。

## 4. Experimental Setup / 实验设置

**English.** The experiment fixes the goal combination at 123 and runs ten independent trials. For each trial, the starting state is drawn uniformly at random from all 1,000 combinations using a deterministic seed (7) for reproducibility. BFS, depth-limited DFS (limit = 15), and IDDFS (maximum depth = 30) are executed from the same start state, and the number of node expansions until the goal is reported.

**中文。** 实验将目标组合固定为 123，共运行十次独立试验。每次试验的起始状态从全部 1,000 种组合中均匀随机抽取，并使用确定性随机种子（7）保证可复现性。随后对同一起始状态分别执行 BFS、限定深度 DFS（深度上限 15）与 IDDFS（最大深度 30），记录直至找到目标为止的结点展开次数。

## 5. Results and Discussion / 结果与讨论

### 5.1 Trial-Level Observations / 单次试验观察

**English.** Across individual trials, BFS consistently found the shortest path, while depth-limited DFS often explored deeper branches before reaching the goal if the start state was far from 123. IDDFS incurred additional cost from repeated shallow-depth passes but remained within practical limits after pruning repeated states.

**中文。** 在各次试验中，BFS 始终返回最短路径；当起始状态与 123 相距较远时，限定深度 DFS 往往需先探索更深的分支才能找到目标。IDDFS 因多轮迭代在浅层重复搜索而产生额外开销，但在重复状态剪枝后仍保持在可接受范围内。

### 5.2 Average Search Steps / 平均搜索步数

| Algorithm / 算法 | Average Steps / 平均步数 |
| --- | --- |
| BFS | 269.50 |
| Depth-Limited DFS / 限定深度 DFS | 905.40 |
| IDDFS | 1378.50 |

**English.** BFS required the fewest expansions because it systematically grows the frontier outward and immediately terminates upon discovering the goal. Depth-limited DFS benefited from pruning but still revisited more states due to its depth-first nature. IDDFS combined the DFS pruning with repeated passes, resulting in higher cost than single-pass DFS yet offering completeness for unknown goal depths.

**中文。** BFS 由于按层扩展并在首次发现目标时立即停止，因此展开次数最少。限定深度 DFS 虽经剪枝仍因深度优先的探索方式访问了更多状态。IDDFS 结合了 DFS 剪枝和多轮迭代，为确保在未知目标深度下的完备性付出了额外的搜索成本，其平均步数高于单次 DFS。

## 6. Conclusions / 结论

**English.** Modeling the three-dial travel lock as a regular graph enables direct comparison of classical search strategies. BFS is the preferred choice when memory permits because it guarantees optimal solutions with the fewest node expansions. Depth-limited DFS and IDDFS are viable when memory is constrained or the target depth is unknown, respectively, with pruning mechanisms substantially improving efficiency. Future work could incorporate heuristics (e.g., Manhattan distance on dials) to guide informed search algorithms like A*.

**中文。** 将三位旅行密码锁建模为规整图结构，使得传统搜索策略可以直接比较。在内存允许的情况下，BFS 因能以最少结点展开获得最优解而更为推荐。当内存受限或目标深度未知时，限定深度 DFS 与 IDDFS 仍是可行方案，并可通过剪枝显著提升效率。后续工作可考虑引入启发式（如刻度的曼哈顿距离）来支持 A* 等知情搜索算法。

## 7. Appendix: Implementation Notes / 附录：实现说明

**English.** The accompanying Python module `assignments/travel_lock/search_lock.py` encapsulates the graph model, search algorithms, and experiment runner. Executing the script prints per-trial outcomes and the average step summary, supporting reproducibility of the reported results.

**中文。** 随附的 Python 模块 `assignments/travel_lock/search_lock.py` 封装了图模型、搜索算法与实验脚本。运行该脚本即可输出每次试验的结果及平均步数汇总，确保本文结果可复现。
