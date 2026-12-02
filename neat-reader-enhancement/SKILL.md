---
name: neat-reader-enhancement
description: 检查、复用或撤销 Windows 版 Neat Reader 9.0.11 的 EPUB 第 2 套配色，涵盖正文、阅读区、工具栏色块和目录侧栏。适用于重装后恢复此次配色或在另一台电脑上应用相同修改。
---

# Neat Reader 配色

第 2 套 EPUB 配色使用米白背景 `#F5F0E6` 和深灰正文 `#333333`，覆盖滚动及翻页模式。目录背景、标题和章节文字使用同一组色值，当前章节以 `#1767A6` 标识。PDF 采用独立的画布渲染流程。

## 检查、应用或还原

在 PowerShell 中，从本技能目录执行。脚本需要 Python 3，仅使用标准库。

| 操作 | 命令 |
| --- | --- |
| 检查 | `.\scripts\install-theme.ps1 -Action Status` |
| 应用完整配色 | `.\scripts\install-theme.ps1 -Action Apply` |
| 还原出厂配色 | `.\scripts\install-theme.ps1 -Action Restore` |

默认安装目录为 `C:\Program Files (x86)\NeatReader`。自定义目录可传入 `-InstallDir`。用 `Status` 识别出厂包、仅正文改色的旧包或完整配色包。脚本按 SHA-256 识别已验证的 9.0.11 资源。遇到 `unsupported` 时检查版本和资源结构，再决定如何适配。

只有在用户要求应用或还原时才替换资源。变更前正常退出 Neat Reader。在默认安装目录写入时，用管理员权限运行相应命令。每次实际替换都会在 `resources` 目录保留一个变更前的 `app.asar` 备份，脚本会打印其完整路径。已处于目标状态时会直接返回。

安装后核对 `Status`，启动客户端并打开 EPUB，在「配色」选择第 2 项。检查阅读背景、正文、色块和展开后的目录。有条件时切换滚动和翻页两种模式，并确认目录的当前章节仍可辨认。

## 资源位置

- `build-app/static/js/9.4d1b8e19.chunk.js` 内的 `handleClickChangeColor` 控制阅读区和目录，目录通过 `data-color-theme` 启用专用样式。
- `build-app/desk.bundle.js` 内的两处桌面 EPUB `setBookContentStyle` 分别覆盖滚动和翻页模式。
- `build-app/static/css/9.e177081d.chunk.css` 控制工具栏的第 2 个色块和目录样式。

如需先生成用于独立测试的资源包，执行 `python .\scripts\theme-archive.py stage "源 app.asar" "输出 app.asar" --target enhanced`。输出使用新文件路径。脚本会重建 ASAR 索引和变更资源的校验值，并确认生成包的整体 SHA-256 与实测安装包一致。
