# 企业开发 Skills

六份采用 Agent Skills 规范的开发技能，统一使用 `lk-` 前缀。按任务选用，后续阶段可以复用链路证据和验证结果。

| 指令 | 适用场景 |
| --- | --- |
| [`lk-trace`](skills/lk-trace/SKILL.md) | 只读追踪业务链路、共享调用与字段取值，按需对比历史分支和版本 |
| [`lk-impl`](skills/lk-impl/SKILL.md) | 技术方案、业务逻辑和组件变更。查找可复用实现，按现有结构放置代码 |
| [`lk-debug`](skills/lk-debug/SKILL.md) | 复杂回归、间歇故障、跨层异常或原因未明的 CI 失败 |
| [`lk-review`](skills/lk-review/SKILL.md) | 审查工作区差异、提交或 PR |
| [`lk-mdoc`](skills/lk-mdoc/SKILL.md) | 维护模块说明，按需扫描项目、整理根 `AGENTS.md` 或记录版本 |
| [`lk-scheck`](skills/lk-scheck/SKILL.md) | 主动调用，复盘聊天或对照测试技能触发、验收和 Token 用量 |

## 跨 Agent 安装与调用

从 `skills/` 复制所需的完整技能目录到客户端的项目技能目录。[各客户端的目录、调用示例和手动触发方式](docs/agent-compatibility.md)

## 在 Codex 中安装

在 Codex 中发送以下消息，一次安装六份技能。

```text
$skill-installer 请从 Kforward/skills 的 main 分支安装 skills/lk-trace、skills/lk-impl、skills/lk-debug、skills/lk-review、skills/lk-mdoc 和 skills/lk-scheck。
```

在 `$` 菜单输入 `lk-` 可筛选这一组。升级时同步更新项目指令中的调用名，例如 `$trace` → `$lk-trace`。安装新版后将旧名技能移到扫描目录外备份。

### 首装并初始化项目（可选）

在目标项目打开 Codex，选择一条请求同时完成安装和初始化。首装成功后，Agent 按[根级指令规范](skills/lk-mdoc/references/root-agents.md)处理一次当前项目的 `AGENTS.md`。

```text
$skill-installer 安装 Kforward/skills 的 skills/lk-mdoc，首装成功后执行一次 $lk-mdoc a。
```

遇到长构建或测试输出时，`lk-debug` 可按需使用[本地日志捕获](skills/lk-debug/references/large-output.md)。原始输出留在临时文件，工具只返回退出码和有限的失败片段。

## 随项目使用

[下载 ZIP](https://github.com/Kforward/skills/archive/refs/heads/main.zip) 后，将 `skills/` 下需要的目录复制到[对应客户端的项目技能目录](docs/agent-compatibility.md)。

### 将模块说明纳入交付

要把模块说明纳入交付时，可将以下约定合并到目标仓库根目录的 `AGENTS.md`。任务涉及子目录时，按代码入口和相对链接查找就近说明。

```markdown
- 业务变更使用 `lk-impl`，新增文件沿用同职责代码的目录和依赖约定。
- 新增模块、说明中的入口或调用契约发生变化，或实际复用的模块缺说明时，使用 `lk-mdoc` 维护相关说明。
```

### 主动维护项目说明

以下示例采用 Codex 的 `$` 调用方式。其他客户端使用[相同名称和参数](docs/agent-compatibility.md)。

| 指令 | 作用 |
| --- | --- |
| `$lk-mdoc` | 维护本次涉及的模块 |
| `$lk-mdoc a` | 创建或核查根 `AGENTS.md`。已有文件仅在确有缺口或约定变化时更新 |
| `$lk-mdoc s` | 扫描当前项目并生成或完善说明 |
| `$lk-mdoc s src/services` | 只扫描指定目录并生成或完善说明 |
| `$lk-mdoc p` | 只盘点当前项目的说明缺口 |
| `$lk-mdoc p src/services` | 只盘点指定目录的说明缺口 |
| `$lk-mdoc v` | 主动记录当前分支的已提交快照并更新总览 |
| `$lk-mdoc v v0.0.1` | 记录指定的 Git 标签、分支或提交 |

版本记录和总览位于目标项目的 `docs/version-docs-file/`。说「刷新版本索引」可单独维护总览。对比历史分支时，`lk-trace` 按需查版本记录并用 Git 核实。

### 主动复盘与评测 Skills

| 指令 | 作用 |
| --- | --- |
| `$lk-scheck` | 按当前 Agent 可读取的范围检查最近 3 条相关开发聊天 |
| `$lk-scheck r 5` | 检查最近 5 条相关开发聊天 |
| `$lk-scheck t "聊天标题一" "聊天标题二"` | 检查指定聊天，也可传链接、ID 或提供对话片段 |
| `$lk-scheck e "baseline.jsonl" "candidate.jsonl"` | 对照同一任务的两份 Codex 日志 |
| `lk-scheck e "baseline.json" "candidate.json"` | 对照同一 Agent 的两份用量摘要 |

评测结果包含可核实的技能触发、任务验收和 Token 用量。需要生成日志时，可主动指定基线 Git 引用、候选版本和同一个任务。运行条件、样本和复跑命令见[技能对照评测](skills/lk-scheck/references/evaluation.md)。

## 维护与自检

换设备后可克隆仓库，在根目录按 [AGENTS.md](AGENTS.md) 继续维护。使用 Python 3.8 或更新版本运行自检。

```powershell
python -B -X utf8 -m unittest discover -s tests -v
```
