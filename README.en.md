# AviumUI 16.2.2 · Android 16

[简体中文](README.md) | **English**

Unofficial ROM for **Redmi K50 Ultra (`diting`)** and **Xiaomi 12T Pro (`ditingp`)**, maintained by [N1-k0-la1](https://github.com/N1-k0-la1) independently of official AviumUI and OrangeFox releases.

**batch69-20261213 · attempt1** passed all host build, signing, and delivery audits; on-device acceptance is pending for both models. Choose **GMS** if you want preinstalled Google services, or **Vanilla** if you prefer a build without bundled Google apps. Stay on the same variant when upgrading from an earlier build.

## Downloads & Quick Start

- [Quark Drive](https://pan.quark.cn/s/8960a1f84e11?pwd=uZZ9) (passcode: `uZZ9`)
- [Google Drive](https://drive.google.com/drive/folders/1jzs8mzT1oSs3bZq2-VEmlaH3vK3_wmDX?usp=drive_link)

Cloud drives are the distribution channel for ROM binaries. Verify that the downloaded folder contains the complete file set listed in [ARTIFACTS.json](docs/releases/batch69-20261213/ARTIFACTS.json) — do not mix files from older batches. This repository publishes source patches, tools, and verification records only.

1. Back up important data and confirm your device model and unlocked bootloader state. Verify your chosen ROM ZIP and companion images against [SHA256SUMS](docs/releases/batch69-20261213/SHA256SUMS).
2. **Upgrading within this series**: follow [ROM Installation](INSTALL.md). **First-time migration**: read [OrangeFox Recovery Guide](OFRP-INSTALL.md) first; OrangeFox `review3` must be paired with the matching-variant `batch69` `vendor_boot.img`.
3. **Windows users**: place [Install-Recovery.ps1](Install-Recovery.ps1) in the downloaded release folder and run the read-only preflight check first. Its write flag flashes Avium Recovery; use the dedicated OrangeFox steps if you prefer OFRP.
4. After booting into Android, wait for Virtual A/B snapshot merge to complete. If you hit any issue, check [Troubleshooting](docs/guides/TROUBLESHOOTING.md) first.

## What's New in batch69

- **Side-aware mini-window bar.** With *Edge swipe and hold* enabled, swiping inward from the left edge opens the mini-window app bar on the left, and from the right edge on the right. The panel follows system dark mode, while quick swipes still trigger Back.
- **App Clone (CLONE profile) cleanup.** Reduces unnecessary background system apps automatically installed into clone profiles, removes only allowlisted entries on upgrade without touching the owner user, and fixes removed background apps reappearing after updates.
- **Dolby Vision opt-in.** Fixes vendor init permission needed to read the opt-in Dolby Vision boot property. Actual playback still depends on app and content support.
- **Kernel compatibility.** Preserves `show_mark_fhandle` as `noinline` under Clang Full LTO for KASUMI compatibility.
- **Issue #1 · Windows installer.** `Install-Recovery.ps1` now reads `MANIFEST.json` as UTF-8, supports both legacy and v2 dual-variant manifests, and validates file paths, Int64 sizes, and SHA-256 digests.
- **Issue #2 · K50 Ultra touch in recovery.** OrangeFox `review3` removes stale/duplicate Goodix module requests, and the paired `batch69` kernel + `vendor_boot.img` skip automatic touch firmware reflashing in recovery (`recovery_no_flash=1`). Real-hardware verification on K50 Ultra is still pending.

[Release Notes](docs/releases/batch69-20261213/README.md) · [Mini-Window Gesture Guide](docs/releases/batch69-20261213/MINI-WINDOW-GUIDE.md)

## Device Acceptance Matrix

| Deliverable | Host Verification | 12T Pro (`ditingp`) | K50 Ultra (`diting`) |
|---|---|---|---|
| `batch69` GMS | Build, signing, and delivery readback passed | Pending | Pending |
| `batch69` Vanilla | Build, signing, and delivery readback passed | Pending | Pending |
| OFRP `review3` | Source, module-loader tests, and image audit passed | Pending | Goodix touch pending |
| `Install-Recovery.ps1` | PowerShell 5.1 regression suite 23/23 passed | Pending | Pending |

## Repository Navigation

| Purpose | Links |
|---|---|
| Installation & Recovery | [ROM](INSTALL.md) · [OFRP](OFRP-INSTALL.md) · [MIRA / KASUMI](MIRA-KASUMI.md) · [Troubleshooting](docs/guides/TROUBLESHOOTING.md) |
| Source & Build | [Build Guide](BUILD.md) · [Kernel](KERNEL.md) · [192 Patches](patch-series.json) · [Pinned Manifest](manifests/default.xml) · [External Inputs](external-artifacts.json) |
| Releases | [Release Index](RELEASE.md) · [batch69](docs/releases/batch69-20261213/) · [Validation](VALIDATION.json) · [History](docs/history/) |
| Project Info | [Docs Index](docs/README.md) · [Credits](CREDITS.md) · [Licenses](LICENSES.md) |

This public source snapshot omits some local private changes and does not byte-for-byte reproduce the distributed binaries.

## Features & Known Limitations

- Global system font replacement supports importing, previewing, saving, and restoring; apps with bundled fonts or rendered image text may remain unchanged.
- Retains camera fixes, HDR/Dolby Vision, LHDC V3–V5, QQ clone authorization, and SKU/region-gated 12T Pro eSIM support. Format support does not guarantee streaming-service certification.
- Dual-band Wi-Fi entry: *Settings → Network & internet → Internet → Network preferences → Dual-band Wi-Fi*. Simultaneous 5 GHz primary + 2.4 GHz secondary connectivity has been verified; this does not imply automatic per-app steering or single-stream bandwidth aggregation. Reverse primary band and long-term wireless coexistence still require testing.
- Hiding the navigation gesture pill keeps the bottom gesture touch region active, which may overlap UI controls near the bottom edge.
- Fingerprint failed-attempt counters persist across sessions within the same HAL process, but reset if the HAL process restarts.
- GMS builds do not guarantee Google certification or Play Integrity; full hardware and long-term stability coverage is not yet complete.

Unreproduced user reports are tracked as open leads rather than confirmed ROM defects or claimed fixes.

## Licensing & Bug Reports

This repository does not contain a full Android checkout. The Via APK and 23 media ELF binaries are tracked by pinned source and hash in [external-artifacts.json](external-artifacts.json) and are not redistributed here. All upstream projects, patches, recovery sources, and proprietary blobs remain under their respective licenses; see [LICENSES.md](LICENSES.md).

Flashing carries inherent risk of data loss or boot failure; follow the installation guides carefully. This project is provided as-is under the warranty terms of its constituent licenses.

Report bugs on [GitHub Issues](https://github.com/N1-k0-la1/diting-aviumui/issues) with your device model, full batch ID, variant (`gms` or `vanilla`), reproduction steps, and observed behavior. Strip personal account/device identifiers from logs before uploading, and never attach signing keys, HMA configs, or unredacted private logs.

## Release History

[batch59 · 20261108](docs/releases/batch59-20261108/README.md) · [batch38 · 20261026](docs/releases/batch38-20261026/README.md) · [batch29 · 20261019](docs/releases/batch29-20261019/README.md) · [round8 / batch27](docs/history/legacy/ROUND8-VARIANTS.json) · [All History](docs/history/README.md) · [Review Archive](docs/reviews/README.md)

Historical artifact filenames, signing identities, and checksums are preserved unchanged.
