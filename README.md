# 企业开发 Skills

六份精简的 Agent Skills，覆盖现状追踪、技术方案与实施、复杂故障定位、变更审查、模块说明维护和技能复盘。按任务选用，后续阶段可以复用链路证据和验证结果。

| 指令 | 适用场景 |
| --- | --- |
| [`$trace`](skills/trace/SKILL.md) | 只读追踪业务链路、共享调用与字段取值，按需对比历史分支和版本 |
| [`$impl`](skills/impl/SKILL.md) | 技术方案、业务逻辑和组件变更。查找可复用实现，按现有结构放置代码 |
| [`$debug`](skills/debug/SKILL.md) | 复杂回归、间歇故障、跨层异常或原因未明的 CI 失败 |
| [`$review`](skills/review/SKILL.md) | 审查工作区差异、提交或 PR |
| [`$mdoc`](skills/mdoc/SKILL.md) | 维护模块说明，按需扫描项目、整理根 `AGENTS.md` 或记录版本 |
| [`$scheck`](skills/scheck/SKILL.md) | 主动调用，复盘聊天或对照测试技能触发、验收和 Token 用量 |

## 在 Codex 中安装

在 Codex 中发送以下消息，一次安装六份技能。

```text
$skill-installer 请从 Kforward/skills 的 main 分支安装 skills/trace、skills/impl、skills/debug、skills/review、skills/mdoc 和 skills/scheck。
```

升级时同步更新项目指令中的旧名称。`trace-flow` → `trace`，`implement-change` → `impl`，`diagnose-failure` → `debug`，`review-change` → `review`，`maintain-module-guides` → `mdoc`。

### 首装并初始化项目（可选）

在目标项目打开 Codex，选择一条请求同时完成安装和初始化。首装成功后，Agent 按[根级指令规范](skills/mdoc/references/root-agents.md)处理一次当前项目的 `AGENTS.md`。

```text
$skill-installer 安装 Kforward/skills 的 skills/mdoc，首装成功后执行一次 $mdoc a。
```

遇到长构建或测试输出时，`debug` 可按需使用[本地日志捕获](skills/debug/references/large-output.md)。原始输出留在临时文件，工具只返回退出码和有限的失败片段。

## 随项目使用

[下载 ZIP](https://github.com/Kforward/skills/archive/refs/heads/main.zip) 后，将 `skills/` 下需要的技能目录复制到目标仓库的 `.agents/skills/`。

### 将模块说明纳入交付

要把模块说明纳入交付时，可将以下约定合并到目标仓库根目录的 `AGENTS.md`。任务涉及子目录时，按代码入口和相对链接查找就近说明。

```markdown
- 业务变更使用 `impl`，新增文件沿用同职责代码的目录和依赖约定。
- 新增模块、说明中的入口或调用契约发生变化，或实际复用的模块缺说明时，使用 `mdoc` 维护相关说明。
```

### 主动维护项目说明

在目标项目的 Codex 聊天中使用以下指令。

| 指令 | 作用 |
| --- | --- |
| `$mdoc` | 维护本次涉及的模块 |
| `$mdoc a` | 创建或核查根 `AGENTS.md`。已有文件仅在确有缺口或约定变化时更新 |
| `$mdoc s` | 扫描当前项目并生成或完善说明 |
| `$mdoc s src/services` | 只扫描指定目录并生成或完善说明 |
| `$mdoc p` | 只盘点当前项目的说明缺口 |
| `$mdoc p src/services` | 只盘点指定目录的说明缺口 |
| `$mdoc v` | 主动记录当前分支的已提交快照并更新总览 |
| `$mdoc v v0.0.1` | 记录指定的 Git 标签、分支或提交 |

版本记录和总览位于目标项目的 `docs/version-docs-file/`。说「刷新版本索引」可单独维护总览。对比历史分支时，`$trace` 按需查版本记录并用 Git 核实。

### 主动复盘与评测 Skills

| 指令 | 作用 |
| --- | --- |
| `$scheck` | 检查最近 3 条相关开发聊天 |
| `$scheck r 5` | 检查最近 5 条相关开发聊天 |
| `$scheck t "聊天标题一" "聊天标题二"` | 检查指定聊天，也可传链接或 ID |
| `$scheck e "baseline.jsonl" "candidate.jsonl"` | 对照同一任务的基线和候选日志 |

评测结果包含可核实的技能触发、任务验收和 Token 用量。需要生成日志时，可主动说「`$scheck e`，用 `<基线 Git 引用>` 和当前版本对照跑 `<同一个任务>`」。运行条件、样本和复跑命令见[技能对照评测](skills/scheck/references/evaluation.md)。

## 维护与自检

换设备后可克隆仓库，在根目录按 [AGENTS.md](AGENTS.md) 继续维护。使用 Python 3.8 或更新版本运行自检。

```powershell
python -B -X utf8 -m unittest discover -s tests -v
```
