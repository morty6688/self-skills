# 整套分流

使用 [基础分流模板](../assets/full-routing.yaml)，可用 [生成脚本](../scripts/render_rules.py) 比较方便地填入真实策略名。

```powershell
python scripts/render_rules.py full --proxy-group "已核实的代理组" --match-policy "原末尾 MATCH 的策略" --output routing.yaml
```

上面的命令从技能目录运行，需 Python 和 PyYAML。策略名都应取自现有订阅或用户指示。例如原配置的末尾是 `MATCH,FreeSocks`，并且该组也用于海外流量时，两项名称均填 `FreeSocks`。`--download-via` 可指定下载规则集用的现有代理策略。已确认 Windows 富途桌面进程名且需要覆盖纯 IP 连接时，可选 `--process-name FTNN.exe`。

Android 的 FlClash 可用 `--format flclash-js` 生成订阅扩展脚本。使用设备上实际安装的富途包名和 [Android 导入流程](android.md)。

模板顺序为私有域名和私网 IP 直连、广告拒绝、富途、Steam 中国区直连、AI / GitHub / Steam 国际 / 海外流媒体代理、明确归入海外的域名代理、中国大陆域名和已知中国 IP 直连，最后保留明确的兜底。已有的精确域名或应用例外按其用途放在通用规则之前。按需求删减时同时检查对应的 provider 定义和规则引用。核对同名 provider 及缓存路径，避免覆盖已有资源。

MetaCubeX 的域名和 IP 数据使用 `format: mrs`，分别对应 `behavior: domain` 和 `behavior: ipcidr`。富途上游提供的 `payload` YAML 使用 `format: yaml`、`behavior: classical`。目标 IP 规则中的 `no-resolve` 控制匹配时是否额外发起 DNS 查询。模板每 86400 秒检查更新，自动更新覆盖远程规则集的内容。首次加载需要可用的缓存或可达的上游。独立环境下校验实际下载文件，格式与类型均以当前内核验证为准。 [MetaCubeX 规则源](https://github.com/MetaCubeX/meta-rules-dat) · [Mihomo 规则集文档](https://wiki.metacubex.one/config/rule-providers/) · [Mihomo 路由规则](https://wiki.metacubex.one/config/rules/)
