# 可复用 GitHub Actions 发布设计

配套：[流程与案例](README.md)、[用户验证](user-validation.md)。核实日期：2026-10-20。

## 1. 复用边界

建议将无发布权限的“源码验收、构建与安装矩阵”做成 reusable workflow；各项目的顶层 workflow 声明本项目 PyPI 身份、环境与发布目标。不要把 OIDC 上传封进被登记为 Trusted Publisher 的中央 reusable workflow；官方当前仍列有此限制。[PyPI troubleshooting](https://docs.pypi.org/trusted-publishers/troubleshooting/#reusable-workflows-on-github)

以下 YAML 是**未来实施的结构示例，不是现成可运行的模板**：其中 `release_adapter.py` 是待实现的契约；示例没有提供该文件，不应直接提交并启用。项目名、矩阵、uv 版本、环境名和工具入口必须按仓库识别结果配置。示例选择“默认分支手动调用，已有 tag 精确匹配指定 commit”；它不创建 tag，也不自动继承 ai-inference 的 tag-push 发布策略。

```text
受保护的顶层 release.yml
  └─ 调用无写权限 acceptance.yml
       ├─ build：校验 tag/source → 构建唯一最终 bundle → 内容审计 → 记录 digest
       ├─ matrix：下载这份 bundle → 验哈希 → 源码测试 + 仓库外安装/功能测试
       └─ gate：确认全部必需 matrix 成功 → 返回 artifact 与 source/digest
  ├─ github-release：再核远端 tag → 草稿上传 → 下载验哈希 → 公开
  ├─ pypi：下载同份 bundle → 验哈希 → OIDC 上传（不执行项目代码）
  └─ public-check：从公网索引重新下载/安装 → 对照哈希 → 结果留证
```

源代码测试可以在构建前另设矩阵并行运行；即使提前构建了候选包，也不得跳过最终产物安装矩阵。纯 Python 的正式发行只构建一份 wheel 和一份 sdist；sdist 的验证性重建放到独立目录，不得覆盖冻结 bundle。二进制 wheel 按目标各构建一次，汇总去重、审计、冻结后再验收和发布。

## 2. 制品与适配器契约

每次计划产生一个唯一 artifact，建议名含 run ID/run attempt，跨 job 按 artifact ID 下载。bundle 结构：

```text
bundle/
  dist/                   # 只有已批准版本的 .whl 和 sdist
  SHA256SUMS              # 对 dist/ 每个文件按字节计算
  manifest.json           # 文件清单、大小、SHA256、源码/工具 SHA、构建环境与范围
  notes.md
```

manifest 至少记录 schema_version、repository、source_sha、tooling_sha、version、tag、target、run_id、run_attempt、files[name,size,sha256]、必要测试矩阵标识、构建工具版本。构建生成的 manifest 不能提前声称后续安装矩阵成功；测试证据单独生成并由 gate 汇总。manifest 的摘要通过 job output 传递，下载 job 不能仅信 bundle 内可同时被替换的 SHA256SUMS。

`release_adapter.py` 的未来接口建议：

| 命令 | 必需行为与证据 |
| --- | --- |
| `preflight` | 验证输入格式、受保护 workflow 来源、tag peeled commit=source_sha、项目版本/tag、许可和支持范围；读取远端，不发布 |
| `build-audit-bundle` | 锁检查、固定工具的隔离构建、Twine strict、内容审计；只接受清洁 dist；生成 manifest/SHA256SUMS/notes；输出 manifest 摘要 |
| `accept` | 校验 bundle 完整清单与摘要；执行指定矩阵源码测试；创建独立环境安装原 wheel/必要 extras；仓库外导入/功能与 sdist 重建验证；明确报告 skip |
| `github-release` | 在最小权限 job 中只执行审核过的发布工具；核远端 tag、manifest、授权范围；草稿上传、回下载哈希，再公开；正式相同内容幂等成功，差异停止 |
| `public-check` | 对明确公网索引无缓存下载，逐文件哈希匹配；独立 pip/uv 安装和最小功能；产出可追踪报告；不得把本地 wheel 安装当公网验证 |

这些命令必须以参数数组调用外部进程，不 `eval` 用户参数；配置中可执行命令仅在无发布权限的受信适配层使用。归档读取检查绝对路径、`..`、符号链接及大小，不直接解包未验证归档。生产实现应对 manifest schema/文件集合严格校验；sha256sum 只校验已有清单，不能发现清单外多余文件。

## 3. 无发布权限的 reusable workflow 示例

拟用文件 `.github/workflows/acceptance.yml`。示例矩阵仅展示 Linux 上 Python 版本变化；维护者必须替换成实际支持的 OS/arch/Python/extras 矩阵，不能据此宣称 Windows、macOS 或硬件支持。

```yaml
name: Reusable package acceptance
on:
  workflow_call:
    inputs:
      source_sha:
        type: string
        required: true
      tag:
        type: string
        required: true
    outputs:
      artifact_id:
        value: ${{ jobs.build.outputs.artifact_id }}
      manifest_sha:
        value: ${{ jobs.build.outputs.manifest_sha }}

permissions:
  contents: read

jobs:
  build:
    runs-on: ubuntu-24.04
    outputs:
      artifact_id: ${{ steps.upload.outputs.artifact-id }}
      manifest_sha: ${{ steps.manifest.outputs.sha }}
    steps:
      # 读取调用工作流同一受信提交的工具，不能换成中途更新的 main。
      - uses: actions/checkout@11d5960a326750d5838078e36cf38b85af677262
        with:
          ref: ${{ github.sha }}
          path: tooling
          persist-credentials: false
      - uses: actions/checkout@11d5960a326750d5838078e36cf38b85af677262
        with:
          ref: ${{ inputs.source_sha }}
          path: source
          persist-credentials: false
      - uses: astral-sh/setup-uv@94527f2e458b27549849d47d273a16bec83a01e9
        with:
          version: '0.12.5'
          python-version: '3.12'
          enable-cache: false
      - name: Preflight, build and audit
        env:
          EXPECTED_SHA: ${{ inputs.source_sha }}
          RELEASE_TAG: ${{ inputs.tag }}
          GH_TOKEN: ${{ github.token }}
        run: |
          python tooling/scripts/release_adapter.py preflight \
            --source source --source-sha "$EXPECTED_SHA" --tag "$RELEASE_TAG"
          python tooling/scripts/release_adapter.py build-audit-bundle \
            --source source --output bundle
      - id: manifest
        run: |
          value=$(sha256sum bundle/manifest.json | cut -d ' ' -f 1)
          echo "sha=$value" >> "$GITHUB_OUTPUT"
      - id: upload
        uses: actions/upload-artifact@ea165f8d65b6e75b540449e92b4886f43607fa02
        with:
          name: bundle-${{ github.run_id }}-${{ github.run_attempt }}
          path: bundle/
          if-no-files-found: error
          retention-days: 30

  accept:
    needs: build
    runs-on: ubuntu-24.04
    strategy:
      fail-fast: false
      matrix:
        python: ['3.10', '3.11', '3.12']
    steps:
      - uses: actions/checkout@11d5960a326750d5838078e36cf38b85af677262
        with:
          ref: ${{ github.sha }}
          path: tooling
          persist-credentials: false
      - uses: actions/checkout@11d5960a326750d5838078e36cf38b85af677262
        with:
          ref: ${{ inputs.source_sha }}
          path: source
          persist-credentials: false
      - uses: astral-sh/setup-uv@94527f2e458b27549849d47d273a16bec83a01e9
        with:
          version: '0.12.5'
          python-version: ${{ matrix.python }}
          enable-cache: false
      - uses: actions/download-artifact@d3f86a106a0bac45b974a628896c90dbdf5c8093
        with:
          artifact-ids: ${{ needs.build.outputs.artifact_id }}
          path: bundle
          merge-multiple: true
      - name: Verify and test the actual release files
        env:
          MANIFEST_SHA: ${{ needs.build.outputs.manifest_sha }}
        run: |
          printf '%s  bundle/manifest.json\n' "$MANIFEST_SHA" | sha256sum --check --strict
          (cd bundle && sha256sum --check --strict SHA256SUMS)
          python tooling/scripts/release_adapter.py accept \
            --source source --bundle bundle --reports reports
      - if: always()
        uses: actions/upload-artifact@ea165f8d65b6e75b540449e92b4886f43607fa02
        with:
          name: acceptance-${{ matrix.python }}-${{ github.run_attempt }}
          path: reports/
          if-no-files-found: error

  gate:
    needs: [build, accept]
    runs-on: ubuntu-24.04
    steps:
      - run: echo 'All required source and artifact acceptance jobs succeeded.'
```

`accept` 必须生成报告，即使失败也保留原因；报告缺失应是失败。若合并更多矩阵轴，artifact 名称也要包含唯一环境 ID。不要让 matrix job 分别输出一个同名 artifact ID 再误以为它代表所有 wheel；二进制模式先由显式汇总 job 输出唯一 bundle ID。

正常 `needs` 语义使 gate 在上游失败/取消/跳过时不能成功；不在发布 job 使用 `always()` 绕过依赖，不设置必需验收 `continue-on-error`。实际落地还需检查矩阵条目覆盖了计划的全部必需 ID；空矩阵和条件跳过不能作为通过。[GitHub reusable workflows](https://docs.github.com/en/actions/how-tos/reuse-automations/reuse-workflows)

## 4. 项目顶层发布示例

拟用文件 `.github/workflows/release.yml`。`source_sha` 与 tag 必须由 preflight 核验；手动 workflow 在受保护默认分支执行。下例写死 main 是示范配置，默认分支不是 main 时必须调整。此模式不在 PR 上运行、不创建 tag；维护者先按主流程完成候选准备、批准并创建 tag，再选择正式目标。

```yaml
name: Publish accepted distributions
on:
  workflow_dispatch:
    inputs:
      source_sha:
        description: Exact reviewed commit, 40 hexadecimal characters
        type: string
        required: true
      tag:
        description: Existing tag pointing to that commit
        type: string
        required: true

permissions:
  contents: read
concurrency:
  group: release-pypi-${{ inputs.tag }}
  cancel-in-progress: false

jobs:
  acceptance:
    if: github.ref == 'refs/heads/main'
    uses: ./.github/workflows/acceptance.yml
    with:
      source_sha: ${{ inputs.source_sha }}
      tag: ${{ inputs.tag }}

  github-release:
    needs: acceptance
    runs-on: ubuntu-24.04
    environment: release
    permissions:
      contents: write
    steps:
      - uses: actions/checkout@11d5960a326750d5838078e36cf38b85af677262
        with:
          ref: ${{ github.sha }}
          path: tooling
          persist-credentials: false
      - uses: actions/download-artifact@d3f86a106a0bac45b974a628896c90dbdf5c8093
        with:
          artifact-ids: ${{ needs.acceptance.outputs.artifact_id }}
          path: bundle
          merge-multiple: true
      - name: Publish checked GitHub Release
        env:
          GH_TOKEN: ${{ github.token }}
          GH_REPO: ${{ github.repository }}
          RELEASE_TAG: ${{ inputs.tag }}
          EXPECTED_SHA: ${{ inputs.source_sha }}
          MANIFEST_SHA: ${{ needs.acceptance.outputs.manifest_sha }}
        run: |
          printf '%s  bundle/manifest.json\n' "$MANIFEST_SHA" | sha256sum --check --strict
          python3 tooling/scripts/release_adapter.py github-release \
            --bundle bundle --repo "$GH_REPO" \
            --tag "$RELEASE_TAG" --source-sha "$EXPECTED_SHA"

  pypi:
    needs: [acceptance, github-release]
    runs-on: ubuntu-24.04
    environment:
      name: pypi
    permissions:
      id-token: write
    steps:
      - uses: actions/download-artifact@d3f86a106a0bac45b974a628896c90dbdf5c8093
        with:
          artifact-ids: ${{ needs.acceptance.outputs.artifact_id }}
          path: bundle
          merge-multiple: true
      - name: Verify frozen files
        env:
          MANIFEST_SHA: ${{ needs.acceptance.outputs.manifest_sha }}
        run: |
          printf '%s  bundle/manifest.json\n' "$MANIFEST_SHA" | sha256sum --check --strict
          (cd bundle && sha256sum --check --strict SHA256SUMS)
          python3 - <<'PY'
          import hashlib, json
          from pathlib import Path
          root = Path('bundle')
          manifest = json.loads((root / 'manifest.json').read_text())
          expected = manifest['files']
          names = [f['name'] for f in expected]
          if not names or len(names) != len(set(names)):
              raise SystemExit('empty or duplicate file manifest')
          if set(p.name for p in (root / 'dist').iterdir()) != set(names):
              raise SystemExit('unexpected or missing distribution files')
          for entry in expected:
              name = entry['name']
              if Path(name).name != name or not name.endswith(('.whl', '.tar.gz')):
                  raise SystemExit('invalid distribution name')
              path = root / 'dist' / name
              if path.is_symlink() or not path.is_file():
                  raise SystemExit('invalid file type')
              if path.stat().st_size != entry['size']:
                  raise SystemExit('size mismatch')
              if hashlib.sha256(path.read_bytes()).hexdigest() != entry['sha256']:
                  raise SystemExit('checksum mismatch')
          PY
      - uses: pypa/gh-action-pypi-publish@ed0c53931b1dc9bd32cbe73a98c7f6766f8a527e
        with:
          packages-dir: bundle/dist/
          repository-url: https://upload.pypi.org/legacy/

  public-check:
    needs: [acceptance, pypi]
    runs-on: ubuntu-24.04
    permissions:
      contents: read
    steps:
      - uses: actions/checkout@11d5960a326750d5838078e36cf38b85af677262
        with:
          ref: ${{ github.sha }}
          path: tooling
          persist-credentials: false
      - uses: astral-sh/setup-uv@94527f2e458b27549849d47d273a16bec83a01e9
        with:
          version: '0.12.5'
          python-version: '3.12'
          enable-cache: false
      - uses: actions/download-artifact@d3f86a106a0bac45b974a628896c90dbdf5c8093
        with:
          artifact-ids: ${{ needs.acceptance.outputs.artifact_id }}
          path: bundle
          merge-multiple: true
      - name: Public pip and uv verification
        env:
          MANIFEST_SHA: ${{ needs.acceptance.outputs.manifest_sha }}
        run: |
          printf '%s  bundle/manifest.json\n' "$MANIFEST_SHA" | sha256sum --check --strict
          python tooling/scripts/release_adapter.py public-check \
            --bundle bundle --index https://pypi.org/simple --reports reports
      - if: always()
        uses: actions/upload-artifact@ea165f8d65b6e75b540449e92b4886f43607fa02
        with:
          name: public-verification-${{ github.run_attempt }}
          path: reports/
          if-no-files-found: error
```

这些片段展示依赖、权限和文件流，不提供可直接使用的完整发布系统。未来适配器还必须提供严格的 manifest schema/目标身份校验、完整 source 测试、Twine/内容检查、notes 解析、远端恢复与参数验证。正式部署前用代表项目及故障场景验证，不能把 YAML 可解析等同于门禁已工作。

environment `release` 和 `pypi` 的 reviewer 规则需要账号持有人实际配置；已批准的自动策略可选择无人工 reviewer，但必须记录该选择。若只要求一次审批，可设计统一晋升门禁；不要让不同环境重复审批成为无意义摩擦。手动目标若扩展 TestPyPI，应使用明确枚举和独立 environment/publisher，不开放任意上传 URL。TestPyPI → PyPI 晋升应复用原 bundle/manifest，不能第二次 workflow 临时重建后声称仍是原包。

## 5. 固定版本与权限审计

| 能力 | 示例固定 SHA | 来源 |
| --- | --- | --- |
| checkout | `11d5960a326750d5838078e36cf38b85af677262` | [actions/checkout](https://github.com/actions/checkout/commit/11d5960a326750d5838078e36cf38b85af677262) |
| setup-uv | `94527f2e458b27549849d47d273a16bec83a01e9` | [astral-sh/setup-uv](https://github.com/astral-sh/setup-uv/commit/94527f2e458b27549849d47d273a16bec83a01e9) |
| upload-artifact | `ea165f8d65b6e75b540449e92b4886f43607fa02` | [actions/upload-artifact](https://github.com/actions/upload-artifact/commit/ea165f8d65b6e75b540449e92b4886f43607fa02) |
| download-artifact | `d3f86a106a0bac45b974a628896c90dbdf5c8093` | [actions/download-artifact](https://github.com/actions/download-artifact/commit/d3f86a106a0bac45b974a628896c90dbdf5c8093) |
| PyPI upload | `ed0c53931b1dc9bd32cbe73a98c7f6766f8a527e` | [pypa/gh-action-pypi-publish](https://github.com/pypa/gh-action-pypi-publish/commit/ed0c53931b1dc9bd32cbe73a98c7f6766f8a527e) |

这些 SHA 取自 ai-inference 已成功运行的固定引用，用于展示版本固定方法，不表示它们是当前最新版本或永久无需更新。实际采用前核实上游来源、更新公告、runner/Node 支持和组织允许列表；通过审阅的依赖更新 PR 升级。跨仓库 reusable workflow 本身也固定到完整 SHA；本仓库 `./` 引用来自调用者的同一提交。[GitHub 固定 SHA 指南](https://docs.github.com/en/actions/reference/security/secure-use)、[复用引用语义](https://docs.github.com/en/actions/how-tos/reuse-automations/reuse-workflows)

Actions artifact 有传输 digest，但下载检测的行为不能替代自行 hard fail 的文件 SHA256 检查。artifact 的归档 digest 与单个 wheel 的 SHA256 是不同对象；不要直接拿它们比较。哈希一致只说明字节一致，不能证明源码可信或测试充分。[GitHub artifact 说明](https://docs.github.com/en/actions/tutorials/store-and-share-data)

## 6. 实施前必须验证的失败场景

后续落地至少验证：一个必需矩阵失败/跳过/取消时没有发布；篡改文件或添加额外文件会停止；tag 改指向会停止；同版本不同字节拒绝；原 artifact 恢复时不重建；PyPI 部分上传先比哈希再补缺；OIDC environment/workflow 错配失败；公网安装失败时记录已上传并进入恢复状态。验证使用隔离测试仓库/TestPyPI 和明确授权，不拿正式包试故障。
