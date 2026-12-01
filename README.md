# 企业开发 Skills

四份精简的 Agent Skills，覆盖现状追踪、技术方案与实施、复杂故障定位和变更审查。按任务选用，后续阶段可以复用已有的链路证据、代码差异和验证结果。

| 技能 | 适用场景 |
| --- | --- |
| [`trace-flow`](skills/trace-flow/SKILL.md) | 只读追踪现有业务链路、共享调用范围和版本取值差异 |
| [`implement-change`](skills/implement-change/SKILL.md) | 技术方案、业务逻辑和组件变更。优先复用现有实现，提取真实重复逻辑 |
| [`diagnose-failure`](skills/diagnose-failure/SKILL.md) | 复杂回归、间歇故障、跨层异常或原因未明的 CI 失败 |
| [`review-change`](skills/review-change/SKILL.md) | 审查工作区差异、提交或 PR |

## 在 Codex 中安装

在 Codex 中发送以下消息，一次安装四份技能。

```text
$skill-installer 请从 Kforward/skills 的 main 分支安装 skills/trace-flow、skills/implement-change、skills/diagnose-failure 和 skills/review-change。
```

安装后可用 `$trace-flow`、`$implement-change`、`$diagnose-failure` 或 `$review-change` 显式调用。

遇到长构建或测试输出时，`diagnose-failure` 可按需使用[本地日志捕获](skills/diagnose-failure/references/large-output.md)。原始输出留在临时文件，工具只返回退出码和有限的失败片段。

## 随项目使用

[下载 ZIP](https://github.com/Kforward/skills/archive/refs/heads/main.zip) 后，将 `skills/` 下需要的技能目录复制到目标仓库的 `.agents/skills/`。
