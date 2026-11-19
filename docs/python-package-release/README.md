# Python 包发布工作流：GitHub Actions 与 PyPI

核实日期：2026-10-20。面向维护者，用于跨项目发布流程设计及后续 agent/skill 的需求设计。配套材料：[Actions 设计](workflow-design.md)、[pip/uv 验证命令](user-validation.md)。本文是设计文档；其中建议的通用适配器尚未实现。

## 1. 发布的基本约束

发布对象是“确定源码与工具版本产生、完整验收通过的一组文件”。提交、tag、GitHub Release、PyPI 版本是不同对象，必须用提交号、文件清单和 SHA256 建立关联。正式上传后不能用相同文件名覆盖内容；恢复流程应优先复用原始文件，修复内容则使用新版本。[PyPI 帮助](https://pypi.org/help/#file-name-reuse)

本流程把要求分成三类：

| 类别 | 内容 |
| --- | --- |
| 通用必需项 | 明确包身份与支持承诺；版本和许可核对；依赖与安装验收；隔离构建；元数据及内容检查；同批制品可追踪；全部必需检查成功才发布；权限与授权范围明确；发布后验证；失败证据与恢复路径 |
| 条件适用或可选增强 | 已用锁文件的项目必须检查锁文件；二进制项目必须构建和测试其 wheel 矩阵。TestPyPI、硬件实测、签名 tag、额外证明材料、依赖最低版本测试、自由线程/PyPy、预发布和定时依赖兼容性测试按承诺选用 |
| ai-inference 专属策略 | MIT、`vMAJOR.MINOR.PATCH`、`ai_inference.__version__`、ONNX/CUDA/Ascend extras、CPU/GPU 互斥、指定 runner 与 Python 版本、模型文件禁入、maintainers orphan 分支。不能直接成为其他项目的默认规则 |

GitHub Actions + PyPI 的推荐实现采用 Trusted Publishing；OIDC 不是 Python 打包标准对所有仓库的强制要求。GitHub Release 也不是上传 PyPI 的技术前置条件，本流程要求启用它时与 PyPI 使用相同制品。[PyPA 发布指南](https://packaging.python.org/en/latest/guides/publishing-package-distribution-releases-using-github-actions-ci-cd-workflows/)

## 2. ai-inference 0.2.2 的证据与经验

### 2.1 已复核事实

源码审查基线：[12f7c2c6c02aebdc4edb6765dfc7ebe9c55919ec](https://github.com/Jasper-T/ai-inference/commit/12f7c2c6c02aebdc4edb6765dfc7ebe9c55919ec)。核实时远端 main、发布运行源码、`v0.2.2^{commit}` 一致。`v0.2.2` 是 annotated tag，其 tag 对象为 `833188e1e6b1542d6220c411cc8b6aed5a7d0e3e`；tag 对象号与提交号不同是正常情况。远端证据：[main ref](https://api.github.com/repos/Jasper-T/ai-inference/git/ref/heads/main)、[tag ref](https://api.github.com/repos/Jasper-T/ai-inference/git/ref/tags/v0.2.2)。

[发布运行 38690935276](https://github.com/Jasper-T/ai-inference/actions/runs/38690935276) 为 tag push，首次运行成功；[运行 API](https://api.github.com/repos/Jasper-T/ai-inference/actions/runs/38690935276) 与 [jobs API](https://api.github.com/repos/Jasper-T/ai-inference/actions/runs/38690935276/jobs) 显示 13 个 job 全部成功：6 个 Linux package、4 个 Windows runtime、verify、publish、publish-index。[GitHub Release](https://github.com/Jasper-T/ai-inference/releases/tag/v0.2.2) 为正式公开版本，[PyPI 0.2.2](https://pypi.org/project/ai-inference/0.2.2/) 存在 wheel 和 sdist，核实时均未 yank。

2026-10-20 从 PyPI 下载实际文件计算 SHA256，与 PyPI JSON 及 GitHub Release API 的附件 digest 一致：

| 文件 | SHA256 |
| --- | --- |
| `ai_inference-0.2.2-py3-none-any.whl` | `17e22d7fb7a57a08f2a6fe7fe5752d44b9a3dda36b645423f05d9323e65ec49f` |
| `ai_inference-0.2.2.tar.gz` | `9c1db8ceeb70e0aab9eb34df8f9484fcd332d00b87ec53aaa09d4ada745f47a7` |

证据接口：[PyPI JSON](https://pypi.org/pypi/ai-inference/0.2.2/json)、[Release API](https://api.github.com/repos/Jasper-T/ai-inference/releases/tags/v0.2.2)。下载文件检查证实：wheel 元数据版本 2.4、包版本 0.2.2、`Requires-Python: >=3.10`、MIT 表达式及 LICENSE 声明齐全，含 `py.typed`，`Requires-Dist` 没有直接 URL；sdist 含 `requirements/ascend.txt`，没有维护者发布计划/审查文档。

本次复核没有重新发布，也没有重新执行完整设备或全部平台测试。Actions 成功记录证明该次运行的检查成功；本次公网文件下载和哈希复核证明文件可取得及一致，不能单独证明完整依赖安装、模型精度或设备运行。

### 2.2 实际发布链路

| 实现 | 已实现的保证 | 适用边界 |
| --- | --- | --- |
| [package.yml](https://github.com/Jasper-T/ai-inference/blob/12f7c2c6c02aebdc4edb6765dfc7ebe9c55919ec/.github/workflows/package.yml) | push/PR/手动/可复用验收；Linux x86_64、aarch64 × Python 3.10/3.11/3.12；锁、lint/format、SDK/服务测试、构建、Twine、清洁安装 | Windows 是 CPU/GPU 安装检查，不是全部测试矩阵；没有 macOS 验收记录 |
| [release.yml](https://github.com/Jasper-T/ai-inference/blob/12f7c2c6c02aebdc4edb6765dfc7ebe9c55919ec/.github/workflows/release.yml) | `publish` 依赖 verify 与完整 acceptance；`publish-index` 经 publish 间接依赖完整验收；tag push 上传 PyPI，手动可选 GitHub/TestPyPI/PyPI | tag push 已是发布触发器；不能把推 tag 当纯只读或无副作用操作 |
| verify job | 固定 tag 源码；默认分支读取发布工具后记录 tools SHA；固定 uv 0.12.5、构建约束及 SOURCE_DATE_EPOCH；打包后上传 bundle | 工具与源码可以不同提交，这是显式策略；必须同时留证。各验收矩阵还会自行构建候选包，因此项目并非全流程“只执行一次构建” |
| [check_dist.py](https://github.com/Jasper-T/ai-inference/blob/12f7c2c6c02aebdc4edb6765dfc7ebe9c55919ec/scripts/check_dist.py) | 一 wheel/一 sdist、许可证、无 URL 依赖、文件与元数据/两类制品一致性；两个新环境安装基础包和 service+CPU；仓库外、`-I`、导入路径和版本检查 | “一 wheel”适合此纯 Python 包，不能套到二进制项目；脚本没有单独从 sdist 安装后再跑 smoke |
| [release.py](https://github.com/Jasper-T/ai-inference/blob/12f7c2c6c02aebdc4edb6765dfc7ebe9c55919ec/scripts/release.py) | tag/版本/CHANGELOG；禁止权重、构建副本、字节码；SHA256SUMS；Release 草稿、下载核验后公开；两次远端 tag 核对；正式已有 Release 只接受内容完全一致 | GitHub 草稿可恢复；正式 Release 不静默改写；脚本只接受稳定三段版本，不支持完整 PEP 440 |
| publish-index job | 仅下载同一次运行 bundle，验哈希，复制 wheel/sdist；官方 PyPA Action；只有此 job 获得 OIDC 权限 | 不重新构建或执行项目安装；代码中引用 environment 不能证明账号配置了 required reviewers，审批规则需单独核对 |

“同一批制品”在本项目指 verify 生成的最终 bundle：GitHub 与 PyPI 上传字节相同。跨平台 acceptance 检查的另行构建文件不是最终上传文件。更强的通用方案应让安装矩阵直接消费最终 bundle，见 [Actions 设计](workflow-design.md)。

`uv build` 默认先生成 sdist，再从该 sdist 构建 wheel，因此已有 sdist 可构建性证据；这不等于所有终端平台都能从 sdist 安装，也不等于已有独立 sdist 清洁安装测试。[uv 构建说明](https://docs.astral.sh/uv/concepts/projects/build/)

### 2.3 已有问题及可复用经验

| 实例与证据 | 根因/经验 | 通用化方式 |
| --- | --- | --- |
| Ascend URL 移到独立 requirements；[0.2.1 变更](https://github.com/Jasper-T/ai-inference/blob/12f7c2c6c02aebdc4edb6765dfc7ebe9c55919ec/CHANGELOG.md) 与发行元数据核对 | 依赖规范允许直接 URL，不代表 PyPI 接受带此依赖的发行包；可选 extra 中的 URL 也要检查 | 审计实际 METADATA/PKG-INFO；外部供应商安装方案按项目设计；不要把所有项目都改为空 extra |
| [75bb222](https://github.com/Jasper-T/ai-inference/commit/75bb222)、[365301e](https://github.com/Jasper-T/ai-inference/commit/365301e) 修复 Python 3.10 与平台 wheel 选择 | 单机解锁成功，不能保证其他平台存在依赖 wheel；宽依赖范围可能选到不支持目标环境的版本 | 显式采集支持矩阵；用所选锁工具的平台约束，配合原生安装测试 |
| 保留 `onnx-gpu`，新增 cu12/cu13；[pyproject.toml](https://github.com/Jasper-T/ai-inference/blob/12f7c2c6c02aebdc4edb6765dfc7ebe9c55919ec/pyproject.toml) | 同一个依赖名的不同版本可对应不同 CUDA 系列；跳过 marker 的“不支持组合”可能安装成功但没有后端 | 把“依赖安装”“功能可用”“设备实测”分层；产品承诺决定停止条件，不泛化这些 ORT 版本界限 |
| Windows GPU job 禁止 CPU 包混装，安装时禁用默认 test/dev 组 | 开发组会引入 CPU runtime，污染 GPU 验收；uv conflicts 只约束 uv 解析，不是 pip 安装协议 | 不把 uv 特有互斥当成所有安装器都会强制执行；对必要互斥进行文档和运行时检查 |
| [c5cfd01](https://github.com/Jasper-T/ai-inference/commit/c5cfd01) 修复 SSL 测试替身 | 测试替身破坏旧 Python SSLContext 属性，产生兼容性假失败 | 同样测试代码也需要跨 Python 验证；不要遇到矩阵失败就缩减支持承诺 |
| tag push、旧 tag 手动补发与默认分支工具分离 | 新工作流不会因旧 tag 已存在而自动运行；历史包可能缺当前验收能力 | 明确事件、源码 ref、工具 ref；旧 tag 不能绕过新门禁，源码修复用新版本 |
| maintainers 为独立 orphan 分支，只有四个维护文档；main 与它无共同祖先 | 维护流程与用户文档分离；MANIFEST 同时排除维护文件 | 文档归属是项目策略；无需其他项目照建 orphan 分支。此案例保留，不合并回 main |

旧 PyPI 0.2.1 已由维护者删除是维护记录提供的历史事实；本次未读取 PyPI 账号审计日志，不能独立证明操作者与删除时间。不能因公开页面缺失就推断“从未上传”。删除不应作为通用恢复默认操作。

### 2.4 未证明或仍需增强的项目

当前证据没有证明真实 CUDA/Ascend 推理、生产网关或所有 `>=3.10` Python 均通过验收。3.10–3.12 是已跑矩阵，不是 `>=3.10` 允许范围的上限；未来版本仍需主动验证。CUDAExecutionProvider 出现在列表中只证明该运行时编译包含 provider，不证明设备、驱动或真实推理可用。

当前发布链路没有单独的发布后公网安装 job；本次也没有重新安装全部依赖。environment 的保护配置、PyPI publisher 账号页面未读，不能仅凭 YAML 声称已设人工审批。成功上传支持 OIDC 路径实际工作，但不替代配置审计。固定 Action SHA 与构建后端版本提高可追踪性，不保证整个 runner、解析出的用户依赖或构建字节在未来完全不变。

## 3. 通用阶段与验收契约

“必需”指本次支持契约要求的检查。缺少必需环境、测试未执行、失败、取消、超时或被跳过，都不能当作成功；允许不适用的检查必须在计划中列明原因。输入变化后，只复用仍匹配源码、工具、矩阵和制品摘要的证据。

| 阶段 | 输入 | 动作 | 验收标准与输出证据 | 停止条件 / 人工决策 |
| --- | --- | --- | --- | --- |
| 0 识别 | 仓库、目标索引、任务授权 | 只读检测根目录/monorepo、构建后端、包名与导入名、版本来源、发布入口及现有远端状态 | 项目画像、作用域、源码 SHA、工具 SHA、分发类型、支持矩阵及缺口清单 | 包身份、发布范围或授权有实质歧义时询问；不凭项目名猜导入名 |
| 1 元数据 | pyproject、许可、版本来源、发行说明 | 校对 name、静态/动态 version、Requires-Python、README/URLs、SPDX 与实际许可文件；对现有公共版本接口和 tag 规则核对 | 元数据报告；版本来源唯一或一致；预发布/本地版本策略清楚；正确许可随包发布 | 版本冲突、缺文件、私有包误投公网、版本已占用时停止；许可证变更由维护者决定 |
| 2 依赖 | dependencies/extras、markers、平台、锁文件 | 标准元数据解析；基础/组合/互斥 extras；上下界与平台 wheel；开发依赖分离；已有锁用只校验模式 | 锁未漂移、每个支持组合有安装路径；记录依赖来源与具体解析版本 | 无兼容 wheel 且不允许源码构建；URL/本地路径误入 PyPI 元数据；功能 extra 静默无效时停止 |
| 3 源码测试 | 确定 SHA、测试入口、矩阵 | 运行必要 lint、单元/集成、原生平台与 Python 测试；审查 skip；硬件按承诺执行 | 每个必需测试条目明确成功；JUnit/摘要、日志 URL、skip 原因、环境版本 | 缺测试依赖导致 skip、仅部分矩阵成功、设备验证缺失却要宣称设备支持时停止 |
| 4 正式构建 | 通过的源码、后端/工具约束 | 清洁目录隔离 PEP 517 构建；纯 Python 一份 wheel+sdist；二进制各目标 wheel+一份 sdist | dist 清单准确；记录工具版本、SOURCE_DATE_EPOCH、每文件 SHA256；wheel 可由交付 sdist 构建 | 混入旧包、源码/工具漂移、缺目标 wheel、构建依赖不完整时停止 |
| 5 产物审计 | 冻结 dist | strict Twine；元数据一致性；归档内容、许可/数据/类型标记/入口；敏感文件和非预期大文件审计 | 双格式报告、文件允许/禁止清单、manifest；只包含计划发布的版本与文件 | Twine 失败、文件/哈希异常、源码包不能重建、私密或许可材料缺失时停止 |
| 6 安装验收 | 同一份冻结制品、目标矩阵 | 新 venv；pip/uv 安装；基础与承诺的 extras；依赖检查、仓库外隔离导入、最小功能；sdist 在单独环境重建安装 | 每条结果绑定原始制品 SHA256；安装报告、包版本、导入来源、实际功能输出 | 依赖或导入失败；editable/源码路径伪成功；必需 smoke 未执行时停止 |
| 7 授权与 tag | 完整验收包、notes、目标、现有授权 | 形成可审阅清单；核对远端 tag 不存在或匹配；按策略签名/创建并推送 tag，或验证现有 tag | 授权记录绑定目标、版本、commit、制品摘要和允许动作；远端 peeled tag 匹配 | 无覆盖该动作的授权、tag 被移动或目标不明时暂停；不得静默移动已发布 tag |
| 8 分发 | 已授权同批文件 | GitHub 草稿上传/回下载验哈希再公开；顶层 workflow OIDC 上传 PyPI；上传前再核身份和目标 | Release URL、上传结果、索引文件清单；GitHub/PyPI 与本地哈希一致 | OIDC claim 不符、同名不同字节、部分上传或审批未满足时停止后续动作 |
| 9 公网验证 | 公开版本、manifest、支持矩阵 | 无缓存从明确公网索引下载；哈希核对；独立 pip/uv 环境基础/extra 安装与 smoke | 外部下载与安装证据；来源、时间、解释器、平台、依赖快照、版本和功能结果 | 文件未传播可有限重试；解析/运行失败标为发布后故障，不宣称完成 |
| 10 完成/恢复 | 全部状态、故障与影响 | 记录完成清单；故障时分类、复用原制品补传或新版本修复；必要时提议 yank | 完成报告或未完成项/恢复决策、关联运行与下一步 | yank/delete/修改公开发布资料的授权不足时仅准备方案；不能用删除 Release 冒充撤回 PyPI |

### 3.1 元数据、版本、许可证

通用检查针对构建输出而不是只读 TOML。动态版本可以由 SCM 或后端计算，不能要求所有项目都写静态 `__version__`；若提供它，应与安装元数据一致。版本按 PEP 440 解析，tag 前缀和预发布规则属于项目输入。本地版本标识不用于 PyPI 公共发行。MIT 不能硬编码为通用要求；识别项目确定的 SPDX 表达式、各许可文件与 vendored 内容通知，并确认所用构建后端支持新许可字段。[pyproject 指南](https://packaging.python.org/en/latest/guides/writing-pyproject-toml/)、[版本规范](https://packaging.python.org/en/latest/specifications/version-specifiers/)

### 3.2 依赖、锁文件与兼容性

`uv sync --locked` 和 `uv lock --check` 在已用 uv 的项目中阻止自动更新锁。`--frozen` 不检查锁是否与 pyproject 同步，不能替代该门禁。没有 uv.lock 的库不应为使用本流程而被强制迁移到 uv；采用已有工具的锁/约束校验，并明确可复现范围。[uv 锁与同步](https://docs.astral.sh/uv/concepts/projects/sync/)

uv.lock 固定开发/CI 环境；用户从 wheel 安装时按照 `Requires-Dist` 重新解析，通常不会读取包中附带的 uv.lock。因此锁定测试与公开依赖范围测试是两种证据。必须从最终 wheel 新建环境安装，避免 `tool.uv.sources`、workspace 或 editable 掩盖真实公开依赖；可额外用 `uv build --no-sources` 验证构建不依赖本地 source override。[uv 构建文档](https://docs.astral.sh/uv/concepts/projects/build/)

`tool.uv.required-environments` 主要针对没有 sdist 的依赖要求兼容 wheel，不是跨平台执行测试，也不保证所有依赖都只从 wheel 安装。若项目承诺无需编译安装，再增加 `--only-binary=:all:` 下载/安装验收。不要把 `environments`（缩小解析范围）与 `required-environments`（要求目标可用性）混淆。[uv 设置](https://docs.astral.sh/uv/reference/settings/#required-environments)

extras 是附加依赖，不是运行功能开关；各依赖可能被 marker 跳过。测试基础包、承诺支持的每个 extra 及关键组合；不能对互斥 extras 直接运行 `--all-extras`。pip 不读取 `[tool.uv].conflicts`。最低依赖版本测试、无上界最新依赖测试可按风险增加，不能仅凭开发锁测试就宣称完整依赖区间兼容。

### 3.3 纯 Python 与二进制 wheel

| 维度 | 纯 Python `py3-none-any` | 含原生代码的 wheel |
| --- | --- | --- |
| wheel tag | Python 3、无特定 ABI、无特定平台；还要遵守 Requires-Python | 例如 CPython/ABI/平台，或 abi3、平台标签；不能靠改名扩大兼容范围 |
| 构建 | 通常一个正式 wheel、多平台安装测试 | 每个承诺的 OS/架构/Python ABI 构建相应 wheel；必要时 manylinux/musllinux、macOS 部署目标与 DLL/共享库修复 |
| 测试 | 同一 wheel 在目标环境安装和功能测试 | 对每个最终修复后的 wheel 安装并执行原生调用；交叉构建仍需目标运行验收 |
| sdist | 能从 sdist 重建 wheel，并验证资源完整 | 需编译源码、构建配置与必要生成文件；说明编译工具和系统依赖；不能把开发机能编译当作所有目标可编译 |
| 工具 | 任意兼容 PEP 517 后端 | 可用 cibuildwheel，具体编译/修复工具由项目选择并固定 |

wheel 文件名描述当前发行包自身，不描述它的全部传递依赖。ai-inference 的 SDK 是纯 Python；numpy、OpenCV、ONNXRuntime 等依赖仍各有平台约束。上游 ORT 提供平台 wheel 不会把 SDK 自己变为二进制 wheel。[平台标签规范](https://packaging.python.org/en/latest/specifications/platform-compatibility-tags/)、[cibuildwheel](https://cibuildwheel.pypa.io/en/stable/)

## 4. 授权、审批与发布安全

只读调研、准备发行说明、生成临时候选包、下载及隔离验证通常可按现有任务授权自动执行。检查项目指令与依赖执行风险；修改源码/配置按授权范围处理。首次配置 PyPI publisher、变更仓库 environment、推送会触发发布的 tag、公开 GitHub Release、上传 PyPI、yank/删除、改权限都是对外有影响的动作，必须有覆盖它们的授权。

授权可以提前给出，也可以是明确的长期策略；不需要每阶段重复问。保存授权动作、目标索引/仓库、版本/提交或明确范围、审批人及时间。只有源码、目标、制品摘要、支持承诺等超出已授权范围时才重新询问。研究授权不自动转为发布授权；用户已明确授权一套具体发布范围后，不再要求重复口头确认。

若需人工审批，应先产出完整候选 manifest、测试结果、发行说明和目标清单再请求。GitHub environment required reviewers 是 CI 的实际执行门禁；仅在 YAML 写 `environment: pypi` 不会自动创建 reviewer 规则。GitHub 套餐、仓库可见性和组织策略可能影响保护规则可用性，应核对账号配置。[GitHub environments](https://docs.github.com/en/actions/how-tos/deploy/configure-and-manage-deployments/manage-environments)

发布 job 不安装项目、不运行构建后端或任意项目脚本；仅使用审核过且固定版本的上传/核对工具。默认 `contents: read`，GitHub Release job 才 `contents: write`，PyPI job 才 `id-token: write`；不传承不必要 secrets。受信发布 workflow 不接受 fork PR 产物直接晋升；禁止把不受信上下文插入 shell。使用 full commit SHA 固定第三方 Action，来源仓库验证后再升级。[GitHub 安全指南](https://docs.github.com/en/actions/reference/security/secure-use)

Trusted Publisher 需匹配 owner、repo、workflow 文件名和可选 environment；推荐显式 environment。首次项目可配置 pending publisher，但它不保留包名；已有项目在项目设置添加 publisher。TestPyPI 的账号/publisher 单独配置。OIDC 权限只允许请求身份令牌，本身不会赋予 PyPI 发布资格。[已有项目配置](https://docs.pypi.org/trusted-publishers/adding-a-publisher/)、[首次项目](https://docs.pypi.org/trusted-publishers/creating-a-project-through-oidc/)、[安全模型](https://docs.pypi.org/trusted-publishers/security-model/)

2026-10-20 官方文档仍列明 reusable workflow 不能直接作为 Trusted Publisher 登记；通用复用层负责构建/验收，各项目顶层 `release.yml` 保留 OIDC 上传 job。不要把一个中央 reusable workflow 的 PyPI 身份当作所有项目通用发布身份。[PyPI 限制](https://docs.pypi.org/trusted-publishers/troubleshooting/#reusable-workflows-on-github)

## 5. 失败、恢复与撤回

| 失败类型 | 自动处理 | 需要停止或决策的情况 |
| --- | --- | --- |
| 下载/服务暂时失败 | 在总时间预算内指数退避，如 5/15/45 秒，最多 3 次；保留每次错误 | 超时后输出证据；不改依赖、不关闭 TLS、不换成未知镜像来凑成功 |
| 测试、元数据、内容、兼容性失败 | 定位根因，形成可审阅修复；按已有修改授权推进 | 不跳过必需测试；候选源码一改，绑定旧 SHA 的验收失效 |
| 上传前中断 | 从同一 commit 和冻结 artifact 继续未完成阶段 | artifact 已过期或缺失则重新构建并重新验收；不能宣称重建字节必然相同 |
| GitHub 草稿上传中断 | 在记录匹配、权限已授权且 tag 不变时补齐原制品；下载验哈希后公开 | 草稿有未知附件、多个匹配 Release、tag 移动时停止；正式 Release 内容不同不能自动覆盖 |
| PyPI 部分上传 | 查询已存在的逐文件 SHA256；一致文件登记为已完成，仅上传原 bundle 中缺失的文件 | 有同名异字节、缺原文件或新文件超出批准清单时停止；默认不设 `skip-existing` |
| PyPI 已上传，但公网验证失败 | 标记 `PUBLISHED_UNVERIFIED` 或 `POST_RELEASE_FAILED`；保留公开状态事实；短暂传播可重试 | 不能当作未发布重来；源码/包内容缺陷走新版本，并评估 yank |
| 同版本重跑 | 仅当已存在文件、元数据和目标均与原计划一致，识别为完成，不再次上传 | 单独重跑 PyPI 上传 job 可能因文件已存在失败，需先运行状态核对，不能盲目“重跑全部” |

重跑 workflow 的 build job 会重新构建；即使固定依赖也不保证字节相同。恢复优先下载原 run 的 artifact，核对 run ID、source/tool SHA 和 manifest；跨 run 取件只允许显式、已授权晋升流程，不能抓取“最新成功”的 artifact。GitHub artifact 保留期结束前应把所需证据存入长期审计位置。

PyPI 不提供替换同名发行文件的回滚。发布错误内容应发布新版本；部署方可回退到已知良好版本及其依赖/配置快照。存在明确缺陷时可 yank 整个版本并写原因；yank 可恢复，默认解析通常避开该版本，但显式 `==`/`===` 固定仍可能安装。删除会破坏已有精确安装，也不能作为复用旧文件名的手段。yank、删除、GitHub Release 与 tag 是独立操作。[PyPI yanking](https://docs.pypi.org/project-management/yanking/)

## 6. 未来 agent/skill 的设计输入

### 6.1 参数与能力边界

| 参数组 | 建议字段 |
| --- | --- |
| 身份 | repository、project_subdir、distribution_name、import_names、public_version_interface、build_backend、source_commit、tooling_commit |
| 发布 | version_source、version、tag_pattern、pre_release_policy、target_index、GitHub Release 开关/顺序、release_notes_source |
| 兼容性 | Python 实现/版本、OS/arch/libc/ABI、extras 合法组合、硬件验收、binary_build_targets、允许源码构建的依赖 |
| 验收 | lock_tool/file、sync/test/lint/smoke 入口、必需检查 ID、允许 skip 与理由、发行文件允许/禁止规则 |
| 构建与证据 | uv/Python/构建工具固定版本、build constraints、输出目录、artifact ID/run ID、manifest schema、保留期、审计位置 |
| 权限与授权 | mode=research/prepare/publish/recover、已批准动作和目标、授权证据、environment、publisher 身份、审批策略、retry_budget |

能从仓库可靠识别的参数先读取并记录，不让用户填写全表；只询问会改变发行范围或对外行为的缺口。不要把这些需求直接转为一份很长的 Skill。未来 agent 负责跨阶段状态、权限和恢复；skill 可以聚焦“发布验收与制品晋升”这一职责。具体拆分应在真实复用后决定。

工具能力需要：只读 Git 与远端 API、TOML/标准元数据与安全归档读取、受限临时目录、环境创建与命令运行、CI 启动与状态读取、artifact 精确下载/哈希、Release 草稿与公开、OIDC 上传、PyPI 元数据/公网安装、人工决策记录。账号首次验证、2FA 与 publisher 管理在受支持界面完成；不把长期凭据写入日志、manifest 或文档。

### 6.2 状态机与幂等性

```text
DISCOVERED → PLANNED → SOURCE_ACCEPTED → BUILT → ARTIFACT_ACCEPTED
           → AUTHORIZED → TAG_VERIFIED → GH_RELEASED（可选）
           → INDEX_PUBLISHED → PUBLIC_VERIFIED → COMPLETE

任一可执行阶段 → FAILED(stage, evidence, retryable)
需要外部决定   → WAITING_DECISION(resume_condition)
部分上传       → PARTIAL_PUBLISH(existing_files, missing_files)
上传后未验收   → PUBLISHED_UNVERIFIED / POST_RELEASE_FAILED
撤回           → YANKED(reason)，作为公开状态另行记录
```

这是可续接状态，不是要求所有项目严格串行：源码矩阵可并行、GitHub Release 可按策略置于 PyPI 前后，但公开动作都必须依赖必需验收、授权及同一制品清单。tag push 触发模式中，tag 在 CI 验收前已存在；工作流必须阻止公开发布直到 tag 对应源码与产物全部通过，不能把“tag 已推送”当作已批准产物。

幂等键至少包含 `repository + distribution + version + index + source_sha + tooling_sha + manifest_digest`。状态记录保存每阶段的输入摘要、开始/结束时间、工具版本、退出状态、检查结果、artifact ID、输出哈希、远端对象 ID、授权依据及下次可执行动作。状态落盘原子更新；恢复先读取远端实际状态，进程本地“成功/失败”不是唯一事实。

重试只覆盖已判定临时失败且可幂等的动作。发生上传超时不能直接假设服务端未接受，先查文件。禁止在权限 job 中执行来自用户输入的任意命令；项目命令只在无发布权限的已审核适配层运行。并发锁按包/目标索引/版本建立，`cancel-in-progress: false`，同时防范人工修改远端资源。

### 6.3 交付物与完成定义

正式一次发布应留下：项目画像和范围、阶段计划、授权记录、源码/工具 SHA、版本/许可/依赖审计、矩阵与 skip 报告、冻结 wheel/sdist、文件清单及 SHA256SUMS、构建环境记录、安装与功能验收、发行说明、GitHub/索引 URL、跨分发点哈希对照、公网 pip/uv 结果、故障/恢复记录。供应链证明与 SBOM 按项目策略增加；证明来源不等于证明软件无缺陷。[PyPI attestations](https://docs.pypi.org/attestations/)

只有计划的全部必需检查通过、批准范围内的公开目标完成、所有预期文件及哈希一致、公网验证通过、没有未披露必需缺口，才标为 `COMPLETE`。研究模式的完成定义则是事实核实、来源、通用设计、命令与待决项完整交付；不得为满足发布完成定义而擅自发布。

## 7. 真正需要维护者决定的事项

1. **支持承诺**：哪些 Python/OS/架构/extras/硬件是必须通过的发行条件，哪些仅提供安装说明；二进制项目允许哪些依赖从源码构建。
2. **发布与审批策略**：tag 自动正式发布还是先准备候选、人工批准后上传；谁可审批；GitHub Release 与 PyPI 的顺序；是否强制 TestPyPI。
3. **版本与发行边界**：版本权威来源、预发布规则、monorepo 是否独立发行；已有约定可靠时直接沿用，不重复询问。
4. **故障处置授权**：哪些补传/重试可自动执行，何时必须人工决定 yank；证据长期保存位置与保留期。

这些是未来落地时的决策输入，不阻碍当前文档使用；本设计不创建或安装 agent/skill。
