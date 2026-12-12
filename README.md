# persubmit · CANNJudge(ICT) 提交全记录

第十一届华为 ICT 大赛 · 昇腾 AI 算子开发赛道（决赛）**全部 10 道赛题**的提交记录归档。

3 个账号、**3577 条提交**、去重后 **2775 份唯一提交载荷**、**4020 份唯一源文件**。

## 目录结构

```
persubmit/
├── all_submissions.json               全部 3577 条提交的扁平索引
├── blobs/<hash16>                     源文件内容（全局按内容哈希去重）
├── problems/<题号>_<题名>/
│   ├── index.json                    该题全部提交索引
│   └── manifests/<sid>.json          单条提交清单（文件→blob 指针 + 判题结果）
└── tools/                            拉取 / 构建脚本（fetch_submissions.py、build_repo.py）
```

## 赛题总览

| 题号 | 赛题 | 提交 | 唯一载荷 | Pass | WA | CE | RE | TLE | 时间跨度 |
|---|---|---|---|---|---|---|---|---|---|
| 2322 | concatd | 70 | 53 | 61 | 4 | 4 | 1 | 0 | 2026-11-02 ~ 2026-12-01 |
| 2323 | confusiontransposed | 1380 | 1221 | 1173 | 61 | 53 | 67 | 22 | 2026-11-02 ~ 2026-12-11 |
| 2325 | ctclossv2 | 203 | 120 | 170 | 17 | 0 | 11 | 5 | 2026-11-02 ~ 2026-12-11 |
| 2326 | layernormv3 | 90 | 59 | 74 | 7 | 5 | 2 | 2 | 2026-11-02 ~ 2026-12-04 |
| 2327 | multilabelmarginloss | 485 | 327 | 345 | 87 | 11 | 30 | 12 | 2026-11-02 ~ 2026-12-01 |
| 2328 | padv3grad | 482 | 386 | 370 | 47 | 44 | 17 | 4 | 2026-11-06 ~ 2026-12-11 |
| 2329 | prelugradupdate | 175 | 118 | 115 | 41 | 10 | 4 | 5 | 2026-11-01 ~ 2026-12-10 |
| 2330 | quantupdatescatter | 321 | 224 | 221 | 45 | 13 | 36 | 6 | 2026-11-04 ~ 2026-12-11 |
| 2331 | stridedslicegrad | 237 | 160 | 174 | 20 | 10 | 27 | 6 | 2026-11-06 ~ 2026-12-11 |
| 2332 | syncbatchnormgatherstats | 134 | 107 | 58 | 46 | 10 | 18 | 2 | 2026-11-02 ~ 2026-12-10 |
| **合计** | | **3577** | **2775** | | | | | | |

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
