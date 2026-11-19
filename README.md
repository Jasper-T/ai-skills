# AI Agents

![Agent 架构概念总览](docs/assets/agent-architecture.png)

上图是本仓库的概念总览图。当前仓库主要覆盖 Agent、Skills 及相关配置与规范，不代表已完整实现图中的 Runtime、MCP、A2A 等基础设施。

这个仓库维护我的 AI Agent、Skill 和相关维护说明，是这些能力的唯一源码仓库。GitHub 仓库地址仍为 `Jasper-T/ai-skills`。

## 结构与职责

| 位置 | 职责 |
| --- | --- |
| [agents/](agents/) | 面向完整目标的工作流编排，包含 [coding-agent](agents/coding-agent/AGENT.md) 与 [algorithm-engineering-agent](agents/algorithm-engineering-agent/AGENT.md) |
| [skills/](skills/) | 独立、可复用的能力或工作流 |
| [agent-collaboration-protocol/](agent-collaboration-protocol/README.md) | 实验性 Agent 协作协议，包含启用方式和行为评估场景 |
| [docs/](docs/) | 设计或维护说明，包含 [Skill 安装与维护](docs/maintenance.md) 与 [算法工程工作流](docs/algorithm-engineering/README.md) |
| [AGENTS.md](AGENTS.md) | 维护本仓库时适用的 Skill 设计执行规则 |
| [scripts/](scripts/) 与 [tests/](tests/) | 已有的 Skill 安装、同步、检查工具及验证用例 |

Agent 面向完整目标，组织多个能力完成任务；Skill 面向单一、可复用的能力或工作流。使用 Agent 时读取对应的 `AGENT.md`；现有安装脚本只安装 Skills。

当前 Skills：

- [algorithm-engineering-workflow](skills/algorithm-engineering-workflow/SKILL.md)：算法需求调研、源码审查、架构、阶段规划和评测。
- [change-planning](skills/change-planning/SKILL.md)：修改前规划和范围确认。
- [document-writing](skills/document-writing/SKILL.md)：规范文档编写与修改，隔离对话上下文和协作过程。
- [git-commit-message](skills/git-commit-message/SKILL.md)：生成和检查 Conventional Commits 提交消息，提交前核对项目文档是否同步。
- [skill-repo-sync](skills/skill-repo-sync/SKILL.md)：维护 Skill 源码、安装及同步。

## Skill 设计原则

1. **只写模型默认不会稳定做到的事**：规则应补足实际行为缺口。
2. **只保留特有信息**：优先记录非显然约束、明确决策和工作流边界。
3. **保持最小必要信息量**：删除不会实质改善行为的指令。
4. **保持职责边界清晰**：每个 Skill 负责一个能清楚描述的能力或工作流。
5. **只固化值得固化的问题**：针对反复出现的问题、非显然约束或高代价失误增加规则。
6. **约束必要结果，不干预无关过程**：只有过程本身重要时才规定实现步骤。

## 安装与维护

```bash
git clone git@github.com:Jasper-T/ai-skills.git
cd ai-skills
./scripts/install.sh
```

默认以符号链接安装到 `~/.agents/skills/`；后续运行 `./scripts/update.sh` 快进同步并安装新增 Skill。

复制安装、自定义目录、冲突恢复、安装检查与验证命令见 [Skill 安装与维护](docs/maintenance.md)。
