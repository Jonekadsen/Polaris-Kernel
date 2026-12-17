> 本页记录历史版本。当前分支请看 [4.9.337 升级报告和模块兼容性风险](upgrade-337.md)。

# polaris · SukiSU Nova 内建版验证报告

[下载实验版 AnyKernel3 ZIP](https://github.com/Jonekadsen/Polaris-Kernel/releases/download/polaris-nova-49963256068/polaris-4.9.186-Nova-builtin-5a3ec414-20261217-experimental.zip) · [构建记录](https://github.com/Jonekadsen/Polaris-Kernel/actions/runs/49963256068) · [复验与预发布](https://github.com/Jonekadsen/Polaris-Kernel/actions/runs/49970700716) · [回滚清单](device.md)

**状态为编译和静态验证通过，仍需真机测试。** 只适用于已核对的 MIX 2S 方案。未部署到手机，未发布 Boot 备份或 Ramdisk。

## 输入与来源

上传的 ZIP 与 [历史发布物](source-analysis.md) 的 SHA256 相同。解出的 64 MiB Boot 备份采用 Android v1 头，页大小 4096，标记 Android 10、2020-09。该日期为头部字段，不能证明当前系统的补丁状态或具体 MIUI 版本。Boot 内核与 ZIP 的 Image.gz-dtb 逐字节一致，上传的 polaris_defconfig 与原始 IKCONFIG 一致。

构建提交 73715ae98dcc7938f20e617d7a1099ac4fd453ed。保留 Xiaomi-sdm845-KSU 88-zstd 的 15c050e0f、Linux 4.9.186、Clang r428724 和原设备树。采用 [官方 builtin-new 内核分支](https://github.com/SukiSU-Nova/SukiSU-Nova/tree/5a3ec4145059ed2c4f22c70a16a28a616e104c33) 的内建模式。此前失败的是 v3.0.0 标签源码的外部模块试编译，详见历史记录 compatibility.md。两者源码不同。另查阅 sanae-kmt/polaris-sukisu-kernel 的 4.9 构建思路，未采用其 LineageOS 内核、分区方案、模块宽松补丁或打包二进制。

* nova/remove-legacy.patch 撤回旧版 KernelSU 在 fs、输入驱动和 SELinux 的六处文件接入，包括旧的 nosuid 特例。保留原有 Kconfig 和 Makefile 入口，只链接 Nova 一套实现。
* nova/offline.patch 固定版本元数据，避免编译时依赖 GitHub 最新版本。版本码 30007 按上游公式 30000 + 4008 - 4001 计算，4008 为 Nova main 提交 1439545f12bffe0263690ba862139b70ee5f20cf 的历史计数。内嵌版本为 v3.0.0-5a3ec414@builtin-new。编译时间戳固定为该内核分支提交时间，实际日期见 manifest。
* configs/nova.config 与原配置之间仅有 Nova 相关新增项。采用官方 Kconfig 对 4.9 推荐的内建模式。保持 SELinux 配置不变，关闭 ADB Root、始终授予 shell、KPM、SUSFS 和调试选项。上游非 GKI 实现涉及内核调用与安全接口，编译通过不能证明运行稳定性。
* 安装脚本只允许 polaris，保留原非槽位 boot 处理。版本后缀仍是 -zstd-ksu-g15c050e0f-dirty，不能单凭 uname 辨别成品。已核验内嵌 Nova 版本、管理器包名和初始化符号。

## 构建及下载复验

|项目|结果|
|---|---|
|原始镜像|41,249,736 字节|
|Nova Image.gz-dtb|41,293,014 字节，增加 43,278 字节|
|ZIP SHA256|1175a70965430a799a7c88773183dec0ab69aaea663fb97100cb2bed7bc8e805|
|Image.gz-dtb SHA256|e0430b3a34a83be770fc1f1162dde0a67a4083a259475bb07509d4e17a143a54|
|DTB|54 个，逐个哈希和最终顺序匹配|
|[ABI 对照](nova-abi.json)|直接从 Boot 及发布镜像解析 11,751 个导出符号，个数、名称和 CRC 相同，另与 Module.symvers 交叉核验|
|模块|lcd.ko、br_netfilter.ko 均生成，不随 ZIP 自动安装|

完整构建用时 20 分 57 秒。私有仓库的发布工作流重新下载指定 Artifact，核对构建 SHA、镜像、压缩包及设备断言后创建 Pre-release。再次从 Release 下载所有附件，展开证据包后 SHA256SUMS 全项通过。独立镜像与 ZIP 内镜像一致。

离线按原 v1 头、页对齐和 Boot ID 算法重组原镜像并补齐分区，逐字节还原备份。替换为 Nova 镜像、保留原 810,283 字节压缩 Ramdisk，离线布局为 42,110,976 字节，相对备份余 24,997,888 字节。此项未执行 Recovery 内的 AnyKernel3 写入、AVB 校验或实际启动。请在实际安装前确认分区容量、备份恢复条件及 ROM 匹配。

## 管理器及真机验收

使用 [官方 Nova v3.0.0 arm64-v8a APK](https://github.com/SukiSU-Nova/SukiSU-Nova/releases/download/v3.0.0/SukiSU_Nova_v3.0.0_35000-arm64-v8a-release.apk)。实测 APK SHA256 为 1202adb835a64d8b3df703da7884a2966f8728c131cffb29fb5f48d31d81ac85。APK v2 证书长度与哈希匹配锁定源码，包名 com.sukisu.nova。管理器安装和内核识别仍需设备确认。

请先按 device.md 核实回滚条件。备份现有 Root 配置，首次测试前停用旧模块，避免叠加其他 Root 安装或再次修补 Boot。首次启动确认管理器识别 Nova、SELinux 仍为 Enforcing、未授权应用不能获取 Root，随后测试单应用授权、撤销、重启和各项硬件。若启动异常或关键硬件失效，恢复同机同 ROM 的原始 boot 镜像。不要刷入外层 Artifact、模块归档或源码 ZIP。
