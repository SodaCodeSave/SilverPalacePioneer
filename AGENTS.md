# AGENTS.md

本仓库是 MaaFramework 项目「白银之城开荒助手」（`SilverPalacePioneer`，游戏《白银之城》）。修改前先看本文件与 `README.md`。

## 关键路径

| 路径 | 作用 |
| --- | --- |
| `icon.png` | 应用图标 |
| `assets/interface.json` | ProjectInterface V2 配置：控制器、资源、任务入口、选项、Agent |
| `assets/resource/pipeline/*.json` | 任务流水线（jsonc，递归加载） |
| `assets/resource/image/` | 模板匹配图片，必须按短边 720p 缩放后的截图裁剪 |
| `assets/resource/model/ocr/` | OCR 模型（不入库） |
| `agent/main.py` | Python AgentServer 入口，导入 `my_reco.py` / `my_action.py` 完成注册 |
| `deps/tools/*.schema.json` | pipeline / interface / custom action / custom recognition 的 JSON Schema |
| `deps/docs/zh_cn/` | 本地 MaaFramework 文档（流水线协议、控制方式等） |

## 修改约定

- Pipeline 节点命名唯一，字段以 `deps/tools/pipeline.schema.json` 为准；写节点前先查 schema，不要凭记忆造字段。
- 识别区域、模板图片、点击坐标均基于控制器缩放后的分辨率（默认短边 720）；坐标与 `roi` 使用 `[x, y, w, h]`。
- 自定义识别 / 动作在 `agent/` 中用装饰器注册：`@AgentServer.custom_recognition("<id>")`、`@AgentServer.custom_action("<id>")`，pipeline 中通过 `"custom_recognition"` / `"custom_action"` 引用同名 id。
- 新增可运行任务时同步更新 `assets/interface.json` 的 `task` 列表。
- 注释只写功能含义，不写改动过程。
- 不要提交 `deps/`、`picli/`、`install/`、`node_modules/`、OCR 模型文件。

## 常用命令

```bash
# JSON Schema 校验（pipeline + interface）
python tools/validate_schema.py --schema-dir deps/tools --resource-dirs assets/resource --exclude-dirs assets/resource/announcement --interface-files assets/interface.json

# maa-tools 资源检查
npx @nekosu/maa-tools check

# 启动 MaaPiCli 调试（同步 assets/agent 到 picli/ 后运行）
python tools/run_picli.py
python tools/run_picli.py -d

# 启动 MXU 图形界面（下载到 ui/ 并同步运行目录；--prepare 仅准备不启动）
python tools/run_mxu.py
python tools/run_mxu.py --prepare

# 验证 Agent 可导入
cd agent && python -c "import main"
```
