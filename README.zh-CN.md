# AI Skills

[English](README.md) · **简体中文**

本仓库收录了 5 个可安装的 Skill 和 2 个 Agent 工作流。每个 Skill 负责一项具体任务，Agent 则将多项技能串联起来。点击下方名称即可查看完整指令。

## 技能目录

| Skill | 适用场景 |
| --- | --- |
| [change-planning](skills/change-planning/SKILL.md) | 先只读分析项目，列出分步计划，确认范围后再动手修改。 |
| [algorithm-engineering-workflow](skills/algorithm-engineering-workflow/SKILL.md) | 根据算法需求对比候选实现，审查源码，制定分阶段开发和评测计划。 |
| [document-writing](skills/document-writing/SKILL.md) | 将工作笔记整理成面向读者的文档，避免把内部讨论和修改过程写进正文。 |
| [git-commit-message](skills/git-commit-message/SKILL.md) | 检查相关文档是否需要更新，根据暂存区的改动起草符合 Conventional Commits 规范的提交消息。 |
| [skill-repo-sync](skills/skill-repo-sync/SKILL.md) | 在 GitHub 集中维护个人 Skill 源码，并在多台设备间同步安装。 |

## 快速开始

在 Bash 中运行以下命令即可安装全部技能。安装脚本默认在 `~/.agents/skills/` 下创建符号链接，请保留克隆后的仓库目录。

```bash
git clone https://github.com/Jasper-T/ai-skills.git
cd ai-skills
./scripts/install.sh
```

在编程助手的技能列表中确认安装结果。如果没有看到新技能，重启客户端后再检查。可以在已有暂存改动的项目中试试这条指令：

> 请用 `git-commit-message` 为暂存区的改动起草提交消息，指出哪些文档需要同步更新。保持文件和暂存区不变，不要执行提交。

更新前请确保工作区干净，当前分支已设置上游。在仓库根目录运行 `./scripts/update.sh`，可快进更新源码。只有本地分支与上游一致时，脚本才会继续安装新增技能。

如果客户端需要使用副本，首次安装时运行 `./scripts/install.sh --copy`，更新时运行 `./scripts/update.sh --copy --force`。后者会先备份再替换目标目录中的同名内容。

自定义安装路径、检查安装状态和故障恢复方法见[安装与维护指南](docs/maintenance.md)。

## Agent 工作流

安装脚本只安装技能。需要组合多项技能完成任务时，可以让编程助手读取对应的 `AGENT.md` 文件。

- [Coding Agent](agents/coding-agent/AGENT.md) 负责从确认改动范围到实现、验证和审查的完整流程。
- [Algorithm Engineering Agent](agents/algorithm-engineering-agent/AGENT.md) 将算法需求转化为技术选型和开发计划，详见[工作流示例](docs/algorithm-engineering/README.md)。

## 协作协议与设计文档

- 实验性的 [Agent 协作协议](agent-collaboration-protocol/README.md) 约定了如何澄清意图、质疑假设和跟踪目标变化，启用方式见协议说明。
- [Python 包发布工作流](docs/python-package-release/README.md) 介绍 GitHub Actions 与 PyPI 的发布方案，目前处于设计阶段。

<details>
<summary>Agent 架构概览</summary>

![Agent 架构概念图](docs/assets/agent-architecture.png)

这张图展示了更完整的架构设想。本仓库提供 Agent 和 Skill 的指令及配套工具，图中的 Runtime、MCP、A2A 等基础设施尚未完整实现。

</details>

## 可选的 OpenCode 配置工具

[set_api.sh](scripts/set_api.sh) 使用 `OPENAI_BASE_URL` 和 `OPENAI_API_KEY` 查询模型列表，更新 OpenCode 的 `internal` 提供方。安装或更新技能时不会运行此脚本。

**密钥存储**　请仅使用可信的 HTTPS 地址。脚本会将密钥以明文写入本地 OpenCode 配置。旧配置的备份也可能包含密钥，请勿分享或提交这些文件。

## Skill 设计原则

每个 Skill 只承担一项明确的职责。优先记录反复出现的问题、代价高昂的错误，以及模型难以稳定推断的决策。写清必须达到的结果，只有在步骤本身很重要时才规定具体做法。

参阅[编写规范](AGENTS.md)、[维护脚本](scripts/)和[测试用例](tests/)。
