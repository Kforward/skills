# 跨 Agent 使用说明

将 `skills/` 下需要的 `lk-*` 目录完整复制到项目内下表对应位置。每个技能的 `SKILL.md`、`references/` 和 `scripts/` 随目录一起使用。已有其他安装位置时，选一个客户端能识别的位置，便于升级和避免重复发现。

| 客户端 | 推荐项目目录 | 手动调用示例 |
| --- | --- | --- |
| Codex | `.agents/skills/` | `$lk-trace 梳理支付回跳`。[Codex 文档](https://learn.chatgpt.com/docs/build-skills) |
| Claude Code | `.claude/skills/` | `/lk-trace 梳理支付回跳`。[Claude Code 文档](https://code.claude.com/docs/en/skills) |
| Cursor 编辑器 / Grok Build Agents Window | `.cursor/skills/` | `/lk-trace 梳理支付回跳`。[Cursor 技能说明](https://cursor.com/changelog/2-4) · [Agents Window 文档](https://docs.grok.com/build/agents-window/skills) |
| Gemini CLI | `.agents/skills/` | `/skills list` 查看，然后输入「使用 `lk-trace` 梳理支付回跳」。[Gemini CLI 文档](https://geminicli.com/docs/cli/skills/) |
| GitHub Copilot（VS Code / CLI） | `.github/skills/` | `/lk-trace 梳理支付回跳`。[VS Code 文档](https://code.visualstudio.com/docs/agents/reference/agent-skills-reference) · [Copilot CLI 文档](https://docs.github.com/en/copilot/how-tos/copilot-cli/customize-copilot/add-skills) |
| OpenCode | `.agents/skills/` | `@lk-trace 梳理支付回跳`。[OpenCode 文档](https://opencode.ai/docs/skills) |
| Devin Local | `.devin/skills/`，也支持旧 `.windsurf/skills/` | `/lk-trace 梳理支付回跳`。[Devin Local 文档](https://docs.devin.ai/desktop/devin-local/customizations) |

团队共用一份技能时，可在已确认支持该路径的客户端之间共享 `.agents/skills/`。其他支持 Agent Skills 的客户端使用各自的发现目录和点名方式。

## 主动触发的操作

- `lk-mdoc a` 维护项目根 `AGENTS.md`，`s [目录]` 生成模块说明，`p [目录]` 只读盘点，`v [Git 引用]` 维护版本记录。命令跟在技能名后，例如 `/lk-mdoc p src/services`。采用自然语言的客户端可说「使用 `lk-mdoc p` 盘点 `src/services`」。
- `lk-scheck r 5` 复盘最近的相关聊天，`t <引用>` 核查指定对话，`e <基线记录> <候选记录>` 对照运行结果。读取范围以当前 Agent 能访问的对话和用户提供的片段为准。Codex 使用技能内的 `agents/openai.yaml` 限制为手动调用。Claude Code、Cursor 和 Copilot 可在**已安装**的 `lk-scheck/SKILL.md` 的 YAML 头部加 `disable-model-invocation: true`，使用斜杠命令启动。其他客户端通过显式点名启动复盘。[评测数据格式](../skills/lk-scheck/references/evaluation.md) · [Copilot CLI 调用策略](https://docs.github.com/en/copilot/reference/copilot-cli-reference/cli-command-reference)

## 项目规则和运行证据

`lk-mdoc a` 维护共享的根 `AGENTS.md`。团队需要在 Claude Code 中加载同一份规则时，可在根 `CLAUDE.md` 引用 `@AGENTS.md`。Gemini CLI 可将 `AGENTS.md` 加入现有 `context.fileName` 配置。[Claude Code 导入规则](https://code.claude.com/docs/en/memory#import-additional-files) · [Gemini CLI 项目上下文](https://geminicli.com/docs/cli/gemini-md/)

脚本按技能指引调用本机 Python 和现有命令。`lk-scheck e` 可读取 Codex JSONL，或读取其他 Agent 整理出的用量 JSON。对照时沿用同一客户端和模型的测量口径。

## Codex 图标

每个技能通过 `agents/openai.yaml` 的 `interface.icon_small` 和 `interface.icon_large` 指向 `assets/icon.svg`。路径从技能目录起算，两个尺寸可共用同一份 SVG。复制完整技能目录时会一并带上这些界面资源。[Codex 界面配置](https://learn.chatgpt.com/docs/build-skills#optional-metadata)
