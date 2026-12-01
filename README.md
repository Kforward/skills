# 企业开发 Skills

六份精简的 Agent Skills，覆盖现状追踪、技术方案与实施、复杂故障定位、变更审查、模块说明维护和技能复盘。按任务选用，后续阶段可以复用链路证据和验证结果。

| 技能 | 适用场景 |
| --- | --- |
| [`trace-flow`](skills/trace-flow/SKILL.md) | 只读追踪现有业务链路、共享调用范围和版本取值差异 |
| [`implement-change`](skills/implement-change/SKILL.md) | 技术方案、业务逻辑和组件变更。查找可复用实现，按现有结构放置代码 |
| [`diagnose-failure`](skills/diagnose-failure/SKILL.md) | 复杂回归、间歇故障、跨层异常或原因未明的 CI 失败 |
| [`review-change`](skills/review-change/SKILL.md) | 审查工作区差异、提交或 PR |
| [`mdoc`](skills/mdoc/SKILL.md) | 随变更维护 Agent 说明，或按需扫描既有项目并建档 |
| [`scheck`](skills/scheck/SKILL.md) | 主动调用，按最近或指定聊天核验和优化已有 Skills |

## 在 Codex 中安装

在 Codex 中发送以下消息，一次安装六份技能。

```text
$skill-installer 请从 Kforward/skills 的 main 分支安装 skills/trace-flow、skills/implement-change、skills/diagnose-failure、skills/review-change、skills/mdoc 和 skills/scheck。
```

安装后可用 `$trace-flow`、`$implement-change`、`$diagnose-failure`、`$review-change`、`$mdoc` 或 `$scheck` 显式调用。升级时将项目指令中的 `maintain-module-guides` 改为 `mdoc`。

遇到长构建或测试输出时，`diagnose-failure` 可按需使用[本地日志捕获](skills/diagnose-failure/references/large-output.md)。原始输出留在临时文件，工具只返回退出码和有限的失败片段。

## 随项目使用

[下载 ZIP](https://github.com/Kforward/skills/archive/refs/heads/main.zip) 后，将 `skills/` 下需要的技能目录复制到目标仓库的 `.agents/skills/`。

### 将模块说明纳入交付

需要固定执行时，将以下约定合并到目标仓库根目录的 `AGENTS.md`。任务涉及子目录时，按代码入口和相对链接按需读取就近说明。

```markdown
- 业务变更使用 `implement-change`，新增文件沿用同职责代码的目录和依赖约定。
- 交付前使用 `mdoc`，核对新增、改动和实际复用模块的说明。
```

### 扫描既有项目（可选）

在目标项目的 Codex 聊天中使用以下指令。

| 指令 | 作用 |
| --- | --- |
| `$mdoc` | 维护本次涉及的模块 |
| `$mdoc s` | 扫描当前项目并生成或完善说明 |
| `$mdoc s src/services` | 只扫描指定目录并生成或完善说明 |
| `$mdoc p` | 只盘点当前项目的说明缺口 |
| `$mdoc p src/services` | 只盘点指定目录的说明缺口 |

### 复盘 Skills

| 指令 | 作用 |
| --- | --- |
| `$scheck` | 检查最近 3 条相关开发聊天 |
| `$scheck r 5` | 检查最近 5 条相关开发聊天 |
| `$scheck t "聊天标题一" "聊天标题二"` | 检查指定聊天，也可传链接或 ID |
