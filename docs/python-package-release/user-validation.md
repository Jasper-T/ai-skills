# Python 包发布前后：pip 与 uv 验证命令

配套：[发布流程](README.md)、[Actions 设计](workflow-design.md)。以下命令只下载、构建或安装，不上传发行包。示例面向 Linux/macOS 的 Bash/Zsh；Windows 使用对应解释器路径（如 `env\Scripts\python.exe`），并在原生 runner 验证路径和动态库行为。

`sample-package`、`sample_package`、`1.2.3`、`feature` 是待替换示例，不是建议实际发布的项目。不同项目必须识别自己的发行名、导入名、功能入口、Python 版本和 extras；不要照搬 ai-inference 的 service/ONNX 配置。

## 1. 准备隔离目录与解释器

必须在仓库外的新目录验证，使用空环境，清除 `PYTHONPATH`，不使用 editable 安装。选择支持矩阵中的真实解释器；示例用 Python 3.12，其他版本重复执行。uv 可管理或找到指定 Python，不要求系统解释器自带 pip。

```bash
VERIFY_ROOT=$(mktemp -d)
cd "$VERIFY_ROOT"
unset PYTHONPATH
DIST_NAME=sample-package
IMPORT_NAME=sample_package
VERSION=1.2.3
```

确认没有隐式私有镜像、extra index 或本地 find-links；CI 使用清洁配置。pip 的 `--index-url` 不会自动消除配置里另行定义的 extra index。检查配置时先去除凭据，避免把带 token 的 URL 写入日志。以下公开验证的来源应是 `https://pypi.org/simple`，不是 GitHub 附件、本地 dist 或开发环境缓存。[pip install](https://pip.pypa.io/en/stable/cli/pip_install/)

## 2. 发行前：审计冻结文件

先在清洁检出目录按项目入口运行锁/测试/构建。使用 uv 的示例：

```bash
uv sync --locked
uv lock --check
# 此处运行项目实际要求的全部测试及必要 extras；不能仅凭构建通过发布。
uv build --build-constraint build-constraints.txt --out-dir /absolute/path/to/new-dist
uv run --locked --no-sync twine check --strict \
  /absolute/path/to/new-dist/*.whl /absolute/path/to/new-dist/*.tar.gz
```

`build-constraints.txt` 和 twine 必须按项目事先配置；如果项目没有 uv 或名为 dev 的依赖组，不能假定这几条直接可用。CI 工具由项目锁文件或专用固定版本环境提供。`uv build` 默认先 sdist、再从 sdist 构建 wheel；额外的验证性重建必须写入另一个目录。[uv build](https://docs.astral.sh/uv/concepts/projects/build/)、[Twine](https://twine.readthedocs.io/en/stable/)

内容审计至少核对：wheel METADATA 与 sdist PKG-INFO 的项目名、版本、Requires-Python、依赖和 extras；许可表达式/文件；期望模块、包数据、类型声明及 CLI entry points；没有意外密钥、缓存、开发机路径或不应发布的大文件；dist 中没有旧版本。动态元数据需按规范判断允许差异，不能一律逐字相等。只有声明了类型信息的项目才要求 `py.typed`，不能把它作为所有包的必需文件。

冻结后记录 SHA256；Linux 可用 `sha256sum`，macOS 可用 `shasum -a 256`，也可使用下述通用 Python 方式。新环境安装本地最终 wheel 时使用绝对路径，安装后再做第 5 节的隔离导入。

```bash
uv venv --python 3.12 "$VERIFY_ROOT/candidate-env"
uv pip install --python "$VERIFY_ROOT/candidate-env/bin/python" \
  '/absolute/path/to/frozen/sample_package-1.2.3-py3-none-any.whl'
uv pip check --python "$VERIFY_ROOT/candidate-env/bin/python"
```

每个关键 extra/组合使用另一个全新环境；例如 `'/absolute/path/to/file.whl[feature]'`。不要在同一个基础环境不断追加 extras 后还声称验证了“基础安装不带可选依赖”。另设环境从冻结的 sdist 安装并验证功能，不能安装成功后用仓库源码补足缺失文件。

## 3. 发行后：pip 公网下载与哈希

可用 uv 启动独立 pip 工具；适用于当前解释器没有 pip 的环境：

```bash
uv tool run --from pip pip download \
  --index-url https://pypi.org/simple \
  --no-cache-dir --no-deps --only-binary=:all: \
  --dest "$VERIFY_ROOT/public-download" "$DIST_NAME==$VERSION"
```

此命令只证明当前目标可以从索引选择并下载 wheel，不证明依赖或功能可用。审计环境应固定 pip/uv 工具版本并记录输出，日常用户验证可使用当前工具。`uv tool run --from pip` 调用的仍是 pip 的解析器，不等于已验证 uv 自己的安装解析器。

实际案例公网命令已于 2026-10-20 再次成功执行，结果文件哈希见主文档：

```bash
uv tool run --from pip pip download \
  --index-url https://pypi.org/simple --no-cache-dir --no-deps \
  --dest /absolute/path/to/new-download-dir ai-inference==0.2.2
```

对下载文件计算哈希，与已批准 bundle 中该文件的 SHA256 比较；再与 PyPI JSON/索引公布哈希对照。不能只用索引的哈希验证索引自己的文件，就声称已证明它等于原候选包。

```bash
uv run --no-project --python 3.12 python - "$VERIFY_ROOT/public-download" <<'PY'
import hashlib
import sys
from pathlib import Path

for path in sorted(Path(sys.argv[1]).iterdir()):
    if path.is_file():
        print(hashlib.sha256(path.read_bytes()).hexdigest(), path.name)
PY
```

二进制发行要对每个预期文件核对清单；可从 PyPI JSON 读取全部文件及 URL，分别下载计算哈希。`pip download` 默认只选当前环境适用的 wheel，不会自动下载整套二进制发行。[pip download](https://pip.pypa.io/en/stable/cli/pip_download/)、[PyPI JSON API](https://docs.pypi.org/api/json/)

## 4. 公网 pip 与 uv 安装

### 4.1 pip 解析器

创建带 pip 的独立环境，避免要求通用 Python 解释器预装 pip：

```bash
uv venv --seed --python 3.12 "$VERIFY_ROOT/pip-env"
"$VERIFY_ROOT/pip-env/bin/python" -m pip install \
  --index-url https://pypi.org/simple --no-cache-dir \
  --report "$VERIFY_ROOT/pip-install.json" "$DIST_NAME==$VERSION"
"$VERIFY_ROOT/pip-env/bin/python" -m pip check
"$VERIFY_ROOT/pip-env/bin/python" -m pip freeze > "$VERIFY_ROOT/pip-freeze.txt"
```

不要加 `--no-deps` 到完整安装验收中；它会漏掉依赖解析问题。若承诺不需源码编译，再另测 `--only-binary=:all:`。记录 pip report 中根发行包下载 URL 和 archive hash，与发布 manifest 对照。

### 4.2 uv 解析器

使用另一空环境，避免复用 pip 的安装结果：

```bash
uv venv --python 3.12 "$VERIFY_ROOT/uv-env"
uv --no-cache pip install --python "$VERIFY_ROOT/uv-env/bin/python" \
  --index-url https://pypi.org/simple "$DIST_NAME==$VERSION"
uv pip check --python "$VERIFY_ROOT/uv-env/bin/python"
uv pip freeze --python "$VERIFY_ROOT/uv-env/bin/python" > "$VERIFY_ROOT/uv-freeze.txt"
```

uv 安装不要求目标环境包含 pip。[uv 环境选择](https://docs.astral.sh/uv/pip/environments/)

### 4.3 extras 与源码包

每种必需 extra/组合分别建立独立环境，替换以下名称；互斥 extras 不混装：

```bash
uv venv --python 3.12 "$VERIFY_ROOT/extra-env"
uv --no-cache pip install --python "$VERIFY_ROOT/extra-env/bin/python" \
  --index-url https://pypi.org/simple "$DIST_NAME[feature]==$VERSION"
uv pip check --python "$VERIFY_ROOT/extra-env/bin/python"
```

单独验证公网 sdist 路径，禁止根发行包使用 wheel；依赖仍可使用 wheel。依赖上限/下限、编译环境和构建后端由项目决定，不无条件套用别的项目构建约束：

```bash
uv venv --seed --python 3.12 "$VERIFY_ROOT/sdist-env"
"$VERIFY_ROOT/sdist-env/bin/python" -m pip install \
  --index-url https://pypi.org/simple --no-cache-dir \
  --no-binary "$DIST_NAME" --report "$VERIFY_ROOT/sdist-install.json" \
  "$DIST_NAME==$VERSION"
"$VERIFY_ROOT/sdist-env/bin/python" -m pip check
```

在报告中确认根包确实从 `.tar.gz` 构建；这会执行构建后端，必须放在无发布权限的隔离环境。对该环境同样做仓库外导入/功能验收。

## 5. 仓库外导入与实际功能

下面同时检查 pip、uv 两个环境。它适用于有实际 `__file__` 的普通包；namespace package 需检查各子模块与 `__path__`，不能机械套用。

```bash
for VERIFY_PY in "$VERIFY_ROOT/pip-env/bin/python" "$VERIFY_ROOT/uv-env/bin/python"; do
  "$VERIFY_PY" -I -c '
import importlib
import importlib.metadata
import sys
from pathlib import Path

dist, module_name, expected = sys.argv[1:]
module = importlib.import_module(module_name)
assert importlib.metadata.version(dist) == expected
module_path = Path(module.__file__).resolve()
assert module_path.is_relative_to(Path(sys.prefix).resolve()), module_path
if hasattr(module, "__version__"):
    assert module.__version__ == expected
print(expected, module_path)
' "$DIST_NAME" "$IMPORT_NAME" "$VERSION"
done
```

`-I` 加仓库外 cwd 避免 `PYTHONPATH`、用户 site、当前目录源码造成假成功。导入后仍要执行项目最小功能：CLI 实际命令、API 实际调用、资源加载或原生运算，而不是只检查模块存在。基础包若承诺轻量导入，应断言未安装相应可选依赖；二进制包要运行至少一个触发原生代码的操作。

ai-inference 的例子应另建环境安装 `ai-inference[service,onnx-cpu]==0.2.2`，检查版本、ONNX Runtime 导入和 `app.openapi()['paths']`；这只构成安装与路由 smoke。设备支持必须另做真实会话创建和固定样本推理，检查实际 provider、结果与驱动/CUDA/CANN 环境，不能用 provider 列表代替。

## 6. TestPyPI 与跨平台检查

TestPyPI 不保证提供项目全部依赖，不应把它和 PyPI 同时作为任意同名包的候选来源。可先仅从 TestPyPI 下载根 wheel，计算并比对候选哈希；之后在新环境通过这个本地 wheel 安装，依赖只从 PyPI 获取：

```bash
uv tool run --from pip pip download \
  --index-url https://test.pypi.org/simple --no-cache-dir \
  --no-deps --only-binary=:all: --dest "$VERIFY_ROOT/testpypi" \
  "$DIST_NAME==$VERSION"
# 先核对此文件哈希，再将路径替换为实际文件名。
uv venv --python 3.12 "$VERIFY_ROOT/testpypi-env"
uv --no-cache pip install --python "$VERIFY_ROOT/testpypi-env/bin/python" \
  --index-url https://pypi.org/simple \
  "$VERIFY_ROOT/testpypi/sample_package-1.2.3-py3-none-any.whl"
```

此验证证明 TestPyPI 提供了正确根文件，随后根文件可结合 PyPI 依赖安装；不意味着所有依赖来自 TestPyPI。正式 PyPI 上传仍是独立对外动作，必须在授权范围内，且晋升相同字节。

pip 可用 `--platform`、`--python-version`、`--implementation`、`--abi` 做目标 wheel 的下载预检，并配合 `--only-binary=:all:`。这些参数要完整且对应真实目标，不能只改一个就推断其他约束。跨平台下载/解析不会执行目标解释器，不能替代原生安装与运行测试。[pip 跨平台下载](https://pip.pypa.io/en/stable/cli/pip_download/)

## 7. 本次证据边界与验收记录

2026-10-20 已只读复核 ai-inference 0.2.2 的远端状态、Actions job 成功、PyPI 文件实际下载/元数据及哈希，并重新执行公网 pip 下载。本文其余通用安装命令是待各项目执行的操作说明；本次未执行完整依赖安装、全部平台/硬件测试，也未上传任何包。

实际每次发布保存：时间与系统/架构、Python/pip/uv 版本、命令与目标索引（去凭据）、根文件名与 SHA256、安装解析依赖快照、导入路径和版本、最小功能结果、真实设备证据或未测试范围。公网暂不可见可有限重试；上传成功但安装失败应记录已发布故障并进入恢复，不重新构建覆盖同版本。
