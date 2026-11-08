# AviumUI 16.2.2 · diting / ditingp · batch59

基于 Android 16 的非官方定制 ROM，面向 **Xiaomi 12T Pro** 与 **Redmi K50 至尊版（K50 Ultra）**。
维护者：[N1-k0-la1](https://github.com/N1-k0-la1)。本项目独立于 AviumUI、OrangeFox 官方发行。

## 当前版本与成品

当前版本为 **batch59 · 2026-11-08**，公开 **174 份有序补丁**。相对 batch38 的更新见 [本批发布说明](docs/releases/batch59-20261108/README.md)，小窗玩法见 [小窗使用说明](docs/releases/batch59-20261108/MINI-WINDOW-GUIDE.md)。

| 成品 | 验证 |
| --- | --- |
| batch59 GMS | 构建、签名、镜像、OTA/payload、组件及回读通过；维护者 12T Pro 实机验收通过 |
| batch59 Vanilla | 同源独立构建、签名及相同主机审核通过 |
| OrangeFox 20261016-review2 | 沿用原镜像，本批未更新 |

每版使用其自己的原始 boot；六张配套镜像均取自对应签名产物，其中 recovery.img 是 Avium Recovery。K50 Ultra 欢迎机主反馈。

## 下载与入口

- [夸克网盘](https://pan.quark.cn/s/8960a1f84e11?pwd=uZZ9)，提取码：`uZZ9`
- [Google Drive](https://drive.google.com/drive/folders/1jzs8mzT1oSs3bZq2-VEmlaH3vK3_wmDX?usp=drive_link)
- [当前文件名与哈希](docs/releases/batch59-20261108/ARTIFACTS.json) · [本批 SHA256](docs/releases/batch59-20261108/SHA256SUMS)
- [ROM 安装](INSTALL.md) · [OFRP 安装](OFRP-INSTALL.md) · [发布说明](RELEASE.md) · [验证记录](VALIDATION.json)
- [构建说明](BUILD.md) · [补丁清单](patch-series.json) · [固定上游](manifests/default.xml)
- [鸣谢](CREDITS.md) · [许可范围](LICENSES.md) · [外部输入](external-artifacts.json) · [内核](KERNEL.md)

成品由维护者通过网盘分发。仓库提供源码补丁、说明和校验记录，不托管完整 ROM。

## 本次更新

见 [batch59 发布说明](docs/releases/batch59-20261108/README.md)。重点：轻量小窗 Next（三小窗、缩略卡片、横竖屏跟随、控制条动作）、7/15/30 档音量，以及指纹高亮、隐藏手势条误触等修复。

## 功能与明确限制

- 全局系统字体替换支持导入、预览、保存及恢复；应用自带字体和图片文字可能保持原样。
- 保留相机修复、HDR/杜比视界、LHDC V3–V5、QQ 分身授权及按 SKU/固件区域启用的 12T Pro eSIM。格式支持不等于流媒体认证。
- 双频入口：设置 → 网络和互联网 → 互联网 → 网络偏好设置 → 双频 Wi-Fi 连接。已验证过 5GHz 主连接＋2.4GHz 副连接同时联网；不代表所有应用自动分流或单连接带宽叠加。反向主频段、长时与其他无线功能共存仍需验证。
- 隐藏手势条后仍保留底部手势触摸区域，该区域内的应用控件可能受影响。
- 指纹失败计数在同一 HAL 进程内跨会话保留，HAL 进程重启后仍会清零。
- GMS 不保证 Google 认证或 Play Integrity；完整硬件和长期稳定性验证尚未覆盖。

未定位的用户反馈作为待查线索处理，不直接认定为 ROM 缺陷，也不作为已修复项目发布。

## 源码、许可与反馈

固定清单包含 1187 个基础项目及 3 个可选 GMS 项目；174 份补丁覆盖 37 个定制项目。
仓库不包含完整 Android checkout。Via APK 与 23 个媒体 ELF 按固定来源、哈希独立提供，不在仓库分发。
各上游、补丁、Recovery 及专有组件保留各自许可，详见 [LICENSES.md](LICENSES.md)。

刷机可能导致数据丢失或无法启动；按对应安装说明操作。项目按现状提供，各组件适用其许可中的担保条款。
问题请提交到 [Issues](https://github.com/N1-k0-la1/diting-aviumui/issues)，提供机型、完整批次、变体、复现步骤和实际结果。日志请去除账号、设备标识等个人信息；不要提交签名材料、HMA 配置或完整私人日志。

## 历史版本

[batch38 · 20261026](docs/releases/batch38-20261026/README.md) · [batch29 · 20261019](docs/releases/batch29-20261019/README.md) · [round8 / batch27](ROUND8-VARIANTS.json) · [全部历史导航](docs/history/README.md) · [审查记录](docs/reviews/README.md)
历史成品文件名、签名身份和哈希保持原样。

## English

Unofficial AviumUI 16.2.2 / Android 16 for Xiaomi 12T Pro and Redmi K50 Ultra (diting/ditingp).
The current version is **batch59, 2026-11-08**, with **174 ordered patches** across 37 customized projects.
Highlights: the rewritten "Lightweight Windows Next" floating windows (up to three windows, compact cards, smooth rotation, configurable bar actions), 7/15/30 volume steps, and many fixes. See the [release notes](docs/releases/batch59-20261108/README.md).
Both GMS and Vanilla passed full builds, signing, OTA/payload, image/component checks and readback; GMS was accepted on the maintainer's 12T Pro.
OFRP remains 20261016-review2. Use each variant's own boot and verify exact [artifact hashes](docs/releases/batch59-20261108/ARTIFACTS.json).
See [Build](BUILD.md), [Install](INSTALL.md), [Licensing](LICENSES.md) and the [documentation index](docs/README.md).
