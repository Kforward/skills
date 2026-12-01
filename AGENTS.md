# Kforward/skills 维护说明

本仓库维护可跨项目安装的开发 Skills。技能源码在 `skills/<name>/SKILL.md`，安装方式和短指令见 [README.md](README.md)。

## 改动约定

- 从 `git status` 和当前任务涉及的技能入口开始。先看现有用法和资源，按需读 `references/` 或 `scripts/`。
- 保持技能描述短且触发范围明确。目录名与 `name` 一致。修改调用名、参数或安装路径时，同步 README 和相关引用。
- `$mdoc` 默认维护本次涉及模块，`p` 只读盘点，`s [目录]` 按范围生成。根 `AGENTS.md` 由用户主动调用 `a` 或选择首装初始化时维护，已有文件无实质缺口或变化时保持逐字一致。`$scheck` 由用户主动调用。
- 只改任务涉及的文件。只在用户明确要求时提交或推送。提交按功能点使用中文 Conventional Commits。

## 验证

- 运行 `python -B -X utf8 -m unittest discover -s tests -v`。自检覆盖技能入口、安装路径、引用、调用策略和日志脚本。
- 运行 `git diff --check`。涉及 Codex 调用行为时，在临时项目实跑受影响的指令，核对各模式的读写范围，按实际结果报告。
