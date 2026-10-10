# 算法工程工作流

[Algorithm Engineering Agent](../../agents/algorithm-engineering-agent/AGENT.md) 负责组织需求、调研、可行性、架构和阶段交付；[Workflow Skill](../../skills/algorithm-engineering-workflow/SKILL.md) 提供对应的证据标准与方法。Agent 文件是可读取的指令入口，不是独立运行程序；安装脚本只安装 Skills。

使用 Agent 时让客户端读取其 `AGENT.md`。在支持 Skill 的客户端中，可显式调用 `$algorithm-engineering-workflow`，也可由客户端根据描述选择。客户端是否实际自动触发，需要在该客户端中验证。

示例请求：

> 使用 algorithm-engineering-agent，为人脸与制服合规检测完成 Standard 深度的需求分析、GitHub 源码调研、模块化架构、分阶段计划和评测方案。先识别关键不确定性；没有实际数据时给出验证计划，不声称准确率已经验证。

Quick 适合范围明确的算法比较；Standard 适合新的算法工程需求；Deep 适合源码审查和关键技术风险验证。研究或方案授权不等于修改项目、训练付费资源或部署授权。

工作流以声明、源码检查、运行复现和领域数据验证区分证据。交付应让用户能追溯技术选择、验收方法和阶段继续条件。领域边界见 [人脸与制服示例](../../skills/algorithm-engineering-workflow/references/example-uniform-case.md)。

验证命令：

```bash
python3 scripts/validate_skills.py
python3 -m unittest discover -s tests -v
```

[行为场景](../../tests/skill-scenarios.md) 用于人工或独立模型评估；单元测试通过不代表这些模型行为已验证。
