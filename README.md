<!-- markdownlint-disable MD033 MD041 -->
<p align="center">
  <img alt="LOGO" src="https://cdn.jsdelivr.net/gh/MaaAssistantArknights/design@main/v1/icons/maa-logo_512x512.png" width="256" height="256" />
</p>

<div align="center">

# MaaSilverPalace

</div>

基于 [MaaFramework](https://github.com/MaaXYZ/MaaFramework) 的《白银之城》自动化助手。

> **MaaFramework** 是基于图像识别技术的自动化黑盒测试框架，使用 JSON 描述任务流水线（Pipeline），并可通过 Python Agent 扩展自定义识别与动作。

## 项目结构

```tree
├── assets/
│   ├── interface.json          # ProjectInterface 配置：控制器、资源、任务、选项、Agent
│   └── resource/
│       ├── image/              # 模板匹配图片（按 720p 短边缩放后的无损截图裁剪）
│       ├── model/ocr/          # OCR 模型 det.onnx / rec.onnx / keys.txt
│       └── pipeline/           # 任务流水线，递归读取所有 json
├── agent/                      # Python Agent：自定义识别与动作
├── deps/
│   ├── bin/                    # MaaFramework win-x86_64 运行库（不入库）
│   ├── maapicli/               # MaaPiCli 官方命令行客户端（不入库）
│   └── tools/                  # pipeline / interface 等 JSON Schema
├── tools/
│   ├── run_picli.py            # 构建本地运行目录并启动 MaaPiCli
│   ├── validate_schema.py      # JSON Schema 校验
│   └── install.py              # 发版打包脚本
├── docs/                       # 开发文档
└── .github/workflows/          # CI：检查、发布
```

## 开发环境

已就绪的本地环境：

- MaaFramework `v6.0.0` 运行库：`deps/bin/`（含 `MaaNode.node`、`MaaWin32ControlUnit.dll` 等）
- MaaPiCli `v6.0.0`：`deps/maapicli/bin/`（官方 ProjectInterface CLI）
- OCR 模型：`assets/resource/model/ocr/`（ppocr_v6-small）
- Python 包：`MaaFw 6.0.0`、`json-with-comments`、`jsonschema`、`referencing`
- 校验工具：`npm ci` 已安装 `@nekosu/maa-tools`

## 常用命令

```bash
# 校验 pipeline / interface 是否符合 Schema
python tools/validate_schema.py --schema-dir deps/tools --resource-dirs assets/resource --exclude-dirs assets/resource/announcement --interface-files assets/interface.json

# 使用 maa-tools 检查资源与配置
npx @nekosu/maa-tools check

# 交互式运行 MaaPiCli（首次需选择控制器、资源、任务并保存配置）
python tools/run_picli.py

# 使用已保存的配置直接运行
python tools/run_picli.py -d
```

`tools/run_picli.py` 会把 `deps/maapicli/bin`、`assets/interface.json`、`assets/resource`、`agent` 同步到 gitignored 的 `picli/` 目录，再在该目录启动 `MaaPiCli.exe`（MaaPiCli 以可执行文件所在目录作为项目目录）。修改 `assets/` 或 `agent/` 后重新运行即可生效。

## 控制器

- **安卓端（Adb）**：支持模拟器 / 真机，国服包名 `com.happyelements.silverpalace`，国际服 `com.elementagames.silverpalace.google`。
- **桌面端（Win32）**：窗口标题匹配 `SilverPalace`（国际服 `SilverPalaceClient` / 国服 `SilverPalace`），`screencap` 为 `FramePool`，并开启 `permission_required`（游戏进程为管理员权限）。输入方式已实测使用 `PostMessageWithCursorPos`（不生效时改用 `Seize` 或 `Interception`，说明见 [控制方式](./deps/docs/zh_cn/2.4-控制方式说明.md)）。

## 后台自动跳过（剧情 / 教程 / 钩索）

单一后台循环任务，持续轮询，命中哪个处理哪个：

- **钩索**：自定义识别 `hook_prompt`（`agent/my_reco.py`）用 F 键帽模板匹配，命中后按 `F` 键；持续识别，可连续触发。
- **剧情**：右上角跳过图标（`skip_button.png`）→ 点击 → “剧情梗概”弹窗的“跳过剧情”按钮（`skip_confirm.png`）→ 点击。跳过按钮隐藏时由玩家自行点击画面唤醒。
- **教程**：下一页箭头可用时点击下一页（`page_next.png`），到最后一页后点击“确定”（`tutorial_confirm.png` + 页码圆点高亮双条件）。
- 识别区域与模板均基于短边 720p（1280×720）游戏画面。

## Agent

`interface.json` 已启用 `agent`，子进程为 `python ./agent/main.py`（需 `python` 在 PATH 中，且已安装 `MaaFw`）。自定义识别 / 动作写法见 [agent.md](./docs/zh_cn/develop/agent.md)。

## 如何开发

- [如何开发](./docs/zh_cn/develop/how_to_develop.md)
- [个性化配置](./docs/zh_cn/develop/custom_configure.md)
- [常见问题](./docs/zh_cn/develop/faq.md)
- 本地 MaaFramework 文档：`deps/docs/zh_cn/`（含 [任务流水线协议](./deps/docs/zh_cn/3.1-任务流水线协议.md)、[ProjectInterface V2](./deps/docs/zh_cn/3.3-ProjectInterfaceV2协议.md)）

## 发版

推送 `v*` 标签后，[发布工作流](./.github/workflows/install.yml) 会打包 Windows / macOS / Linux 的 MXU 与 Android 的 MaaFwApp。发版前请按 [如何开发](./docs/zh_cn/develop/how_to_develop.md) 配置仓库 Actions 权限与签名密钥。

## 鸣谢

本项目由 **[MaaFramework](https://github.com/MaaXYZ/MaaFramework)** 强力驱动，模板来自 [MaaPracticeBoilerplate](https://github.com/MaaXYZ/MaaPracticeBoilerplate)。
