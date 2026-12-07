# 客户端导入路径

在手机上配置 FlClash 或飞鸟极速版时，使用 [Android 导入流程](android.md)。客户端名称相同也应按平台选择配置入口。

## Clash Verge Rev

- 订阅级「扩展覆写配置」接受 YAML。当前文档规定 `rules` 列表整体替换，`rule-providers` 映射按键合并。完整版适合在这里应用。已有规则要保留时，把新增项与现有列表合成后再写入，或使用前置规则编辑器及专门的 provider 覆写。 [官方扩展配置说明](https://www.clashverge.dev/guide/extend.html)
- 单独拖入 YAML 会新增本地订阅。含 `rules` 和 `rule-providers` 的片段应附着在现有订阅。新版的前置和后置规则入口在「编辑规则」。在 `MATCH` 后放置新增规则会使其无法命中。 [订阅导入说明](https://www.clashverge.dev/guide/profile.html)
- 订阅扩展脚本可能在 YAML 覆写后再次改写规则。保存后从「查看运行时订阅」或内核 API 验证。需要时使用「重新激活订阅」。provider 下载失败可从「规则 → 规则集合」刷新，也可先检查访问上游的代理是否可用。 [Mihomo API](https://wiki.metacubex.one/api/)

### 国内网站直连的 DNS 排查

- 在「连接」中用新建连接确认目标主域名实际命中 `DIRECT`。系统代理开启时，浏览器仍把请求交给 Mihomo，由内核解析域名并建立直连。对同一网址测几次经过本地代理和绕过代理的 HTTPS 首字节耗时。用 `curl.exe --noproxy "*"` 做绕过对照时，要确认 TUN 未接管该流量。主域名的结果只覆盖单个请求，整页慢时还要检查图片、脚本等资源的连接。
- 查看运行配置的 `dns.direct-nameserver` 和默认解析器。`direct-nameserver` 未设置时，直连域名沿用 `nameserver-policy`、`nameserver` 和 `fallback`。若对照显示经过 Clash 偏慢，且当前 DNS 在这条网络上响应较慢，可在当前订阅的「扩展覆写配置」中给 `DIRECT` 出口单独指定实测更快的 DNS。下面是本机验证过的候选值。已有 `dns:` 段时，把字段并入该段。[Mihomo DNS 文档](https://wiki.metacubex.one/config/dns/#direct-nameserver)

```yaml
dns:
  direct-nameserver:
    - 223.5.5.5
    - 119.29.29.29
```

- 保存后查看运行配置是否包含这个字段，再用新连接复核策略和耗时。如果字段没生效，检查当前订阅是否启用了应用的「DNS 覆写」，以及订阅脚本是否改写了该字段。
- Windows 上用 Clash Verge Rev 2.5.10 验证时，保存订阅覆写后直接生效。百度、B 站和知乎主域名仍命中 `DIRECT`，百度首页经 Clash 的首字节耗时从约 0.99–1.94 秒降到 0.06–0.09 秒。其他网络上的效果以复测为准。

## 飞鸟极速版及类似套壳

- 先检查当前版本是否提供「自定义规则」「应用分流」或订阅级「附加规则」。规则专用编辑器通常接收逐行规则或列表。仅支持附加规则时，使用显式域名后缀和进程规则。
- 已验证的 Windows 飞鸟极速版 7.3.1 使用 `ApexCore.exe`（Mihomo 1.19.33），当前订阅已有通用分流。该版本的本地设置位于 `%APPDATA%\com.fbapp.clients.apex\飞鸟-极速版\shared_preferences.json`，外层的 `flutter.config` 是 JSON 字符串。按 `currentProfileId` 定位 `profiles` 中当前订阅，仅更新 `overrideData` 的附加规则。已核实的附加模式是 `enable: true`、`rule.type: added` 和 `rule.addedRules`。每项形如 `{"id":"<UUID>","value":"PROCESS-NAME,FTNN.exe,<已核实代理组>"}`。现有附加项应保留，遇到重叠的不同策略时先确认优先级。该版本实测用的是 `🚀 节点选择`，其他订阅应当现场核实。 [相同附加模式的数据结构](https://github.com/chen08209/FlClash/blob/v0.8.82/lib/models/profile.dart) · [规则条目结构](https://github.com/chen08209/FlClash/blob/v0.8.82/lib/models/clash_config.dart)
- 能通过应用编辑器保存时优先使用它。需要离线写入时核实应用和内核已停止，保留原有数据，只修改当前订阅的附加规则结构并原子保存。Windows 任务列表中可能残留零线程、零句柄的旧进程条目。用活动线程、窗口、监听端口或文件锁交叉核实，避免误判为运行中。软件版本或结构不吻合时重新识别入口。

## 其他 Mihomo 客户端

查该客户端的导入格式和持久化机制。完整 YAML、订阅覆写、规则列表和 provider 文件各有用途。客户端只有标准配置文件入口时，可在用户授权范围内合成该客户端的现有配置并验证。只有远程托管配置且无自定义入口时，交付适用的片段及已核实的限制。
