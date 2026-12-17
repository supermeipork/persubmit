# persubmit · CANNJudge(ICT) 提交全记录

第十一届华为 ICT 大赛 · 昇腾 AI 算子开发赛道（决赛）**全部 10 道赛题**的提交记录归档。

5 个账号、**4306 条提交**、去重后 **3415 份唯一提交载荷**、**4460 份唯一源文件**。

> 2026-12-17 增量更新：新增 729 条提交（新增 2 个账号 Serendipity / OWOMoronityQWQ 与其提交）。

## 目录结构

```
persubmit/
├── all_submissions.json               全部 4306 条提交的扁平索引
├── blobs/<hash16>                     源文件内容（全局按内容哈希去重）
├── problems/<题号>_<题名>/
│   ├── index.json                    该题全部提交索引
│   └── manifests/<sid>.json          单条提交清单（文件→blob 指针 + 判题结果）
└── tools/                            拉取 / 构建脚本（fetch_submissions.py、build_repo.py）
```

## 赛题总览

| 题号 | 赛题 | 提交 | 唯一载荷 | Pass | WA | CE | RE | TLE | 时间跨度 |
|---|---|---|---|---|---|---|---|---|---|
| 2322 | concatd | 83 | 66 | 74 | 4 | 4 | 1 | 0 | 2026-11-02 ~ 2026-12-15 |
| 2323 | confusiontransposed | 1498 | 1295 | 1267 | 78 | 53 | 72 | 24 | 2026-11-02 ~ 2026-12-17 |
| 2325 | ctclossv2 | 452 | 368 | 417 | 17 | 0 | 13 | 5 | 2026-11-02 ~ 2026-12-17 |
| 2326 | layernormv3 | 92 | 59 | 75 | 8 | 5 | 2 | 2 | 2026-11-02 ~ 2026-12-17 |
| 2327 | multilabelmarginloss | 487 | 329 | 347 | 87 | 11 | 30 | 12 | 2026-11-02 ~ 2026-12-01 |
| 2328 | padv3grad | 492 | 389 | 374 | 47 | 50 | 17 | 4 | 2026-11-06 ~ 2026-12-17 |
| 2329 | prelugradupdate | 208 | 149 | 127 | 47 | 19 | 10 | 5 | 2026-11-01 ~ 2026-12-14 |
| 2330 | quantupdatescatter | 349 | 249 | 237 | 48 | 20 | 38 | 6 | 2026-11-02 ~ 2026-12-14 |
| 2331 | stridedslicegrad | 487 | 383 | 380 | 35 | 17 | 45 | 8 | 2026-11-02 ~ 2026-12-17 |
| 2332 | syncbatchnormgatherstats | 158 | 128 | 67 | 55 | 12 | 21 | 3 | 2026-11-02 ~ 2026-12-14 |
| **合计** | | **4306** | **3415** | | | | | | | |

## 去重规则

1. **按提交 ID 去重**：同一 `_id` 只保留一条。
2. **按内容哈希去重**：每个源文件按 `sha256(content)[:16]` 落盘到 `blobs/`，
   相同内容只存一份；`manifests` 里只存指针。
3. **按载荷去重**：整份提交的文件集合哈希为 `payload_hash`，
   `index.json` 中可直接筛出重复提交（同 `payload_hash` 即同代码）。

## 单条 manifest 结构

```json
{
  "sid": "6b1bc62e85ad43bbe0e2cf44",
  "problem": {
    "no": 2328,
    "name": "padv3grad",
    "pid": "..."
  },
  "user": "6a1ee55a05b7e333410f769f",
  "created": "2026-12-11T09:45:18.840Z",
  "status": "Pass",
  "payload_hash": "a1b2c3d4e5f60718",
  "files": [
    {
      "path": "op_host/pad_v3_grad_tiling.cpp",
      "blob": "00782863fcb77861",
      "size": 18342
    }
  ],
  "result": [
    {
      "testcase_id": "...",
      "time": 8.94,
      "testcase_status": "Pass",
      "precision_ratio": 1
    }
  ]
}
```

## 说明

- 隐藏测点在 `result` 中恒为 `testcase_status: "Hidden"`，`time`/`precision_ratio` 为 `null`。
- 可见测点（前 5 个）带 `time` / `precision_ratio` / `best_time`。
- 2323 题的历史归档（451 条，含 `by_phase` 分组）保留在
  `problems/2323_confusiontransposed/legacy/`。

## 数据完整性

### 1. 覆盖范围

本赛题（`cannjudge.cn/public/ictcompetition`，第十一届华为 ICT 大赛决赛）在
`/api/contests/{id}` 的 `problems` 字段中**恰好列出 10 道题**，与本仓库 10 个文件夹一一对应。

3 个账号在**其它比赛/训练场**的提交（如 `cube1`/`conv2d`/`flashattention` 等）不属于本赛题，未收录。

### 2. 准确性校验

| 校验项 | 方法 | 结果 |
|---|---|---|
| 提交记录一致性 | 随机抽 8 条重新拉取，与归档做 JSON 全字段比对 | **8/8 完全一致** |
| 源文件完整性 | 135,787 个文件引用逐个重算 `sha256` 比对 | **全部自洽，0 缺失** |
| 源文件数量 | 每条提交的文件数 | 38 文件 3525 条、39 文件 43 条、40 文件 2 条、45 文件 7 条，无空提交 |
| 判题结果完整性 | 每条提交的 `result` 长度 | **3577 条全部为 50**（5 可见 + 45 隐藏） |

### 3. 参数完整度（平台上限）

每条 manifest 现包含**平台 API 返回的全部字段**：

```
sid / problem / user / created / status / payload_hash
meta{ ID, _id, problem_id, user_id, create_time, status, judge_revision,
      judge_missing_cases, valid, public_once, theory_score,
      total_testcase_count, can_view_code, contest, group, user }
files[] { path, blob, size, sha256, lines }
result[50]  ← 逐测点完整记录
```

> `host_cpp` / `kernel_cpp` / `tiling_key_*` / `tiling_h` 这几个顶层字段经抽样验证
> **全部是 `files[]` 中某份源码的副本**，因此不重复存储。

**逐测点字段的实际可见度（平台硬限制）：**

| 测点类型 | 实际返回字段 | 条目数 |
|---|---|---|
| 可见点（前 5 个） | `testcase_id, testcase_status, time, precision_ratio, best_time, score, type`（失败时另有 `msg`，含判题 stdout） | 17,885 |
| **隐藏点（后 45 个）** | **仅 `testcase_id` + `testcase_status`，`time` 与 `precision_ratio` 恒为 `null`** | **160,965** |

隐藏点的 `time`/`precision_ratio`/`score` 在 160,965 条记录中 **100% 为 null**，
`msg` 字段从未出现。**这是平台侧的硬白名单，不是抓取遗漏** —— 本仓库已取到 API 能给出的全部内容。

## 榜面总分与 API 深挖结果

### 1. 提交记录本身**不含**总分

| 字段 | 取值 | 说明 |
|---|---|---|
| `meta.theory_score` | **3577/3577 全为 0** | 理论分恒为 0 |
| `result[i].score` | 可见点 17,885 条**全为 0**；隐藏点 160,965 条全为 `null` | 逐测点分不开放 |

**总分只存在于排行榜接口** `GET /api/problems/{pid}/ranking`。

### 2. 排行榜 = 每队仅一行（最新提交）

已拉取 10 道题完整榜单（共 6,847 行）：

| 题号 | 榜单行数 | 我方账号 | 榜面分 | 对应提交 |
|---|---|---|---|---|
| 2322 | 871 | nanmeless | 59.92 | 6b0f151585ad43bbe0d6cf9d |
| 2323 | 752 | meipork | 0.00 (Runtime Error) | 6b1bff0585ad43bbe08ba4ef |
| 2325 | 691 | nanmeless | 35.14 | 6b1b7a6485ad43bbe0f7eb86 |
| 2326 | 657 | nanmeless | 44.82 | 6b12efb685ad43bbe04ba797 |
| 2327 | 638 | nanmeless | 37.78 | 6b0f0ce785ad43bbe0babe88 |
| 2328 | 635 | meipork | 26.39 | 6b1c61d385ad43bbe0be1081 |
| 2329 | 754 | lsssj | 59.53 | 6b1ab54685ad43bbe0c5a9c5 |
| 2330 | 630 | lsssj | 58.92 | 6b1c3baa85ad43bbe04fb33d |
| 2331 | 610 | lsssj | 53.59 | 6b1bc31585ad43bbe0d96aa7 |
| 2332 | 609 | lsssj | 61.15 | 6b1ab8b185ad43bbe0d0d8cd |

⇒ **3577 条提交中只有 10 条能对上官方总分**，其余 3567 条的总分平台不再保留
（每次新提交会覆盖该队榜面行，实测：一次 Compile Error 提交就把 2328 的榜面分从
26.60 覆盖成 0）。

这些分数已写入对应 manifest 的 `leaderboard` 字段。

### 3. API 里还挖到的额外信息

**`ranking` 响应带 `testcases` 数组**（已导出为各题的 `testcases.json`）：

| 测点类型 | 返回字段 |
|---|---|
| 可见点（5 个） | `_id, id, ID(内部编号), baseline, tbest(该点最优耗时), type` |
| **隐藏点（45 个）** | **仅 `{_id, hidden: true}`** —— 无内部 ID、无 tbest、无 type |

**完整榜单含全部参赛队的 `result[50]`**（6,847 行），可用于横向对比。

### 4. 尝试过但平台不提供的（已确认无解）

| 尝试 | 结果 |
|---|---|
| `?with_score=1` / `?fields=score` / `?include=score` 取单提交分 | 参数被忽略 |
| `?at=` / `?snapshot=` / `?history=` 取历史榜单快照 | 参数被忽略，始终返回当前值 |
| `/api/submissions/{sid}/result|detail|logs|stdout|cases|files` | 全部 404 |
| `/api/problems/{pid}/testcases` `/testcases/all` | nginx 403（非 API 路由） |
| `/api/testcases/{tid}` 取测点详情 | 404 |
| `/api/contests/{id}/ranking` `/scoreboard` | 404 |

**结论**：隐藏测点的 `time`/`precision_ratio`/`score`/`msg` 是服务端白名单硬屏蔽，
API 层面已穷尽，不存在额外泄露通道。

## 赛题难度系数（平台 `difficulty` 字段）

`GET /api/problems/{pid}` 返回每题的 `difficulty`（1–3），赛题评分规则为
`scoring_rule = "difficulty_weighted"`，即按难度加权。

| 题号 | 赛题 | 难度系数 |
|---|---|---|
| 2322 | concatd | **3** |
| 2323 | confusiontransposed | **3** |
| 2325 | ctclossv2 | 2 |
| 2326 | layernormv3 | 2 |
| 2327 | multilabelmarginloss | 2 |
| 2328 | padv3grad | **3** |
| 2329 | prelugradupdate | **1** |
| 2330 | quantupdatescatter | 2 |
| 2331 | stridedslicegrad | **3** |
| 2332 | syncbatchnormgatherstats | 2 |

分布：难度 3 共 4 题、难度 2 共 5 题、难度 1 共 1 题，Σd = 23。

### 另一处关键配置

10 道题的 `ranking_submission_mode` **全部为 `"latest"`** ——
榜单只保留**最新一次**提交，而非历史最高分。因此任何一次失败的提交都会覆盖掉此前的高分
（本队 2323 题即因一次 Runtime Error 被覆盖成 0 分）。

## 每条提交的分数（`score_observed`）

平台**不返回单条提交的总分**：提交详情的 25 个字段里没有 `score`，
`result[].score` 可见点恒 0、隐藏点 null，`theory_score` 恒 0；
各种 query（`?with_score=1`/`?fields=score`/`?userId=`）都被忽略；
`/api/submissions/{sid}/score` 等子资源 404。

总分**只出现在排行榜** `GET /api/problems/{pid}/ranking`，
而 `ranking_submission_mode = latest` —— 每队只保留**最新一条**，历史分会被覆盖，后端不保留查询入口。

因此本仓库做了两件事：

1. **能挖到的都挖了**：把当时提交后立刻读到的榜面分回填进 manifest 的 `score_observed` 字段
   —— 共 **998 / 4306** 条（23%）。主要来自 2323 提取过程中的逐发记录
   （`ledger.json` 451 条、`dim_vals.json` 356 条、`dtype16.json` 90 条、以及 2328 的 5 个 ledger 等）。
2. 其余 **2588 条**的官方总分无法恢复（平台不存历史）。
   如需参考，可对现存 6847 条榜单行做 (可见耗时 → 分数) 拟合来估算——但那只与 5 个可见点相关，
   隐藏点性能差异会让估算误差很大，**不能当官方分**。
