# MIX 2S · Linux 4.9.337 · SukiSU Nova

**实验预发布，完整编译和离线检查通过。模块 ABI 已变，未经真机测试，核实外置模块前请勿刷入。**

[下载与校验值](https://github.com/Jonekadsen/Polaris-Kernel/releases/tag/polaris-nova-49978028117) · [升级报告](docs/upgrade-337.md) · [回滚清单](docs/device.md) · [保留的 4.9.186 Nova 分支](https://github.com/Jonekadsen/Polaris-Kernel/tree/sukisu-4.9.186)

仅针对 Xiaomi MIX 2S（polaris）原 Android 10 方案。上游采用 Android 4.9 Q 合并到 4.9.337 的历史源码，按 stable/overlay.list 从原内核恢复设备文件，搭配 stable/compat.patch 和 patches/ 下补丁。Nova 采用官方 builtin-new 5a3ec414，管理器使用 [v3.0.0 ARM64](https://github.com/SukiSU-Nova/SukiSU-Nova/releases/tag/v3.0.0)。不含 SUSFS 和 KPM。4.9 已停止长期维护。

## 构建

GitHub Actions 手动运行 Polaris 工作流时选择 sukisu-4.9.337 分支。Release 为普通日志，Debug 输出详细命令。该分支推送代码会触发编译，不自动发布。已发布的实验包由独立 release/nova-49978028117 分支核验后创建。

在全新 Ubuntu 22.04 x86_64 工作区运行，准备 Git、Python 3、make、主机开发工具和至少 15 GB 可用空间。依赖安装命令见 .github/workflows/build.yml。执行以下命令。

```bash
set -eo pipefail
mkdir dist
bash scripts/build.sh 2>&1 | tee dist/build.log
(cd dist && sha256sum -c SHA256SUMS)
```

WORK 指定全新绝对路径，默认 .work。JOBS 控制并行度，VERBOSE=1 输出详细命令。使用新目录避免污染，保留失败日志。源码、Nova、工具链、模板和 Actions 固定提交，Ubuntu 软件包版本记录在 CI 的 packages.txt，尚未冻结系统仓库。编译时间固定为 Nova 提交时间，构建身份固定为 polaris@nova-ci，真实构建时间见 manifest。git 版本后缀由构建树自动生成。


内核、工具链、Nova 和 AnyKernel3 提交见 sources.lock。构建先恢复设备源码并按 nova/offline.patch 固定 Nova 元数据，再核对完整配置、DTB、管理器标识和安装包。升级时逐项复审提交与补丁，不要直接替换移动分支。保留小米、Qualcomm、Akitlove、AnyKernel3 和 Nova 作者署名。外部组件遵循各自许可，分发时提供完整对应源码及构建脚本。

## 私下对照手机备份

在本地安装 dtc，以下命令需要一个尚不存在的输出目录，不会访问手机。只提供原始 ZIP 也可运行，省略其他参数。

```bash
python3 scripts/compare.py original.zip --boot boot.img --config config.gz --output ../private-check
python3 tests/check.py original.zip
```

支持 Android Boot 头 v0–2 的内核和原始 ramdisk 提取。额外同时传入 --candidate dist/Image.gz-dtb 和 --capacity 实测字节数可检查最低占用，签名和扩展区仍须用最终重打包镜像复核。请将备份和报告留在仓库外。
