# 企业开发 Skills

五份精简的 Agent Skills，覆盖现状追踪、技术方案与实施、复杂故障定位、变更审查和模块说明维护。按任务选用，后续阶段可以复用链路证据和验证结果。

| 技能 | 适用场景 |
| --- | --- |
| [`trace-flow`](skills/trace-flow/SKILL.md) | 只读追踪现有业务链路、共享调用范围和版本取值差异 |
| [`implement-change`](skills/implement-change/SKILL.md) | 技术方案、业务逻辑和组件变更。查找可复用实现，按现有结构放置代码 |
| [`diagnose-failure`](skills/diagnose-failure/SKILL.md) | 复杂回归、间歇故障、跨层异常或原因未明的 CI 失败 |
| [`review-change`](skills/review-change/SKILL.md) | 审查工作区差异、提交或 PR |
| [`maintain-module-guides`](skills/maintain-module-guides/SKILL.md) | 给新增、改动或实际复用的组件、工具和业务模块维护 Agent 说明 |

## 在 Codex 中安装

在 Codex 中发送以下消息，一次安装五份技能。

```text
$skill-installer 请从 Kforward/skills 的 main 分支安装 skills/trace-flow、skills/implement-change、skills/diagnose-failure、skills/review-change 和 skills/maintain-module-guides。
```

安装后可用 `$trace-flow`、`$implement-change`、`$diagnose-failure`、`$review-change` 或 `$maintain-module-guides` 显式调用。

遇到长构建或测试输出时，`diagnose-failure` 可按需使用[本地日志捕获](skills/diagnose-failure/references/large-output.md)。原始输出留在临时文件，工具只返回退出码和有限的失败片段。

## 随项目使用

[下载 ZIP](https://github.com/Kforward/skills/archive/refs/heads/main.zip) 后，将 `skills/` 下需要的技能目录复制到目标仓库的 `.agents/skills/`。

### 将模块说明纳入交付

需要固定执行时，将以下约定合并到目标仓库根目录的 `AGENTS.md`。任务涉及子目录时，按代码入口和相对链接按需读取就近说明。

```markdown
- 业务变更使用 `implement-change`，新增文件沿用同职责代码的目录和依赖约定。
- 交付前使用 `maintain-module-guides`，核对新增、改动和实际复用模块的说明。
```
