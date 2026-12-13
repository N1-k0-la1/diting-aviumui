# AviumUI 16.2.2 · Android 16

**简体中文** | [English](README.en.md)

面向 **Redmi K50 Ultra（至尊版，diting）** 和 **Xiaomi 12T Pro（ditingp）** 的非官方 ROM。由 [N1-k0-la1](https://github.com/N1-k0-la1) 维护，独立于 AviumUI 和 OrangeFox 官方发行。

**batch69-20261213 · attempt1** 已通过主机审核，两个机型均待真机验收。需要 Google 服务选 **GMS**，不需要预装 Google 服务选 **Vanilla**。从旧版升级请保持原变体。

## 下载与入口

- [夸克网盘](https://pan.quark.cn/s/8960a1f84e11?pwd=uZZ9)，提取码：`uZZ9`
- [Google Drive](https://drive.google.com/drive/folders/1jzs8mzT1oSs3bZq2-VEmlaH3vK3_wmDX?usp=drive_link)

网盘为项目分发入口。请先确认目录中有 [本批文件清单](docs/releases/batch69-20261213/ARTIFACTS.json) 对应的完整文件，勿用旧包补齐。仓库仅提供源码、工具和校验记录。

1. 备份重要数据，确认机型和解锁状态。按 [SHA256SUMS](docs/releases/batch69-20261213/SHA256SUMS) 核对所选 ZIP 和配套镜像。
2. **同系列升级**按 [ROM 安装](INSTALL.md) 操作。首次迁移先看 [Recovery 指南](OFRP-INSTALL.md)，review3 必须配合同变体 batch69 的 `vendor_boot.img`。
3. Windows 用户将 [安装器](Install-Recovery.ps1) 放入成品目录，先按指南做只读检查。脚本的写入选项安装 Avium Recovery。使用 OrangeFox 请走单独的 OFRP 流程。
4. 启动后等待快照合并完成。若遇到异常，先查 [故障排查](docs/guides/TROUBLESHOOTING.md)。

## 本次更新

- **小窗跟手势走。** 开启「侧边内划悬停」后，从哪侧划入，应用栏就在哪侧打开。应用栏跟随系统深色模式，快速内划仍可返回。
- **应用分身（CLONE）。** 减少分身中自动安装的后台应用，升级只清理名单内的项目。保留主用户应用，修复更新后部分后台应用重新出现的问题。
- **Dolby Vision。** 修正开机时读取用户选用配置所需的权限。实际播放仍取决于内容和应用。
- **内核兼容性。** 为 KASUMI 保留 Full LTO 下的函数入口（`noinline`）。
- **Issue #1 · Windows 安装器。** `Install-Recovery.ps1` 按 UTF-8 读取清单，支持双版本结构，并检查文件路径、大小及 SHA-256。
- **Issue #2 · K50 Ultra 触控。** OrangeFox review3 清理过时和重复的 Goodix 模块请求。配套内核与 `vendor_boot.img` 在恢复环境中跳过自动固件刷写。触控修复仍待真机确认。

[本批说明](docs/releases/batch69-20261213/README.md) · [小窗手势指南](docs/releases/batch69-20261213/MINI-WINDOW-GUIDE.md)

## 设备验收

| 项目 | 主机检查 | 12T Pro | K50 Ultra |
|---|---|---|---|
| batch69 GMS | 构建、签名、交付回读通过 | 待验 | 待验 |
| batch69 Vanilla | 构建、签名、交付回读通过 | 待验 | 待验 |
| OFRP review3 | 源码、加载逻辑、镜像通过 | 待验 | Goodix 触控待验 |
| 安装器 | PowerShell 5.1 模拟测试 23/23 | 待验 | 待验 |

## 仓库导航

| 目的 | 入口 |
|---|---|
| 安装和恢复 | [ROM](INSTALL.md) · [OFRP](OFRP-INSTALL.md) · [MIRA / KASUMI](MIRA-KASUMI.md) · [排障](docs/guides/TROUBLESHOOTING.md) |
| 源码 | [构建](BUILD.md) · [内核](KERNEL.md) · [192 份补丁](patch-series.json) · [固定上游](manifests/default.xml) · [外部输入](external-artifacts.json) |
| 版本 | [发布索引](RELEASE.md) · [batch69](docs/releases/batch69-20261213/) · [验证](VALIDATION.json) · [历史](docs/history/) |
| 项目 | [文档](docs/README.md) · [鸣谢](CREDITS.md) · [许可](LICENSES.md) |

本公开源码快照不包含部分本地私有改动，不与二进制发布包逐字节一致。 / This public source snapshot omits some local private changes and does not byte-for-byte reproduce the distributed binaries.

## 功能与明确限制

- 全局系统字体替换支持导入、预览、保存及恢复；应用自带字体和图片文字可能保持原样。
- 保留相机修复、HDR/杜比视界、LHDC V3–V5、QQ 分身授权及按 SKU/固件区域启用的 12T Pro eSIM。格式支持不等于流媒体认证。
- 双频入口：设置 → 网络和互联网 → 互联网 → 网络偏好设置 → 双频 Wi-Fi 连接。已验证过 5GHz 主连接＋2.4GHz 副连接同时联网；不代表所有应用自动分流或单连接带宽叠加。反向主频段、长时与其他无线功能共存仍需验证。
- 隐藏手势条后仍保留底部手势触摸区域，该区域内的应用控件可能受影响。
- 指纹失败计数在同一 HAL 进程内跨会话保留，HAL 进程重启后仍会清零。
- GMS 不保证 Google 认证或 Play Integrity；完整硬件和长期稳定性验证尚未覆盖。

未定位的用户反馈作为待查线索处理，不直接认定为 ROM 缺陷，也不作为已修复项目发布。

## 许可与反馈

仓库不包含完整 Android checkout。Via APK 与 23 个媒体 ELF 按固定来源、哈希独立提供，不在仓库分发。
各上游、补丁、Recovery 及专有组件保留各自许可，详见 [LICENSES.md](LICENSES.md)。

刷机可能导致数据丢失或无法启动；按对应安装说明操作。项目按现状提供，各组件适用其许可中的担保条款。
问题请提交到 [Issues](https://github.com/N1-k0-la1/diting-aviumui/issues)，提供机型、完整批次、变体、复现步骤和实际结果。日志请去除账号、设备标识等个人信息；不要提交签名材料、HMA 配置或完整私人日志。

## 历史版本

[batch59 · 20261108](docs/releases/batch59-20261108/README.md) · [batch38 · 20261026](docs/releases/batch38-20261026/README.md) · [batch29 · 20261019](docs/releases/batch29-20261019/README.md) · [round8 / batch27](docs/history/legacy/ROUND8-VARIANTS.json) · [全部历史导航](docs/history/README.md) · [审查记录](docs/reviews/README.md)
历史成品文件名、签名身份和哈希保持原样。
