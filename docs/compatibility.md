> 本页记录历史版本。当前分支请看 [4.9.337 升级报告和模块兼容性风险](upgrade-337.md)。

> 历史基线记录。收到原始 Boot 后的比对、Nova 适配及发布状态见 [Nova 验证报告](nova.md)。

# 后续路线与验证边界

## SukiSU Nova

核实的是 [SukiSU-Nova/SukiSU-Nova v3.0.0](https://github.com/SukiSU-Nova/SukiSU-Nova/releases/tag/v3.0.0)，对应 c60f21b9e00e35e898f8d21e0612465b76b9beec。查询时 GitHub latest 为该正式版，仓库未归档，发布后仍有代码活动。其 kernel/setup.sh 指回同一仓库。没有引入 Ultra、Next 或 SUSFS。

[该版说明](https://github.com/SukiSU-Nova/SukiSU-Nova/blob/v3.0.0/docs/README.md) 列出 arm64-v8a，正文两处给出 4.14+，表格又提及 Non-GKI 3.0+。文档引用的 guide/how-to-integrate.md 在该路径下未核实，官网对应请求返回 403。不能据此确认对 4.9 的支持。源码检查发现具体障碍。

* kernel/Kconfig 依赖 KPROBES 和 EXT4_FS，本机型配置两者均启用。fs/ext4/sysfs.c 也有 ext4_unregister_sysfs。满足这些条件仍需检查实际探针注册、符号解析和启动时序。
* kernel/Kbuild 默认编译 feature/sucompat.o，其源码直接包含 linux/compiler_types.h。多个文件包含 linux/sched/signal.h。候选树 include/linux 下缺这两个头。需核对各类型、宏及任务结构的实际定义，评估兼容层与 API 回移，不能靠创建空头文件解决。
* fs/exec.c、open.c、stat.c、read_write.c 和 drivers/input/input.c 含旧 KSU 直接调用。在 Nova 标签中未检出同名 execveat、faccessat、vfs_read 函数调用形式。替换目录会留下旧依赖。需先在独立补丁集中审计旧接入提交，再验证单一框架和非 GKI 接口。不得同时链接两个实现。
* 保持 SELinux enforcing，单独审计旧 policydb、AVC 及安全钩子的结构差异。启动、授权拒绝、撤销、重启、异常恢复和 vendor 服务均须复测。每次升级都要重审，维护成本高。当前无可刷 Nova 版本。

## 4.9.337

[stable 标签](https://github.com/gregkh/linux/releases/tag/v4.9.337) 指向 87a72e81764d2fc5411706c551462d61cdb97660。4.9 已结束上游长期维护，最终版不覆盖后续安全修复，更不覆盖所有厂商驱动问题。需另外跟踪 Android Security Bulletin、Qualcomm 公告、CAF 和可用的设备维护分支。

升级应独立存放按 stable 顺序编号的补丁及冲突记录。在同一基线上先核对厂商已回移内容，逐批检查构建、DTB、模块 CRC 和 System.map，记录冲突的上游提交、原行为、解决理由和测试。优先核对 Binder、内存管理、相机、WLAN、显示和电源。不能从版本号推断已包含全部前序补丁。未验证前保留原基线。

本地基线完整链接和打包通过后，以 stable 的 v4.9.186 到 v4.9.187 为首批试套。kernel.org 下载请求返回 403，改从 gregkh/linux 比较接口取 228 个文件差异。独立目录 [试套脚本](../patches/stable-4.9.337/check.sh) 使用 git apply --check，不写入基线。[失败日志](../patches/stable-4.9.337/first-check.log) 记录 Makefile、EDAC、msm_serial、USB FunctionFS、ext4 和两个 TCP 文件共 7 处文件冲突，另有权限告警。上下文冲突可能源自已有回移，不能简单跳过。考虑首批即涉及数据和设备通路，且缺少设备恢复与 vendor 对照数据，未继续合并剩余 150 个版本。没有更改 SUBLEVEL。

## Nova 隔离试编译

基线通过后，将 Nova v3.0.0 的 kernel 和 uapi 导出到隔离目录，在原 ARM64 工具链及已生成的 4.9 输出树上以 M=/tmp/nova3/kernel CONFIG_KSU=m modules 探测外部模块编译。首轮误选了宿主汇编器，纠正 PATH 后再测。[最终原始日志](nova-probe.log) 显示 Kbuild 识别为 4.9 Non-GKI，core/init.o 失败，退出码 2。hook/syscall_hook.h 需要 syscall_fn_t，core/init.c 使用 MODULE_IMPORT_NS，旧树无法解析。另有 usr/include 不存在、preinit 未启用的告警。还缺 linux/pgtable.h 与 linux/sched/task_stack.h。外部探测仅用于识别编译障碍，未将 Nova 链接进基线或加载到手机，也未验证内建模式。需要独立移植和真机审计，暂不提供该组合。
