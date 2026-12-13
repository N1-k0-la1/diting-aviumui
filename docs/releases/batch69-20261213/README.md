# batch69-20261213-attempt1 · 2026-12-13

AviumUI 16.2.2 / Android 16，适用于 Redmi K50 Ultra 与 Xiaomi 12T Pro。GMS 包含 Google 服务，Vanilla 不预装 Google 服务。两个变体均完成构建、签名、主机审核和交付回读。**两个机型均待真机验收**，包括 Recovery 触控、深色模式和手势。

## 从 batch59 升级

- **小窗跟手势走。** 开启「侧边内划悬停」后，从哪侧划入，应用栏就在哪侧打开。应用栏跟随系统深色模式，快速内划仍可返回。
- **应用分身（CLONE）。** 减少分身中自动安装的后台应用，升级只清理名单内的项目。保留主用户应用，修复更新后部分后台应用重新出现的问题。
- **Dolby Vision。** 修正开机时读取用户选用配置所需的权限。实际播放仍取决于内容和应用。
- **内核兼容性。** 为 KASUMI 保留 Full LTO 下的函数入口（`noinline`）。
- **Issue #1 · Windows 安装器。** `Install-Recovery.ps1` 按 UTF-8 读取清单，支持双版本结构，并检查文件路径、大小及 SHA-256。
- **Issue #2 · K50 Ultra 触控。** OrangeFox review3 清理过时和重复的 Goodix 模块请求。配套内核与 `vendor_boot.img` 在恢复环境中跳过自动固件刷写。触控修复仍待真机确认。

## 文件怎么选

1. 打开 [成品清单](ARTIFACTS.json)，选择一个变体的完整 ZIP。使用 [SHA256SUMS](SHA256SUMS) 核对成品目录中对应的文件。另行下载的 OrangeFox 镜像置于 OFRP 子目录，安装器放在成品目录根部。清单内的交付说明和 JSON 只记录哈希，不在此处提供原件。
2. 同系列升级参照 [安装说明](../../../INSTALL.md)。普通升级无需逐一写入六张镜像。首次迁移先看 [OrangeFox 指南](../../../OFRP-INSTALL.md)，使用同批同变体的启动镜像，尤其是 vendor_boot。
3. 运行安装器前确认使用成品目录自带的 MANIFEST.json。[公开补丁清单](SOURCE-PATCH-SERIES.json) 仅用于源码重放。

[小窗用法](MINI-WINDOW-GUIDE.md) · [安装器与触控排障](../../guides/TROUBLESHOOTING.md) · [构建范围](../../../BUILD.md) · [上一公开版](../batch59-20261108/README.md)
