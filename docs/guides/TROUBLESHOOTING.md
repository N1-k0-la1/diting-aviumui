# 常见问题与故障排查

本页整理了安装、校验与 Recovery 使用中最常见的问题及对应处理方式。

## 1. Windows 运行 `Install-Recovery.ps1` 报错（JSON 解析失败 / Missing matching candidate）

- **原因**：旧版脚本在 Windows PowerShell 5.1 默认编码（GBK/CP936）下读取含中文 UTF-8 的 `MANIFEST.json` 会乱码，且未适配 `batch59+` 的新版 `variants` 双变体结构。
- **解决**：
  1. 使用本仓库最新版 [Install-Recovery.ps1](../../Install-Recovery.ps1) 覆盖网盘目录中的旧脚本；
  2. 确认在**网盘下载的本批成品目录**（包含完整 ROM ZIP、配套镜像与本批 `MANIFEST.json`）中打开命令行执行；
  3. 明确指定 `-Flavour gms` 或 `-Flavour vanilla`，先不带 `-FlashRecovery` 运行只读核对，确认提示 `No flash, erase or reboot performed.` 后再按 [INSTALL.md](../../INSTALL.md) 或 [OFRP-INSTALL.md](../../OFRP-INSTALL.md) 操作。

## 2. Redmi K50 至尊版（K50U）在旧版 OrangeFox 中触控失效

- **原因**：
  1. 旧版 `vendor_boot` 在第一阶段即加载 `goodix_core.ko`，内核 Goodix 驱动默认会尝试请求固件并无条件进入 ISP 刷写流程；
  2. 旧版 OFRP（`review2`）在 `TW_LOAD_VENDOR_MODULES` 中仍请求了与当前内核不兼容的过期模块名（`goodix_fod.ko`、`goodix_health.ko`）。
- **解决**：
  1. 同步更新至支持 `recovery_no_flash=1` 恢复期防强刷策略的配套启动镜像（`boot.img`、`dtbo.img`、`vendor_boot.img`、`vbmeta.img`、`vbmeta_system.img`）与新版 OrangeFox（`review3`），使用同变体 batch69 镜像，触控待实机验证；
  2. 不要混用不同批次的 `boot.img` / `vendor_boot.img` 与 Recovery；
  3. 如 K50 Ultra 在新版本上仍遇到触控异常，请进入 Recovery 后通过电脑导出 `adb shell dmesg > dmesg.txt` 并附完整批次与变体提交到 Issues（请注意隐藏序列号与个人标识）。

## 3. 刷入完整 ROM ZIP 时电脑端卡在 47%

- 这是 `adb sideload` 的正常进度显示特性；请**始终以手机端 Recovery 屏幕显示的成功/失败结果为准**，不要仅凭 47% 判断失败并强行重启。

## 4. 刷完升级后忘记合并快照就修补 Root 或换 Recovery

- Virtual A/B 升级完成后，请先使用**本批对应变体的原版 `boot.img`** 正常开机进入桌面，等待系统后台完成 OTA 快照合并后再修补 Root 或重刷 OFRP；
- 切勿在安装或合并过程中手动切换 A/B 槽位，切勿重新锁定 Bootloader。

## 5. 如何提交高质量 Issue

提交前请尽量附带：
1. 机型（Xiaomi 12T Pro 或 Redmi K50 至尊版）与底包区域；
2. 完整批次号与变体（例如 `batch69 · GMS` 或 `Vanilla`）以及使用的 Recovery 版本；
3. 最小复现步骤、预期结果与实际结果；
4. 脱敏后的 `dmesg` / `logcat`（**切勿上传**个人账号信息、设备 IMEI/序列号、私钥或 HMA 配置）。
