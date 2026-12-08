# Android 导入流程

## 识别设备与安装

- 先运行 `adb devices`。只有一台已授权的 USB 手机时，用 `adb -d` 明确选择 USB 设备。使用 `adb -d shell getprop ro.product.cpu.abilist` 核对 APK 的架构，用 `adb -d shell pm list packages -3` 确认相关客户端与富途的实际包名。遇到 `unauthorized` 时由用户在手机上授权。 [Android ADB 文档](https://developer.android.com/tools/adb)
- 用户要求安装时，核对指定 APK 的包名、版本、架构和官方校验值。可用 `adb -d install -r <APK 路径>` 安装或保留数据升级，随后核对已安装包的版本。实测 Android 16 的 ARM64 手机安装了官方 FlClash 0.9.5（`com.follow.clash`）。 [FlClash 0.9.5 安装包与 SHA-256](https://github.com/concord-net/FlClash/releases/tag/v0.9.5)
- 部分小米设备把 USB 安装与模拟点击放在不同的开关下。如果 `adb shell input` 报 `INJECT_EVENTS`，请用户打开「USB 调试（安全设置）」，允许模拟输入。打开后仍被拒绝时，征得用户同意再重启，因为重启会中断当前 VPN。手机解锁、ADB 重连后重新验证输入。 [小米输入限制说明](https://github.com/Genymobile/scrcpy/blob/master/FAQ.md#mouse-and-keyboard-do-not-work)
- 通过 App 的导入和设置入口保存。ADB 可以把文件放到 Download。普通 USB 调试不会赋予修改已安装 App 私有配置的权限。 [Android 应用专属存储](https://developer.android.com/training/data-storage/app-specific)

## FlClash 0.9.5 的整套分流

1. 核对订阅使用的代理组和末尾 `MATCH`。如果手机还没有该订阅，经用户授权后在 FlClash 导入原订阅，可用 `flclash://install-config?url=<编码后的订阅地址>`。使用 ADB 发起跳转时限定到 `com.follow.clash`，避免其它客户端接收。保护订阅地址和凭据。 [FlClash 0.9.5 导入说明](https://github.com/concord-net/FlClash/blob/v0.9.5/README.md#usage)
2. 生成扩展脚本。实测的订阅用 `FreeSocks` 作为代理组和兜底，富途包名为 `cn.futu.trader`。将示例中的值换成当前设备上已核实的值。

   ```powershell
   python scripts/render_rules.py full --format flclash-js --proxy-group FreeSocks --match-policy FreeSocks --download-via FreeSocks --process-name cn.futu.trader --output FreeSocks-Android.js
   adb -d push FreeSocks-Android.js /sdcard/Download/FreeSocks-Android.js
   ```

   此脚本保留订阅原有节点和无关设置，合并 provider 映射并替换整张 `rules`。适用条件与整套 YAML 相同。只需追加富途时使用订阅附加规则或合并现有列表，保留其它分流。

3. 在「配置」长按目标订阅 →「扩展」→「前往配置脚本」→「添加」→「通过文件导入」。从 Download 选脚本。小米的文件选择器可以按文件名搜索，选中文件后若键盘盖住「确定」，先收起键盘。回到订阅「扩展」，在「扩展脚本」选中刚导入的脚本，再点「立即应用」。
4. 检查扩展页仍显示该脚本，记录「已应用」提示。报告前区分脚本已应用、远程规则集已下载和真实连接已命中。要测试新 VPN 时先确认是否会切换正在使用的 VPN。

## FlClash 订阅专用直连 DNS

1. 在「配置」长按目标订阅 →「更多」→「运行时配置」，搜索 `direct-nameserver`，确认现有值。Windows 上保存的订阅覆写需要在手机端单独配置。
2. 长按目标订阅 →「扩展」，确认当前「扩展脚本」，再到「前往配置脚本」长按对应脚本，选择「编辑」。如果其他订阅也引用该脚本，复制为目标订阅的专用脚本。把下面的代码加到现有 `main(config)` 内，在返回配置前执行。已有同名设置时更新原处。示例地址在本机和手机上使用过，换网络时可按实测选择。

   ```javascript
   config.dns = {
     ...config.dns,
     "direct-nameserver": ["223.5.5.5", "119.29.29.29"],
   };
   ```

3. 保存后，如果该脚本正被当前订阅使用，FlClash 0.9.5 会自动应用。换成新脚本时，回到「扩展」选中它并点「立即应用」。[FlClash 0.9.5 脚本保存与应用逻辑](https://github.com/concord-net/FlClash/blob/v0.9.5/lib/providers/actions/scripts.dart)
4. 重新打开「运行时配置」，检查 `dns.direct-nameserver` 下列出两个地址，并核对 VPN 运行状态。安卓 FlClash 0.9.5 的 FreeSocks 订阅已实机验证，保存后两个地址出现在运行配置中，VPN 仍以规则模式运行。

## 飞鸟极速版 7.3.1 仅追加富途

1. 打开底部「我的」，向下找到「软件设置 → 工具设置 → 自定义规则」。核对现有附加项与策略组，选「追加规则」，保留订阅原有通用分流。已验证的飞鸟订阅使用 `🚀 节点选择`。
2. 点「批量粘贴」。有完整逐行规则时开启「粘贴完整规则」。从 ADB 输入时更适合在 App 里选 `DOMAIN-SUFFIX` 和目标组，并在编辑框逐行输入上游 `Moomoo.yaml` 的域名。这样 Android 的文本输入只需处理 ASCII，也能引用带 emoji 的策略组。再按 `PROCESS-NAME` 添加一行实际安装的富途包名（实测 `cn.futu.trader`），目标选择同一组。 [富途域名列表](https://raw.githubusercontent.com/proxyBug/tigertrade-moomoo-rules/main/rule/Clash/Moomoo.yaml) · [Android 包名匹配](https://wiki.metacubex.one/config/rules/#process-name)
3. 在批量输入框直接点「导入到编辑页」。键盘未显示时，系统返回键会关掉草稿对话框。避免重导已有同类规则。核对条数、目标和无验证错误，打开「启用覆写」，点「保存全部」。本次 24 条域名加 1 条包名。退出后重开规则页核对覆写开关、追加模式和条数。
4. 如果需要确认实际分流，在飞鸟的规则模式下看富途新连接的命中条目与出口。仅对被该 App 接入的流量生效。
