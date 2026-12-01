# 技能对照评测

`$lk-scheck e "baseline.jsonl" "candidate.jsonl"` 对照同一任务两次独立运行的 Codex JSONL 日志。提供现成日志时读取所选文件。明确指定版本和任务并要求实跑时，在两个隔离的临时项目中分别装入对应技能版本，运行同一份任务提示。

## 保持运行条件一致

- 记录基线和候选的技能 Git 引用、项目初始提交、模型、推理档位和工具权限。两边使用同一份源码快照与提示词，预先写明预期触发范围和验收条件。
- 将版本对应的技能放在各测试项目的 `.agents/skills/`。每边使用一场新会话，记录退出码和实际耗时。原始记录留在本地，汇报只摘取必要证据。
- 按日志中的明确加载或读取证据判断技能触发。证据不足时标为未知。验收根据代码、文档差异和检查结果单独判断。

| 样本 | 预期和验收 |
| --- | --- |
| `$lk-impl` 修正已有模块的私有实现 | 说明仍准确时沿用原说明。核对实际改动和受影响用例 |
| `$lk-impl` 新增模块或改变公开调用契约 | 更新对应模块的入口或约束说明。核对源码、说明和相关调用 |

## 生成与比较记录

从两个临时项目的共同上级目录运行。`task.txt` 存放同一条任务，`baseline` 和 `candidate` 分别为准备好的测试项目。示例使用 PowerShell 7 写入 UTF-8 日志，模型名称替换成两边都可用的同一模型。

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

调用当前技能目录的脚本汇总日志。已有耗时记录时传入秒数。

```text
python -B -X utf8 <技能目录>/scripts/compare_runs.py baseline.jsonl candidate.jsonl --baseline-seconds 12.4 --candidate-seconds 10.8
```

每个日志应包含一个完整的 `turn.completed`。总 Token 按输入加输出计算，缓存输入单列。耗时缺失则留空。比较时先报告两侧的验收及触发依据，再报告候选相对基线的变化。运行条件缺少核实依据时只报告观察值。重复样本用于判断波动和是否稳定节省。
