# Ubuntu 构建机根卷扩容记录

实验环境为 VMware、Ubuntu Server 24.04.3 LTS、GPT、LVM2 和 ext4。以下是本次终端输出的摘要，设备名和空间分配方案仅适用于这台实验机。

| 检查项 | 扩容前 | 验收结果 |
| --- | ---: | ---: |
| 虚拟磁盘 sda | 30 GiB | 50 GiB |
| 分区 sda3 | 28 GiB | 48 GiB |
| 根逻辑卷 ubuntu-vg/ubuntu-lv | 约 28 GiB | 约 48 GiB |
| 根文件系统可用空间 | 21G | 40G |
| 根文件系统使用率 | 22% | 13% |

## 操作与排查

1. 在 VMware 扩大虚拟磁盘后，`fdisk -l /dev/sda` 报告 GPT PMBR 容量不匹配。确认 sda3 是末尾分区，后方有连续空闲空间。
2. 用 `growpart -N /dev/sda 3` 预览，确认起始扇区保持 4198400。执行 `growpart /dev/sda 3` 后，分区末扇区变为 104857566，原警告消失。
3. 用 `pvs` 和 `vgs` 确认 PFree、VFree 均为 20.00g。本机 growpart 脚本含有调用 lvm pvresize 的逻辑。本次无需手动执行 pvresize，其他环境应以 PSize 为准。
4. 用 `lvextend -t -l +100%FREE /dev/ubuntu-vg/ubuntu-lv` 预演，去掉 -t 后执行。实验机把剩余空间全部分给根卷。此时 lsblk 显示逻辑卷 48G，df 仍显示 28G。
5. 确认根文件系统为 ext4，对应扩容命令为 `resize2fs /dev/ubuntu-vg/ubuntu-lv`。最终用 `df -hT /` 确认容量 48G、已用 5.5G、可用 40G。

## 验收要点

每个 PE 为 4 MiB，逻辑卷增加 5120 个扩展单元，共 20 GiB。卷组剩余 0 个 PE，表示所有空间都已分给逻辑卷。文件写入还剩多少空间，应查看 df 的 Avail 列。
