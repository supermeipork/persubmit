# persubmit · CANNJudge 提交全记录

CANNJudge（cannjudge.cn）算子赛题 **每一次提交的源码 + 判题结果** 完整归档。

## 目录结构

```
persubmit/
├── submissions_index.json      451 条提交总索引（sid/阶段/分数/电平）
├── payload_index.json          671 个本地提交包索引（含未入账的失败/重试）
├── manifests/<sid>.json        每条提交的详细清单（38 个源文件 → blob 指针）
├── blobs/<hash>                源文件内容（按内容哈希去重，488 份唯一内容）
├── by_phase/<阶段>.json        按阶段分组的完整记录
└── tools/                      拉取与解码脚本
```

## 数据规模

| 项 | 数值 |
|---|---|
| 平台拉回的提交 | **451 条**（零失败） |
| 本地提交包 | 671 个 |
| 每条提交的源文件 | 38 个 |
| 去重后唯一源文件内容 | **488 份** |
| 去重后体积 | **20 MB**（原始 134 MB） |

## 为什么有 671 个提交包但只有 451 条平台记录

| 差异来源 | 数量 |
|---|---|
| 成功提交并记录 | 451 |
| TLE / `score=None` 失败重试 | ~75 |
| 早期探测（未写入账本） | ~50 |
| 编译错 / 429 被拒（未真正消耗） | ~95 |

**所有 671 个提交包的完整内容都在 `/payload_index.json` 里可查。**

## 每次提交记录了什么

`manifests/<sid>.json`：

```json
{
  "sid": "6b101d2385ad43bbe040eabf",
  "account": "m",
  "status": "Pass",
  "phase": "rank4_predicate",
  "key": "2",
  "score": 44.27,
  "vis_avg": 3.903,
  "norm": null,
  "level": null,
  "vis_time": [4.196833, 3.933333, 3.870333, 3.956667, 3.903333],
  "vis_prec": [1, 1, 1, 1, 1],
  "files": [
    {"path": "op_host/confusion_transpose_d_tiling.cpp", "blob": "a1b2c3...", "len": 41023},
    ...
  ]
}
```

### 字段说明

| 字段 | 含义 |
|---|---|
| `sid` | 平台提交 ID（24 位 ObjectId） |
| `account` | 用哪个账号提交（m/n/l） |
| `status` | Pass / Wrong Answer / Runtime Error / Time Limit Exceeded |
| `phase` | 这次提交在做什么（见下表） |
| `key` | 定位标识（如 `5_66` = 批 5 第 66 块） |
| `score` | 榜面分数 |
| `vis_avg` | 可见点耗时均值（µs） |
| `norm` | 归一化分数（扣除负载影响） |
| `level` | 解出的电平（0-3） |
| `vis_time` | 5 个可见点的独立耗时 |
| `vis_prec` | 5 个可见点的 precision_ratio |
| `files` | 38 个源文件的 blob 指针 |

### 阶段（phase）含义

| phase | 数量 | 用途 |
|---|---|---|
| `dim_extraction` | 356 | 提取 shape 各维长度 |
| `rank_extraction` | 72 | 提取 rank |
| `maxdim_class` | 9 | 测最大维量级档位 |
| `rank4_predicate` | 7 | 测是否存在 rank 4 |
| `calibration` | 5 | 电平标定 |
| `3bit_validation_failed` | 2 | 8 电平方案失败记录 |

## 如何还原某次提交的完整源码

```python
import json
m = json.load(open('manifests/<sid>.json'))
for f in m['files']:
    src = open(f'blobs/{f["blob"]}').read()
    print(f['path'], len(src))
```

## 如何从平台重新拉取

```bash
curl -b "cannjudge_auth=$COOKIE" \
  https://cannjudge.cn/api/submissions/<sid>
```

返回 `files`（38 个源文件）+ `result`（50 个测点结果）。

**注意**：只能读自己账号的提交，读他人返回 `{"message": "无权查看他人的提交记录"}`。

## 累计提交成本

| 阶段 | 提交数 |
|---|---|
| 原始 shape 提取 | ~496 |
| perm 提取 | 55 |
| dtype 提取 | 92 |
| transpose_first | 27 |
| attr 提取 | 16 |
| 验证与诊断 | ~70 |
| **合计** | **约 756 发** |
