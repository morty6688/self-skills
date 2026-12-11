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

## Windows 桌面项目构建与上游 PR

- 完成 Windows 桌面项目的功能改动或缺陷修复后，主动按项目现有流程编译 Windows `.exe` 供测试。交付时给出产物的绝对路径、构建所用分支和实测状态。运行测试时核对实际启动的程序路径，确保测试的是本次构建。
- 项目已有本地维护分支（如 `local-main` 或 `codex/local-main`）时，主动将本次改动合入该分支，同步更新 README、维护分支差异说明等相关文档，再从更新后的维护分支编译测试用 `.exe`。
- 提交上游 PR 时，使用基于上游目标分支的独立功能分支。先用包含本次改动的 `.exe` 在 Windows 上实际验证受影响的功能，测试通过后再推送 PR 分支并创建或更新 PR。测试期间追加的修复也要重新构建并实测。需要用户手动验证时，先提供产物路径和测试步骤，等用户确认通过再推送。

## 打标构建与发布说明

- 打版本标签触发构建并发布时，在 Release 说明中根据与上一发布版本的实际差异，列出本版新增功能、修复和行为变化，并在改动说明后保留 **Full Changelog** 代码对比链接。
