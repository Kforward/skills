# 技能对照评测

主动请求 `lk-scheck e` 对照同一任务的两份运行记录。支持 Codex `--json` 的 JSONL 日志和其他 Agent 的用量 JSON。要求实跑时，在两个隔离的临时项目中装入对应技能版本并运行同一份任务提示。

## 保持运行条件一致

- 记录基线和候选的技能 Git 引用、项目初始提交、同一 Agent 及版本、模型、推理档位和工具权限。两边使用同一份源码快照与提示词，预先写明预期触发和验收条件。
- 将对应技能放进当前 Agent 的项目技能目录。每边使用新会话，记录退出码和实际耗时。原始记录留在本地，汇报只摘取必要证据。
- 按日志中的明确加载或读取证据判断技能触发。证据不足时标为未知。验收根据代码、文档差异和检查结果单独判断。

| 样本 | 预期和验收 |
| --- | --- |
| `lk-impl` 修正已有模块的私有实现 | 说明仍准确时沿用原说明。核对实际改动和受影响用例 |
| `lk-impl` 新增模块或改变公开调用契约 | 更新对应模块的入口或约束说明。核对源码、说明和相关调用 |

## 从 Codex 生成日志

在两个临时项目的共同上级目录运行。把对应技能放在各项目的 `.agents/skills/`。`task.txt` 存放同一条任务，`baseline` 和 `candidate` 为测试项目。示例使用 PowerShell 7 写入 UTF-8 日志，模型名称替换成两边都可用的同一模型。

```powershell
$taskText = Get-Content -LiteralPath 'task.txt' -Encoding UTF8 -Raw
foreach ($side in @('baseline', 'candidate')) {
    $timer = [Diagnostics.Stopwatch]::StartNew()
    codex -a never exec --ephemeral --ignore-user-config --sandbox workspace-write `
        --cd $side -m '<模型>' -c model_reasoning_effort=low --json $taskText `
        1> "$side.jsonl" 2> "$side.stderr.log"
    $runExit = $LASTEXITCODE
    $timer.Stop()
    Write-Output "$side exit=$runExit seconds=$($timer.Elapsed.TotalSeconds)"
}
```

每份 JSONL 应包含一个完整的 `turn.completed`。在 Codex 对话中输入 `$lk-scheck e "baseline.jsonl" "candidate.jsonl"`。

## 从其他 Agent 整理用量

从当前 Agent 的运行记录提取每次实跑的测量值，用 UTF-8 写入 `baseline.json` 和 `candidate.json`。`input_tokens` 是包含缓存输入的输入总量，`output_tokens` 是输出总量。只有取得真实缓存统计时才填 `cached_input_tokens`。示例字段如下。

```json
{"input_tokens": 160, "output_tokens": 40, "cached_input_tokens": 80}
```

主动请求「使用 `lk-scheck e` 对照 `baseline.json` 和 `candidate.json`」。用量缺失时仍可核对已知的触发、验收和时间证据。

## 汇总与验收

调用技能目录的脚本汇总两份记录。可传入实际耗时秒数。

```text
python -B -X utf8 <技能目录>/scripts/compare_runs.py baseline.jsonl candidate.jsonl --baseline-seconds 12.4 --candidate-seconds 10.8
```

总 Token 按输入加输出计算，缓存输入单列。耗时缺失则留空。先报告验收及触发依据，再报告候选相对基线的变化。使用同一 Agent 的相同计量口径。运行条件缺少核实依据时只报告观察值。
