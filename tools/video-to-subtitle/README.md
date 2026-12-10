# video-to-subtitle — 字幕工具

## transcribe_to_srt_txt.py

自动查找当前目录下第一个音视频文件，输出 `.srt` 字幕 + `.txt` 纯文本，**稳定输出简体中文**（Whisper 即使设 `zh` 也可能出繁体，本脚本用 OpenCC 转简）。

依赖：`pip install openai-whisper moviepy opencc-python-reimplemented`
（CUDA 用户可先装对应版本 torch/torchaudio 加速）

```bash
python transcribe_to_srt_txt.py                    # 默认 base 模型、中文、繁转简
python transcribe_to_srt_txt.py --model medium     # 更准
python transcribe_to_srt_txt.py --lang en          # 英文
python transcribe_to_srt_txt.py --no-opencc        # 关闭繁转简
```

参数：`--model`、`--lang`、`--no-opencc`、`--max-line-chars`（默认 42）、`--prompt`、`--no-prompt`。

⚠️ SSL：默认开启证书校验。仅当模型下载报证书错误时，才设置 `USEFULTOOLS_INSECURE_SSL=1` 临时绕过，切勿在不可信网络使用。

## make_short_subtitles.py

把本地文本文件按短句切分，均匀分配到总时长，生成定时 SRT。

```bash
python make_short_subtitles.py
```

脚本会自动查找当前目录的 txt 文件。
