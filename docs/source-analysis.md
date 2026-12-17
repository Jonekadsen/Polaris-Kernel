> 本页记录历史版本。当前分支请看 [4.9.337 升级报告和模块兼容性风险](upgrade-337.md)。

> 历史基线记录。收到原始 Boot 后的比对、Nova 适配及发布状态见 [Nova 验证报告](nova.md)。

# 20240531 溯源

## 找到的发布物

[历史发布页](https://github.com/Xiaomi-sdm845-KSU/Android-Kernel-Builder/releases/tag/MIUI%26NGK_Kernel_v20240531.271) 的资产 171178502 于 2024-05-31 15:50:06 UTC 上传。下载的是 polaris-Xiaomi_Kernel_OpenSource-sdm845_20240531.zip。同页另有 NGK，不能混用。

|项目|实测结果|
|---|---|
|ZIP SHA256|c0fcba0cf0060938c69c66bb63cd8331a2baa7623ec306b71e4fb04d5c2a5d1b|
|Image.gz-dtb|41,249,736 字节|
|镜像 SHA256|c81739a484f2ed3c4230f6554c625001c8ecfde890a95f7ae36bb5ad7f8dcb21|
|解压后 ARM64 Image SHA256|d723439adcd8d861f867b3ea33bf707c18886a8ee910e4798686dda4f9c627d1|
|IKCONFIG SHA256|76dc0303c6ff08e3d64fdcd4b65a0f3069d0e83802d037ef492712a3e0a6b90d|
|内核版本|4.9.186-zstd-ksu-g15c050e0f-dirty|
|编译器|Android 7612306 r428724 Clang 13.0.1，LLVM 6b0889cc0e9e868502342d9930a7717ff515e90b|
|构建时间|2024-05-31 15:49:00 UTC|

完整版本串、54 个 DTB 的长度、顺序、SHA256 和 Polaris 标识见 [reference.json](../configs/reference.json)。gzip 成员结束后有 24,686,964 字节连续 FDT，逐个通过 dtc，14 个含 Polaris。原 Makefile 在 DTB_NAMES 为空时使用 find，目录遍历次序可能变化。保留所有原设备树，分别比对列表和无序集合。

## 可复核证据链

[原作者](https://github.com/Akitlove/Android-Kernel-Builder) main、NGK 共取得 10 个可达提交，main 指向 Akitlove 下的 88-zstd（查询返回 404），NGK 使用 t-caf-ksu 与 nogravity-polaris_defconfig。19 条可见 Release 最晚为 v20231022.20。查询 64 个 Fork 各首 100 条 Release 资产后找到上面的匹配文件。没有穷尽私有、已删除记录或每个 Fork 的全部历史。原库和匹配 Fork 在目标日的 Actions 查询均返回 0，不能据此否认曾运行。

[发布标签对应构建配置](https://github.com/Xiaomi-sdm845-KSU/Android-Kernel-Builder/blob/70bb2101765604d428d03899ba5e0fee0fec5127/repos.polaris-MIUI.json) 已原样存入 configs/historical.json。Fork 有 main、MIUI、NGK 三个远端分支，本地取到 62 个可达提交。工作流从分支取源码和工具，执行 polaris_user_defconfig，再用默认 make 目标，最后将 Image.gz-dtb 加入 AnyKernel3。工具链含 Linaro GCC 4.9 前缀、GNU as 2.24 和 LLVM 工具，具体变量由 compile.sh 从原 JSON 生成。曾因外部汇编器选错导致栈保护探测失败，加入两个交叉工具 bin 到 PATH 后通过，保留强栈保护。

[源码](https://github.com/Xiaomi-sdm845-KSU/Xiaomi_Kernel_OpenSource-sdm845/tree/15c050e0f77353ea4075db01aaebc82cd1d6de47) 的 88-zstd 分支头与镜像短哈希吻合。MiCode 也能解析该对象，不能据此认定为小米官方发布。[比较](https://github.com/MiCode/Xiaomi_Kernel_OpenSource/compare/dcfb1676925aec83b06ae04fd8ca989ced75067c...15c050e0f77353ea4075db01aaebc82cd1d6de47) 显示基于 dipper-q-oss 前进 215 个提交、落后 0。完整提交摘要见 [history.txt](history.txt)，含相机、qcacld、触控、zstd 及 KernelSU 修改。保留厂商树，未重新套用这些提交。

drivers/Kconfig 和 Makefile 已引用 kernelsu，但仓库缺实现目录。历史脚本运行 tiann/KernelSU main。按构建前 15:35 UTC 回溯其 main 得到 v0.9.5，1672 个可达提交，对应版本码 11872。锁定这一候选并链接其 kernel 目录。CONFIG_KSU=y、KPROBES、KALLSYMS_ALL、EXT4_FS、SELinux、MODVERSIONS 均已启用。defconfig 展开后的完整配置与发布物 IKCONFIG 逐字节相等。原始 dirty 树和当时动态下载的内容未存档，无法仅凭版本串证明每个修改，也不能排除其他系统层 Root。

原 AnyKernel3 除镜像及 Git 元数据外与锁定模板文件逐一相同，署名 Kernel by Akitlove。使用非槽位 boot、dump_boot/write_boot、自动 ramdisk 压缩和 vbmeta 处理。ZIP 不含完整 Boot 或原 Ramdisk。新包仅限制设备名称，不更改分区处理。未收到用户文件，手机端内核、ROM、模块、Ramdisk 和分区实际容量均未核实。
