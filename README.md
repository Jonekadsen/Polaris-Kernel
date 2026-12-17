# 小米 MIX 2S 内核复现工程

[下载通过编译的实验包](https://github.com/Jonekadsen/Polaris-Kernel/actions/runs/49933711966/artifacts/17064470404) · [工程报告及校验值](docs/report.md) · [真机检查与回滚](docs/device.md)

仅针对 Snapdragon 845、ARM64、polaris。目标 ROM 沿用初始化说明的 MIUI 12 / Android 10，尚未核对当前手机。**实验基线，未经真机验证。不要直接刷入。**

## 来源与支持范围

* [20240531 原包与溯源](docs/source-analysis.md) 已定位到 Xiaomi-sdm845-KSU 的 MIUI 构建，保留 Akitlove、AnyKernel3、Qualcomm、小米和各上游作者署名。完整代码引用见 [sources.lock](sources.lock)，历史参数见 configs/historical.json。内核与本项目脚本采用 GPL-2.0，外部工具及模板各遵循原许可证。重新分发二进制时须同时提供相应完整源码、构建脚本、修改和许可证。
* 唯一可构建组合为 Linux 4.9.186、历史 KernelSU v0.9.5 候选及原 defconfig。旧 Root 有安全风险。Nova、SUSFS、4.9.337 均未开放，原因和首批冲突见 [兼容性记录](docs/compatibility.md)。
* 使用 main 管理编排，baseline-4.9.186 保存初次 CI 实验，独立补丁目录保存升级试验。无须复制整个内核树。仅 patches 顶层按文件名字典序应用 .patch。

## 编译

在全新 Ubuntu 22.04 x86_64 工作区运行，准备 Git、Python 3、make、主机开发工具和至少 15 GB 可用空间。依赖安装命令见 .github/workflows/build.yml。执行以下命令。

```bash
set -eo pipefail
mkdir dist
bash scripts/build.sh 2>&1 | tee dist/build.log
(cd dist && sha256sum -c SHA256SUMS)
```

WORK 指定全新绝对路径，默认 .work。JOBS 控制并行度，VERBOSE=1 输出详细命令。使用新目录避免污染，保留失败日志。源码、KSU、工具链、模板和 Actions 固定提交，Ubuntu 软件包版本记录在 CI 的 packages.txt，尚未冻结系统仓库。编译时间、用户和主机沿用原版本串以缩小差异，真实构建时间见 manifest。git 版本后缀由构建树自动生成。

## GitHub Actions

在 Actions → Polaris → Run workflow 选择分支。Release 使用历史配置，Debug 仅增加命令日志，不改变硬件配置。prerelease 默认关闭，只有 main 手动启用且构建成功才授予独立发布任务写权限。只发布实验预发布。默认构建无写权限。指定源版本应在独立分支修改 sources.lock 的完整 SHA 并复核配置、模块和补丁，禁止将任意移动引用当稳定输入。

从成功运行页下载 Artifact，解压后在根目录运行 sha256sum -c SHA256SUMS。外层归档为证据包，只有内层 polaris ZIP 是 AnyKernel3 安装包。模块另存，不自动安装。请先阅读 [真机清单与回滚](docs/device.md)。未证实 Boot 容量前不要安装。失败时下载日志查看中文阶段和原始编译错误。

## 私下对照手机备份

在本地安装 dtc，以下命令需要一个尚不存在的输出目录，不会访问手机。只提供原始 ZIP 也可运行，省略其他参数。

```bash
python3 scripts/compare.py original.zip --boot boot.img --config config.gz --output ../private-check
python3 tests/check.py original.zip
```

支持 Android Boot 头 v0–2 的内核和原始 ramdisk 提取。额外同时传入 --candidate dist/Image.gz-dtb 和 --capacity 实测字节数可检查最低占用，签名和扩展区仍须用最终重打包镜像复核。请将备份和报告留在仓库外。

## 维护

每月或手动执行「检测上游」，在任务摘要查看变化。工具、源码或模板有变化时，生成临时候选分支和 Git bundle，在只读任务里试编译。下载后用 git bundle list-heads candidate.bundle 查看并在独立仓库评审。不会自动推送或合并。KSU 与 Nova 仅提示，安全公告仍需人工审查。检查通过后用普通 PR 提交，按真机清单逐项记录。
