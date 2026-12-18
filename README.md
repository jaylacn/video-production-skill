# Video Production Skill / 视频生产 Skill

将口播稿或字幕整理为分期剪辑表，归档与选择素材，编写逐段剪辑指令，并按表制作可编辑的剪映粗剪工程。入口是 [SKILL.md](SKILL.md)，五个阶段的详细流程位于 `references/`。本仓库保留原有流程和模板。

## 功能

1. 从稿件、SRT、VTT 或 JSON 建立 Excel 剪辑表，默认 9:16。
2. 归档用户素材，或调用用户已安装的风格 Skill 制作素材。
3. 用本地选片台预览、确定片段和取用时间，并回填工作簿。
4. 编写画面、声音、字幕动效及素材时间的逐段指令。
5. 基于工作簿制作剪映草稿，并在剪映中验收。

## 安装

将本目录复制到支持本地 Skill 的代理技能目录，例如 `~/.codex/skills/video-production/`，然后重启或刷新代理。使用前准备 Python 3、可读写的 Excel 工作簿工具、`ffprobe`（FFmpeg）、浏览器，以及目标版本的剪映。第五步还需要与剪映版本兼容的草稿写入库，例如 `pyJianYingDraft`。根据所选风格另装对应 Skill；相关工作流见 `references/02-video-style.md`。没有所需工具时，按阶段文档标注阻碍，勿声称已完成草稿验收。

## 首次使用需要提供什么

告诉代理本期名称（例如「第一期」），并提供口播稿、逐字稿或字幕文件。SRT/VTT 是包含字幕文字和起止时间的文本文件；若有口播音频或视频，请同时提供，便于核对时间。若文案没有时间码，代理应让用户选择：补充带时间码的文案或字幕；或提供口播音频/视频，由代理分析、对齐时间码并写入 Excel。只有文字且没有可靠时间来源时，不能生成真实时间码。视频素材可以等到第二步再提供。首次使用还需选择一个可读写的视频生产根目录；`~/Desktop/视频素材/` 只是建议。每期文件放在 `<根目录>/<期数>/`。

**不用自行准备空白工作簿。** Skill 自带 `assets/broll-edit 模板.xlsx`（另附 Numbers 原模板），第一步会从模板生成并核验本期剪辑表。SRT 输入会由第一步处理为本期 `subtitles.srt`。选片台脚本读取这个带时间码的字幕文件和已生成的工作簿；如果输入是 VTT、JSON 或音视频分析结果，先转换并核验为本期 `subtitles.srt`；若输入没有完整时间码，先按上述两种方式补齐并核验，才能使用该脚本进行按时长选片。

## 使用示例

向代理说明：「用 video-production Skill 制作第一期 9:16 视频。这是我的口播稿和配套音频；把项目放在我指定的根目录。先生成剪辑表，之后我再提供素材。」随后按阶段核对工作簿、选择素材并制作草稿。查看脚本参数可运行 `python3 scripts/split_srt_commas.py --help` 或 `python3 scripts/build_selection_desk.py --help` 查看参数；选片台的完整命令见 `references/03-selection-desk.md`。

## 依赖与限制

脚本使用 Python 标准库；模板为 XLSX、Numbers 和 HTML。`ffprobe`、工作簿编辑工具、浏览器、剪映、草稿写入库及风格 Skill 是阶段性外部依赖。剪映及 Numbers 有平台限制；不同版本的草稿格式和导入方式须在目标环境实测。本仓库未附私有素材、API Key 或第三方风格 Skill；端到端剪映验收尚未在发布副本中验证。

## 授权

本项目采用 [MIT License](LICENSE)，包含作者确认原创并授权公开的模板和 HTML 选片台。剪映、FFmpeg、pyJianYingDraft 和可选风格 Skill 各自遵循其许可证，本项目不分发它们。

---

# English

This skill turns spoken scripts or subtitles into episode edit workbooks, organizes and selects media, writes segment level edit directions, and guides creation of an editable Jianying rough cut. [SKILL.md](SKILL.md) is the entry point; `references/` contains the five stage workflow. The original workflow and templates are retained.

## Features

1. Create an Excel edit workbook from scripts, SRT, VTT, or JSON; default aspect ratio is 9:16.
2. Organize supplied media or invoke a separately installed style skill.
3. Preview and choose clips in a local selection desk and write selections back to the workbook.
4. Record visual, audio, caption, and source timing directions for each segment.
5. Build a Jianying draft from the workbook and validate it in Jianying.

## Installation

Copy this directory into the local skill directory of a compatible agent, for example `~/.codex/skills/video-production/`, then refresh the agent. Prepare Python 3, an Excel workbook editing tool, FFmpeg's `ffprobe`, a browser, and a compatible Jianying installation. Stage five also needs a draft writer compatible with the installed Jianying version, such as `pyJianYingDraft`. Install any selected style skill separately. On first use, choose a writable production root; `~/Desktop/视频素材/` is only a suggestion. Each episode uses `<root>/<episode>/`.

## First use: what to provide

Give the agent an episode name and your spoken script, transcript, or subtitle file. SRT/VTT are text files containing captions with start and end times. Supply the narration audio or video when available so timing can be checked. If the script has no timestamps, the agent should offer two choices: supply a timed script or subtitle file, or supply narration audio/video so the agent can analyze it, align the text, verify timing, and write the timestamps into Excel. Text alone cannot establish actual spoken timing. Media footage can be supplied at stage two. Choose a writable production root; `~/Desktop/视频素材/` is only a suggestion.

**You do not need to prepare a blank workbook.** Stage one copies the bundled `assets/broll-edit 模板.xlsx` template (a Numbers original is also included). When an SRT is supplied, stage one creates `subtitles.srt` for the episode. The selection desk script reads that timed subtitle file and the generated workbook. For VTT, JSON, or timing aligned from audio/video, first convert and verify the cues as episode `subtitles.srt`. For untimed input, complete and verify timing through one of the two choices above before time based clip selection.

## Example

Ask your agent: “Use the video-production skill for episode one in 9:16. Here are my script and narration audio. Put the project under my chosen root, create the edit workbook first, and I will supply media later.” Review each stage before proceeding. Run `python3 scripts/build_selection_desk.py --help` for script options; `references/03-selection-desk.md` contains the full selection desk command.

## Dependencies and status

The bundled Python scripts use the standard library. Workbook editing, `ffprobe`, browser support, Jianying, its draft writer, and optional style skills are external stage specific requirements. Numbers and Jianying are platform dependent. Draft compatibility and end to end acceptance need verification on the target system. No private media or external style skill is included. This project uses the [MIT License](LICENSE); third party tools retain their own licenses.
