# 真机验证与回退

目前所有手机项目均未验证。不要直接刷实验包。

1. 确认设备为 polaris，记录 ROM 构建号、vendor、固件、加密、AVB、Bootloader 状态和实际分区表。确认非 A/B、boot 路径和容量与模板相符。锁定设备不要尝试刷入或为本测试解锁。
2. 在可信 Recovery 将 boot 完整备份，另存当前可用 ZIP、同版本 ROM、个人数据和必要恢复密钥到电脑。重新读取并核对 SHA256，验证能进入 Recovery、fastboot 且电脑能识别。不要在公开仓库上传 Boot。
3. 对照当前配置、DTB、模块 vermagic、__versions CRC 与新 Module.symvers。先用原 Boot 离线重打包，核查 ramdisk、cmdline、页大小、签名、分区容量和 AVB。最终镜像含对齐及签名后的字节数必须不超过实测容量。仅比较压缩内核大小不能放行。
4. 临时启动支持未知。仅在该 Bootloader 明确支持、镜像匹配、恢复通道可靠且本人确认后，才用 fastboot boot 测试完整 Boot 镜像。不能传 ZIP 或 Image.gz-dtb。若不支持则停止，不能自动转为写入。
5. 如经确认进行持久安装，在对应 Recovery 中只选内层 polaris 实验 ZIP，核对校验值及设备断言，保留安装日志。不要刷模块归档。启动失败立即返回 Recovery 恢复同机同 ROM 的 boot 备份。Recovery 不可用时，只有已解锁、已确认非槽位分区且原镜像校验无误时才用 fastboot flash boot 原始boot.img 恢复。不要清数据、覆盖其他分区或重新锁定。
6. 冷启动和重启各三次，检查 uname、dmesg、pstore、logcat、SELinux Enforcing、Binder、加密解锁、ext4/f2fs、模块加载和 vendor 服务。验证可信管理器对授权、拒绝、撤销及重启后状态处理正确。
7. 逐项记录 CPU/GPU 负载与频率、调度、亮度、多点触控、Wi-Fi 热点、蓝牙音频、双卡通话与数据、前后摄像拍照录像、麦克风扬声器、NFC、GPS、USB 数据与充电、无线充电、温控、指纹、传感器、休眠唤醒。相同环境对比原版待机一夜、亮屏功耗和持续负载温度。异常过热、基带掉线、唤醒失败或重启时终止并回退。
