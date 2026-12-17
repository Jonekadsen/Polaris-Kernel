# MIX 2S · 4.9.337 迁移记录

## 选型与边界

当前目标为保留已有 Android 10 Boot、SDM845 设备驱动和 SukiSU Nova 所能验证的最高 4.9 版本。Linux stable 的 4.9 系列最后一版为 4.9.337。更高主版本需要另外移植 Qualcomm BSP、设备树、vendor 接口及启动链。检索到的 Abdelrahman-Muhammad/android_kernel_xiaomi_sdm845_419 在检查时没有可用分支。不能由此断言其他内核永远不能运行。4.9 已停止长期维护，本构建不涵盖后续所有 Android、Qualcomm 或 Linux 安全修复。

本分支从 sukisu-4.9.186 建立。旧包及分支保留。源码基底改变，不能假定所有性能参数或厂商行为与旧版相同。未按原树逐个重放 215 条提交。

## 上游链与取舍

* 首先审查了 RanggaWbp/android_kernel_xiaomi_dipper-q 的 cf6802bb8527384fd557ddd61e7cac8886ee2d42。其父提交虽与小米和 stable 均吻合，但相对小米删除约 20 万行，涉及设备树、UFS、Binder、USB 等，未采用。
* 选择 [unknownbaka/utopia_kernel_polaris 的历史合并点](https://github.com/unknownbaka/utopia_kernel_polaris/commit/06fb67f9e75034ea04e2c01f22e51c0dc78727f6)，不跟随 main 最新分支。该树基于 dipper-q-oss，保留 Android 4.9 与 CAF 历史。其第二父提交 c14367cf9c2a1aee3aebd6f0362f550fea8408cf 是 Android 4.9 Q 的 4.9.337 合并。后者的第二父提交 ce9cd857d88a8d99ee7bd9a33fb903030ccb37a3 与 [Linux stable v4.9.337](https://github.com/gregkh/linux/commit/87a72e81764d2fc5411706c551462d61cdb97660) 的根树均为 7a9aa3f71c14e39c92fcf777fd81969a7736a5fc。说明上游快照内容一致。后续厂商合并和本机适配仍有差异。
* 直接以小米 dcfb1676 为基点对两套树试合并有 533 条冲突记录，集中在无线和音频。改为锁定历史合并点，再按 [文件清单](../stable/overlay.list) 从原 15c050e0f 树恢复原版设备目录。保留 polaris_user_defconfig、QCOM 设备树、88XXAU、触控、三个 WLAN 目录、音频、Zstd 和原 USB HID 文件。未导入旧 KernelSU 接口。保留新树的内核核心、调度、内存管理、Binder、文件系统等。WLAN 另有下述局部修复。
* 仅接入官方 SukiSU-Nova/SukiSU-Nova builtin-new 5a3ec414，通过 nova/offline.patch 固定版本元数据。未启用 SUSFS、KPM、ADB Root 或始终放行 shell。旧版 nova/remove-legacy.patch 不适用于新基底，不再套用。

## 适配和失败记录

[stable/compat.patch](../stable/compat.patch) 接入原音频构建方式、Zstd 初始内存盘解压和 ZRAM 默认压缩选项，恢复 MIUI 系统读取、唤醒中断、旧 WAKELOCK 配置接口、PCI 声卡、连接跟踪和调试选项。取消新基底的强制快充默认值、全局 Cortex-A55 定向及额外 O3 优化，使用原 O2。明确指定历史 Linaro GNU ld 以避免错误套用 LLD 参数。原 4.9.186 Nova 配置中的赋值只有 CONFIG_ANON_INODES、CONFIG_UNINLINE_SPIN_UNLOCK 不再出现，前者由 fs/Makefile 无条件编入，后者涉及上游自旋锁实现。完整配置见 configs/nova-337.config。

|记录|定位和处理|
|---|---|
|[49971854715](https://github.com/Jonekadsen/Polaris-Kernel/actions/runs/49971854715)|ARM64 CRC 指令缺失目标特性，恢复该对象专用 +crc。另在本地驱动编译中修正 qcacld 漫游 QoS 恒真条件，与升级源同处逻辑一致。先生成 SELinux 头再编译 Nova。|
|[49972419332](https://github.com/Jonekadsen/Polaris-Kernel/actions/runs/49972419332)|缓存仅恢复 Git 数据，补充恢复工作树和完整性检查。|
|[49972834499](https://github.com/Jonekadsen/Polaris-Kernel/actions/runs/49972834499)|原电源管理中断记录接口已变更，SPMI 改用 log_base_wakeup_reason，保留唤醒诊断。|
|[49974492004](https://github.com/Jonekadsen/Polaris-Kernel/actions/runs/49974492004)|镜像已链接，IKCONFIG 检查发现上游固定嵌入 stock_defconfig。恢复 KCONFIG_CONFIG，增加编译前解压比对。|

以上对应 patches/ 下 010、020、030、040 补丁及 scripts 中的修复。未通过修改版本号、关闭关键驱动或略过失败来放行。

## 成品与复验

[完整构建](https://github.com/Jonekadsen/Polaris-Kernel/actions/runs/49978028117) 在 5723ec0e2ef8bfd6736b440637feb12678209244 用时 26 分 12 秒。[独立验证及预发布](https://github.com/Jonekadsen/Polaris-Kernel/actions/runs/49981618832) 成功。重新从 [私有实验发布页](https://github.com/Jonekadsen/Polaris-Kernel/releases/tag/polaris-nova-49978028117) 下载全部附件，在同一目录展开 nova-build-evidence.tar.gz 后 SHA256SUMS 全项通过。ZIP 内核和独立镜像一致，设备检查仅允许 polaris。

|项目|实测结果|
|---|---|
|版本|4.9.337-zstd-ksu-g06fb67f9，Android Clang 13.0.1 r428724|
|Nova|v3.0.0-5a3ec414@builtin-new，30007，com.sukisu.nova|
|AnyKernel3 ZIP SHA256|56f5c2ebe7213bdfd64c8a9848076f3da3d2f72fee692549902d5ce5e68181d5|
|Image.gz-dtb|41,131,480 字节，edcec299efa627d6145df9d48feff745f29df194db17f440d16eb05ec80b8841|
|嵌入配置 SHA256|e777f8201f2617bc7af2f20531299cb2496b0a841241aa2f6bc32a8013eb2dd8|
|设备树|54 个 DTB 的内容、长度和最终顺序均与手机原包一致|
|Boot 离线重组|原 Boot 往返逐字节一致。换入新版、保留原压缩 ramdisk 后 41,947,136 字节，距 64 MiB 备份大小还有 25,161,728 字节。未实际执行 Recovery 写入或 AVB 验证|

日志保留 9 条编译器告警，涉及 88XXAU、音频、相机和动态调试代码中的常量比较。另有补丁末尾空行告警。qcacld 的 Kbuild 在浅克隆中查询 Git 历史时报 ambiguous argument，影响 WLAN 构建标签中的变更编号。该查询由上游 Makefile 内部调用，无线驱动仍完成编译和链接。实际无线功能未测试。

## 阻止直接安装的风险

**在核实 vendor 模块前，请保留原内核。** 原始 Boot 的 cpio 里没有 .ko，不能据此推断 vendor、odm 或 system 分区也没有外置模块。未获得当前 ROM 所需的外部模块清单。

[对照明细](abi-337.json) 直接解析手机内核和新镜像导出表，使用新版 System.map 确定边界，处理汇编符号无重定位的零 CRC 槽位，并逐项交叉核验新版 Module.symvers。原版 11,751 项，新版 11,770 项。移除 71、新增 90，共有符号中 8,442 个 CRC 改变，23 个新版导出项 CRC 为零。module_layout 从 0x707610e9 变为 0x6d55f95f。CRC 变化不等同于同等数量的功能故障，但 CONFIG_MODVERSIONS=y，旧模块可能被内核拒绝。禁止强制加载或关闭校验。应获取当前系统的 /proc/modules、vendor 和 odm 模块及加载顺序，按需用新源码重编，或保留 4.9.186。随包的 lcd.ko 与 br_netfilter.ko 未自动安装。

本地复核命令使用从原始 Boot 提取的 boot.kernel 和展开后的证据文件。

```bash
python3 scripts/abi.py boot.kernel Image.gz-dtb Module.symvers System.map
```

通过后还要按 [设备清单](device.md) 复测手机启动、存储解密、SELinux、Binder、基带、相机、触控、Wi-Fi、音频、充电、休眠唤醒和 Nova 授权与撤销。未验证临时启动支持，不要为测试修改分区表或覆盖恢复备份。
