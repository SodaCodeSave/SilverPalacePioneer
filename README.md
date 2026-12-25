<!-- markdownlint-disable MD033 MD041 -->
<p align="center">
  <img alt="LOGO" src="icon.png" width="256" height="256" />
</p>

<div align="center">

# 白银之城开荒助手

</div>

> [!IMPORTANT]
> 本项目已停止独立维护，建议使用 [**MaaSilverPalace（Maa 白银之城）**](https://github.com/ArsvineZhu/MaaSilverPalace)。开荒辅助功能已提交移植 PR，本仓库仅保留历史版本。

白银之城开荒助手（SilverPalacePioneer）提供《白银之城》一键开荒辅助等功能，由 MaaFramework 强力驱动

遇到问题请去 Issues 反馈，或前往 QQ 交流群进行反馈

QQ 交流群：**851367876**

## 功能

- 自动跳过剧情
- 自动翻页教程
- 自动钩索
- 自动交互
- 自动战斗（自动左键攻击、自动化解、QTE 连按 F）

> 以上功能由「一键开荒辅助」任务中的「功能开关」控制，默认全开，至少勾选一项；未勾选的功能不会执行。桌面端控制器需要以管理员权限运行，且识别基于 16:9（短边 720）画面；红色危险预警的自动 Shift 闪避暂未实现。

## 安装与使用

> 目前仅支持桌面端（Windows / Linux / macOS）Win32 控制器，**暂不支持模拟器和安卓端（手机 / 平板）**。

### 桌面端（Windows/Linux/macOS）

> 桌面端目前只对比例为 16:9 的游戏客户端提供支持，如果你的游戏客户端比例不为 16:9，请自行调整分辨率。

1. 前往 [GitHub Releases](https://github.com/SodaCodeSave/MaaSilverPalace/releases) 下载对应系统的压缩包 `MaaSilverPalace-<系统>-<架构>-<版本>.zip`。
2. 将压缩包完整解压到独立目录，运行包内的 `mxu.exe` / `mxu.app` / `mxu`（Windows 为 `mxu.exe`，macOS 为 `mxu.app`，Linux 为 `mxu`）。发布包已内置便携 Python 运行环境和 OCR 模型，无需额外安装。
3. 首次使用请先选择控制器与任务，保存配置后即可启动「一键开荒辅助」。
4. 由于游戏进程为管理员权限，请以管理员身份运行主程序。

## 参与开发或贡献

请查阅 [参与贡献指南](./docs/zh_cn/develop/pull_request_guidelines.md)：反馈问题请参考 [如何开发](./docs/zh_cn/develop/how_to_develop.md) 中的调试说明，提交修改请参考 [提交 Pull Request (PR)](./docs/zh_cn/develop/pull_request_guidelines.md) 了解审查标准与提交说明。

参考文档：[如何开发](./docs/zh_cn/develop/how_to_develop.md) · [个性化配置](./docs/zh_cn/develop/custom_configure.md) · [常见问题](./docs/zh_cn/develop/faq.md) · [Agent 与自定义识别](./docs/zh_cn/develop/agent.md) · [AI 工具入口](./AGENTS.md)

## 鸣谢

本项目由 [**MaaFramework**](https://github.com/MaaXYZ/MaaFramework) 强力驱动！

本项目模板来自 [MaaPracticeBoilerplate](https://github.com/MaaXYZ/MaaPracticeBoilerplate)。

感谢以下开发者对本项目作出的贡献：

## 相关项目

- [**MaaFramework**](https://github.com/MaaXYZ/MaaFramework) 基于图像识别的自动化黑盒测试框架
- [**MFAAvalonia**](https://github.com/MaaXYZ/MFAAvalonia) 基于 Avalonia 的通用 GUI，由 MaaFramework 强力驱动
- [**MXU**](https://github.com/MaaXYZ/MXU) 基于 Web 技术的 MaaFramework 通用 GUI
- [**MaaFwApp**](https://github.com/Aliothmoon/MaaFwApp) 基于 Android 的 MaaFramework 通用 GUI
- [**MaaPipelineEditor**](https://github.com/kqcoxn/MaaPipelineEditor) 可视化阅读与构建 Pipeline，功能完备，极致轻量跨平台，提供渐进式本地功能扩展，无缝兼容新旧项目

## 免责声明

1. **用途声明**：本项目（白银之城开荒助手 / SilverPalacePioneer）仅用于个人学习交流图像识别与自动化测试技术，属于非营利性的开源学习工具，请勿将本项目用于商业盈利或任何非法用途。
2. **版权归属**：本项目所涉及的游戏画面、文本、图标及相关素材的著作权均归游戏开发商与运营商所有。本项目为第三方开源项目，与《白银之城》官方运营团队没有任何关联。
3. **风险自担**：请合理使用辅助工具，并遵守游戏《用户服务协议》与相关法律法规。由于使用本项目所可能导致的任何风险（包括但不限于账号异常、游戏封禁、数据异常或设备问题等），均需由使用者自行评估并承担，本项目开发者及贡献者不承担任何形式的法律责任。
4. **完全免费**：本项目在 GitHub 完全免费开源。若您未被告知以上内容并付费获取了本项目或其衍生修改版本，请立即申请退款并向我们反馈。
