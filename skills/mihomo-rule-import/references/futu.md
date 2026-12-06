# 仅追加富途

保留订阅原来的规则表与兜底。确认目标策略后，把富途规则加到会抢先命中的国内域名或 IP、海外通用规则和 `MATCH` 前。已有局域网直连及明确优先的例外仍按用户的意图靠前。

## 有 provider 和前置规则入口

用 [生成脚本](../scripts/render_rules.py) 的 `futu-provider` 模式生成富途 provider 和匹配行。把新的 provider 加到现有映射，规则项通过前置编辑器添加，或在已有规则列表中插入。Clash Verge Rev 的 YAML 覆写会整体替换 `rules`，应用前要把新条目和现有规则合起来。

```powershell
python scripts/render_rules.py futu-provider --proxy-group "已核实的代理组" --process-name FTNN.exe --output futu-provider.yaml
```

## 只有附加规则入口

下载并验证富途独立上游的 `Moomoo.yaml`，按 `payload` 的域名后缀逐条添加。用下列命令生成逐行文本，可按客户端的要求加 `--format yaml` 生成 YAML 列表。上游提供的是富途 / Moomoo 独立版本。显式规则是本次导入的快照，后续上游新增域名需重新同步。 [上游 YAML](https://raw.githubusercontent.com/proxyBug/tigertrade-moomoo-rules/main/rule/Clash/Moomoo.yaml) · [上游说明](https://github.com/proxyBug/tigertrade-moomoo-rules)

```powershell
python scripts/render_rules.py futu-inline --proxy-group "已核实的代理组" --process-name FTNN.exe --source Moomoo.yaml --output futu-rules.txt
```

在 Android 上把 `--process-name` 的参数换成设备上核实的包名。富途牛牛实测为 `cn.futu.trader`。飞鸟手机端可以在批量编辑器内选择规则类型和策略组，步骤见 [Android 导入流程](android.md)。

## Windows 桌面纯 IP 连接

先从实际进程或安装目录核对可执行文件名。已验证的富途 Windows 主进程是 `FTNN.exe`，可添加 `PROCESS-NAME,FTNN.exe,<现有代理组>`。Mihomo 的进程匹配需可用，若设置为 `off` 则只有域名部分能生效。已有纯 IP 连接可能命中中国 IP 直连，放置进程规则时务必在该条规则之前。 [Mihomo 进程匹配](https://wiki.metacubex.one/config/rules/#process-name)

Windows 系统代理依赖应用主动使用，仍需要通过进程的 TCP 记录判断是否有连接绕过本机代理端口。目标 IP 和端口无法独立证明连接用途。接管绕过流量属于入站设置的变更，只有用户要求时才调整 TUN 或应用代理。把新建连接的进程、命中规则及出口作为客户端测试依据。 [系统代理和 TUN 说明](https://www.clashverge.dev/guide/term.html)
