# useful-tools

一组通用小工具：图片处理、文档合并、八字排盘、罗盘叠加、视频转字幕。

来源：个人自动化脚本库，挑选通用部分整理。**已移除所有 API 密钥、个人路径和网络证书绕过**（个别工具保留可选开关）。

## 目录

| 工具 | 用途 | 主要依赖 |
|---|---|---|
| [`tools/image-utils/`](tools/image-utils/) | 图片批量改尺寸、图片转 PDF、九宫格拼图 | Pillow, img2pdf |
| [`tools/doc-utils/`](tools/doc-utils/) | Word/PDF 按类型合并、Excel 转 CSV 并合并 | pandas, python-docx, PyPDF2 |
| [`tools/bazi/`](tools/bazi/) | 八字排盘 CLI（四柱/十神/纳音/五行/大运/流年） | lunar_python |
| [`tools/compass-overlay/`](tools/compass-overlay/) | 罗盘背景图叠加 GUI（PySide6，可打包 exe） | PySide6 |
| [`tools/video-to-subtitle/`](tools/video-to-subtitle/) | 音视频转简体中文 SRT+TXT；文本转定时 SRT | openai-whisper, moviepy, opencc |

## 快速开始

```bash
pip install Pillow img2pdf pandas python-docx PyPDF2 lunar-python PySide6 openai-whisper moviepy opencc-python-reimplemented
```

各工具详细用法见各自目录的 README.md。

## 安全说明

- 本仓库不含任何真实 API key、token 或个人绝对路径。
- `video-to-subtitle/transcribe_to_srt_txt.py` 的 SSL 校验绕过已改为**可选**，默认关闭；仅在模型下载遇证书错误时设置环境变量 `USEFULTOOLS_INSECURE_SSL=1`，且不要在不可信网络使用。
- 运行脚本只会读写当前目录，不会联网上传数据（Whisper 首次运行会下载模型）。

## License

未指定。使用风险自负。
