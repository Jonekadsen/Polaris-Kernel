# 小米 MIX 2S · Linux 4.9.186 · SukiSU Nova

**实验预发布，未真机验证。** 本分支仅构建 polaris 的 Nova 内建版。原始 KernelSU 基线保留在 main 与 baseline-4.9.186。

[下载 Nova 安装 ZIP](https://github.com/Jonekadsen/Polaris-Kernel/releases/download/polaris-nova-49963256068/polaris-4.9.186-Nova-builtin-5a3ec414-20261217-experimental.zip) · [适配报告及管理器](docs/nova.md) · [真机验证和回滚](docs/device.md)

## 构建

GitHub Actions 选择 Polaris 工作流，手动运行时务必选择 sukisu-4.9.186 分支。Release 为普通日志，Debug 输出详细命令。此分支推送代码会触发编译，不自动发布。当前预发布通过独立的 release/nova-49963256068 分支校验后创建。

在全新 Ubuntu 22.04 x86_64 工作区运行，准备 Git、Python 3、make、主机开发工具和至少 15 GB 可用空间。依赖安装命令见 .github/workflows/build.yml。执行以下命令。

```bash
set -eo pipefail
mkdir dist
bash scripts/build.sh 2>&1 | tee dist/build.log
(cd dist && sha256sum -c SHA256SUMS)
```

WORK 指定全新绝对路径，默认 .work。JOBS 控制并行度，VERBOSE=1 输出详细命令。使用新目录避免污染，保留失败日志。源码、Nova、工具链、模板和 Actions 固定提交，Ubuntu 软件包版本记录在 CI 的 packages.txt，尚未冻结系统仓库。编译时间固定为 Nova 提交时间，构建身份固定为 polaris@nova-ci，真实构建时间见 manifest。git 版本后缀由构建树自动生成。


内核、工具链、Nova 和 AnyKernel3 提交见 sources.lock。构建先按 nova/ 下两个补丁撤回历史接入并固定 Nova 元数据，再核对完整配置、DTB、管理器标识和安装包。升级时逐项复审提交与补丁，不要直接替换移动分支。保留小米、Qualcomm、Akitlove、AnyKernel3 和 Nova 作者署名。外部组件遵循各自许可，分发时提供完整对应源码及构建脚本。

## 私下对照手机备份

在本地安装 dtc，以下命令需要一个尚不存在的输出目录，不会访问手机。只提供原始 ZIP 也可运行，省略其他参数。

```bash
python3 scripts/compare.py original.zip --boot boot.img --config config.gz --output ../private-check
python3 tests/check.py original.zip
```

支持 Android Boot 头 v0–2 的内核和原始 ramdisk 提取。额外同时传入 --candidate dist/Image.gz-dtb 和 --capacity 实测字节数可检查最低占用，签名和扩展区仍须用最终重打包镜像复核。请将备份和报告留在仓库外。
