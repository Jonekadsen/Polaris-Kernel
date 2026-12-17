> 本页记录历史版本。当前分支请看 [4.9.337 升级报告和模块兼容性风险](upgrade-337.md)。

> 历史基线记录。收到原始 Boot 后的比对、Nova 适配及发布状态见 [Nova 验证报告](nova.md)。

# 工程交付与剩余风险

## 可下载基线

[第二次 Actions](https://github.com/Jonekadsen/Polaris-Kernel/actions/runs/49933711966) 在提交 29a8a8ae2771e85cbdd3b35fdcf79bdbf48949a7 通过，构建任务 24 分 51 秒。[下载实验产物](https://github.com/Jonekadsen/Polaris-Kernel/actions/runs/49933711966/artifacts/17064470404) 需要仓库读权限。GitHub 报告外层归档 46,342,769 字节，到期时间 2027-03-16 23:39:34 UTC，建议留存。没有发布 Release，没有刷机。

|文件|SHA256|
|---|---|
|外层 Artifact|d2fb115831b5e5c662eb35bcf8da0b0fe36f75f260d784e7d5377fcccbbda250|
|polaris-4.9.186-KSU-v0.9.5-20261217-experimental.zip|ef80a0d66d71b00492a8efbf998686a0b2de8c5697ec38bca449bf9486658f2e|
|Image.gz-dtb|a708bfd3d1bd63cb22055a606d0c3bc513b4bdfd0c42d07b6b38f542b6827495|
|Module.symvers|16a5f69e9b1b307ef73530aa6afcf2ecab10be7aee3ea0bb1485396da6dfaa5e|

[首次 Actions](https://github.com/Jonekadsen/Polaris-Kernel/actions/runs/49929641934) 编译成功，缓存保存因磁盘不足告警，DTB 顺序比较不同。第二次仅缓存工具链 Git 数据，在编译前保存，升级 Node 运行时对应 Actions，并先检查所有 DTB 哈希再按参考顺序拼接。原始拼接顺序仍不同，重排后逐项一致。两次都保留了编译日志。第二次从 GitHub 连接器取得归档引用，云机直连下载重定向受限，以上摘要取自 GitHub API 和实际运行日志。未在云机对下载的 CI 包做第二次解压。CI 的 image.json 包含镜像精确长度，不能用外层大小代替。

## 比对与验证

* 原包与 CI 同为 4.9.186、Android Clang 13.0.1 r428724，完整配置逐字节一致，54 个设备树哈希和最终顺序一致。原镜像 41,249,736 字节。重建 CI 的版本尾部为 -g15c050e0f，原包多 -dirty。原始未提交修改不明，动态 KSU 来源仅能回溯，路径、生成时间和环境也可能影响字节。解压内核同样不同，无法将差异全部归因于 gzip 或版本字符串。没有证明功能等价。
* 本地以相同提交的源码归档试编译，链接磁盘不足后转移驱动中间文件继续成功。归档无 Git 后缀，本地重排后镜像 41,243,493 字节，比参考小 6,243 字节，SHA256 为 d126258ea9328adba7eb8752e0abf7c13260dc89b4c684c4a5f8b2de2a2c6eca。该数字仅代表本地实验。ZIP 结构保留历史模板，设备断言缩至 polaris。原包、新包都没有自动部署模块。
* scripts/abi.py 针对该 ARM64 链接布局，从相对重定位项解析内核导出符号与 CRC，先用本地 Module.symvers 交叉验证，再比较原包和本地镜像。[结果](local-abi.json) 共 11,751 项，无增删或 CRC 变化。CI 与本地 Module.symvers 文件哈希也一致。CI 另打包 lcd.ko 和 br_netfilter.ko。仍需检查实机模块 vermagic、符号命名空间、加载日志与功能，导出 CRC 一致不保证运行 ABI 兼容。
* actionlint、ShellCheck、历史 ZIP 和内嵌配置检查通过。tests/check.py 构造的 Boot v0 成功提取测试 ramdisk，容量少 1 字节时正确拒绝。没有用户的真实 Boot、ramdisk、运行配置或 vendor 模块。无法证明实机与已找到的 ZIP 相同。
* 唯一通过完整编译的组合为默认 Release 基线和历史 KSU 候选。未实测 Debug、可选预发布、候选更新分支的完整工作流或真机。更新查询脚本已在本地及 [GitHub Actions](https://github.com/Jonekadsen/Polaris-Kernel/actions/runs/49937951781) 通过。此次没有符合自动候选条件的变化，候选分支和试编译按条件跳过。Nova 隔离试编译失败，4.9.187 首批试套有 7 个文件冲突，详见 [兼容性记录](compatibility.md)。不提供其他组合。

## 文件与维护边界

* .github/workflows/build.yml 和 updates.yml 分别负责构建与更新检查。发布任务仅手动选择，始终标记 prerelease。上游变化以本地 Git bundle 交接，未自动创建远程 PR。版本、Root 和高级功能不提供未验证的选择占位，Git 分支或固定提交需要通过修改锁文件评审。
* sources.lock、configs 下的原参数、配置、镜像索引和 DTB 顺序记录来源。scripts 下的 toolchain、build、compile、package、image、order、manifest 负责依赖、编译、解析、顺序和归档。compare、abi、updates 用于离线检查和上游检测。tests、patches 和 docs 提供测试与审计证据，LICENSE 保留内核许可。
* 现有 215 条上游差异见 history.txt。未给厂商内核另打功能补丁，按历史接入补齐 KSU 目录链接，未删驱动。没有冻结所有宿主软件包或实现自动 CVE 适用性判定。Boot 仅有离线下限检查，没有完整重打包容量放行机制。收到实机材料后，应先运行 compare.py，并在有恢复保障时按 [设备清单](device.md) 验证。
