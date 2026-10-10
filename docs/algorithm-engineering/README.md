# 算法工程工作流

[Algorithm Engineering Agent](../../agents/algorithm-engineering-agent/AGENT.md) 负责组织需求、调研、可行性、架构和阶段交付；[Workflow Skill](../../skills/algorithm-engineering-workflow/SKILL.md) 提供对应的证据标准与方法。Agent 文件是可读取的指令入口，不是独立运行程序；安装脚本只安装 Skills。

使用 Agent 时让客户端读取其 `AGENT.md`。在支持 Skill 的客户端中，可显式调用 `$algorithm-engineering-workflow`，也可由客户端根据描述选择。客户端是否实际自动触发，需要在该客户端中验证。

示例请求：

> 使用 algorithm-engineering-agent，为人脸与制服合规检测完成 Standard 深度的需求分析、GitHub 源码调研、模块化架构、分阶段计划和评测方案。先识别关键不确定性；没有实际数据时给出验证计划，不声称准确率已经验证。

默认采用 Standard；范围明确的算法比较采用 Quick，源码审查和关键技术风险验证采用 Deep；尊重用户显式选择的深度。研究或方案授权不等于修改项目、训练付费资源或部署授权。

Agent 根据输入、输出、失败成本和部署约束识别任务，可涉及多个领域；仅在歧义会改变方案时询问，不要求先填写领域类别。评测方法随任务选择，不确定的方法查证后使用；视觉示例中的指标不适用于所有算法任务。

续接工作时恢复当前阶段、已有证据、未决问题和下一步条件，仅重查受变化影响的证据。证据足以支持当前决策后结束调研；仅提供实际可行的备选。缺少验证条件时交付条件性结论，测量失败时给出重做、缩减范围或停止的依据。

工作流以声明、源码检查、运行复现和领域数据验证区分证据。交付应让用户能追溯技术选择、验收方法和阶段继续条件。领域边界见 [人脸与制服示例](../../skills/algorithm-engineering-workflow/references/example-uniform-case.md)。

验证命令：

```bash
python3 scripts/validate_skills.py
python3 -m unittest discover -s tests -v
```

[行为场景](../../tests/skill-scenarios.md) 用于人工或独立模型评估；单元测试通过不代表这些模型行为已验证。
