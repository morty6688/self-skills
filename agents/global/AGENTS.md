## Windows 本机网页界面测试

- Codex 自行启动浏览器做网页界面测试时，使用 Google Chrome。每次运行都创建一个全新的临时浏览器配置目录。
- 使用 Playwright 时，调用 `chromium.launchPersistentContext(tempDir, { channel: "chrome", headless: true })`。直接启动浏览器时，显式调用 `chrome.exe`，并传入 `--headless` 和 `--user-data-dir=<本次运行的临时目录>`。
- 测试结束后关闭本次测试的 Chrome 实例，再清理临时目录。仅在任务明确要求验证 Edge 兼容性时启动 Edge。

## GitHub 操作

- 查询或操作 GitHub 上的仓库、Issue、Pull Request、Release 或 Actions 时，优先直接使用 GitHub CLI（`gh`）。`gh` 不可用或无法完成操作时，再考虑 GitHub 连接器。
- 用户明确指定工具时，按用户指定的工具执行。

## Android 真机测试

- 需要更新手机上的 APK 才能验证 Android 改动时，直接检查已连接的测试手机。设备可用就构建 APK，按项目的方式覆盖安装并保留现有应用数据，然后执行本次改动相关的真机测试，汇报实际结果。
- 没有可用的已连接手机时，说明设备状态，并汇报已完成的其他验证。
