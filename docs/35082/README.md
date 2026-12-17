# 4.9.186 上的 Nova 35082-6 试编译
用户反馈 30007-6 在 186 上能启动，337 无法启动。未验证所有硬件。保留原发布物。

候选 [97d2442d](https://github.com/shoey63/SukiSU-Nova/commit/97d2442d4e98110c8210d074d5ab5631701cbffe) 在 Arushingu/SukiSU、wings110/SukiSU-dev 也可找到。相对 GitHub 官方 main 1439545f 领先 78 个提交。Forgejo 请求返回 403，无法确认官方发布物的精确对应关系。
GitHub commits API 按该 SHA 查询 per_page=1 的末页为 4086。临时将 kernel/Kbuild 联网计数替换为 LOCAL_COUNT := 4086，其余版本公式保留，30000 + 4086 + 996 = 35082。uapi/supercall.h 中 UAPI 为 6。

本地 Clang r428724。check82.log 为外部模块试编译，b82.log 为切换 drivers/kernelsu 指向候选源码并 olddefconfig 后的内置目标诊断。内置目标用 make -k 收集多个失败，两次均以 2 退出。缺少 compiler_types.h、syscall_fn_t，LSM 链表布局及 SELinux 状态接口不兼容。需适配旧内核接口并重新验证权限和启动，不能仅替换头文件。无成功镜像或刷机包。未改动主构建。
