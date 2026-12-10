# -*- coding: utf-8 -*-
"""
transcribe_to_srt_txt_v2.1_simplified.py
功能: 在当前目录下自动查找一个音频/视频文件 -> 输出 .srt 字幕 + .txt 纯文本，
     且稳定输出**简体中文**（繁体自动转简体）。
依赖:
  pip install openai-whisper moviepy opencc-python-reimplemented
  # CUDA 用户可先安装对应的 torch/torchaudio 版本以获得 GPU 加速

快速使用:
  1) 将脚本放到包含媒体文件的目录。
  2) 运行:  python transcribe_to_srt_txt_v2.1_simplified.py
  3) 在同目录下得到: <文件名>.srt 和 <文件名>.txt

可选参数:
  --model           Whisper 模型尺寸 (tiny/base/small/medium/large-v2/large-v3)，默认 base
  --lang            语言代码，默认 zh（中文）。注意 zh 并不保证简繁；本脚本靠 OpenCC 做 t2s。
  --no-opencc       关闭繁->简转换（默认开启）
  --max-line-chars  SRT 单行最大字符数，默认 42
  --prompt          额外的初始提示，强化“简体”倾向（默认已内置中文简体提示）
  --no-prompt       不使用任何初始提示

说明:
  即便设置 language="zh"，Whisper 仍可能输出繁体。本脚本使用 OpenCC 将繁体统一转换为简体，保证产物为简体。
"""
import os  # noqa: E402  — 供下方可选 SSL 开关使用

# ---- 可选：仅在模型下载遇到 SSL 证书错误时启用 ----
# 用法：设置环境变量 USEFULTOOLS_INSECURE_SSL=1 后运行。
# 注意：这会关闭证书校验，仅建议在受信任的本地网络临时使用，勿在生产环境开启。
if os.environ.get("USEFULTOOLS_INSECURE_SSL") == "1":
    import ssl
    ssl._create_default_https_context = ssl._create_unverified_context
    try:
        import aiohttp
        _orig_init = aiohttp.TCPConnector.__init__
        def _patched_init(self, *args, **kwargs):
            kwargs['ssl'] = False
            return _orig_init(self, *args, **kwargs)
        aiohttp.TCPConnector.__init__ = _patched_init
    except Exception:
        pass
# ---- /可选 ----

import sys
import argparse
from datetime import timedelta
import moviepy.editor as mp
import whisper

# 尝试导入 OpenCC（繁->简）
try:
    from opencc import OpenCC  # pip install opencc-python-reimplemented
except Exception:  # noqa: BLE001
    OpenCC = None

SUPPORTED_EXTS = [
    ".wav", ".mp3", ".m4a", ".flac", ".mp4", ".avi", ".mov", ".mkv", ".flv"
]

DEFAULT_INITIAL_PROMPT = (
    "以下内容为简体中文字幕，使用中文标点（，。？！：“”），统一用阿拉伯数字。"
)


def secs_to_srt_time(secs: float) -> str:
    if secs < 0:
        secs = 0
    td = timedelta(seconds=secs)
    total_ms = int(td.total_seconds() * 1000)
    hours = total_ms // (3600 * 1000)
    total_ms %= (3600 * 1000)
    minutes = total_ms // (60 * 1000)
    total_ms %= (60 * 1000)
    seconds = total_ms // 1000
    ms = total_ms % 1000
    return f"{hours:02d}:{minutes:02d}:{seconds:02d},{ms:03d}"


def extract_audio(input_path: str, audio_path: str = "__temp_audio.wav") -> str:
    """从视频提取音频到 wav（pcm_s16le），音频文件则原样返回"""
    ext = os.path.splitext(input_path)[1].lower()
    if ext in [".mp4", ".avi", ".mov", ".mkv", ".flv"]:
        video = mp.VideoFileClip(input_path)
        if video.audio is None:
            raise RuntimeError("视频中未找到音频流")
        video.audio.write_audiofile(audio_path, codec="pcm_s16le")
        return audio_path
    return input_path


def wrap_text(text: str, max_chars: int = 42) -> str:
    """按长度粗略切分字幕行（英文/空格语言更友好；中文会以空格分词结果为准）"""
    text = " ".join(text.strip().split())
    if len(text) <= max_chars:
        return text
    lines, line = [], ""
    for token in text.split():
        if len(line) + (1 if line else 0) + len(token) <= max_chars:
            line = (line + " " + token).strip()
        else:
            if line:
                lines.append(line)
            line = token
    if line:
        lines.append(line)
    return "\n".join(lines)


def write_srt(segments, srt_path: str, max_line_chars: int):
    with open(srt_path, "w", encoding="utf-8") as f:
        for idx, seg in enumerate(segments, start=1):
            start = secs_to_srt_time(seg["start"])  # type: ignore[index]
            end = secs_to_srt_time(seg["end"])      # type: ignore[index]
            text = wrap_text(seg["text"], max_line_chars)  # type: ignore[index]
            f.write(f"{idx}\n{start} --> {end}\n{text}\n\n")


def write_txt(segments, txt_path: str):
    full_text = " ".join(s["text"].strip() for s in segments).strip()  # type: ignore[index]
    with open(txt_path, "w", encoding="utf-8") as f:
        f.write(full_text + "\n")


def find_input_file() -> str:
    files = [f for f in os.listdir(".") if os.path.splitext(f)[1].lower() in SUPPORTED_EXTS]
    if not files:
        print("[ERROR] 当前目录没有找到音频/视频文件")
        sys.exit(1)
    if len(files) > 1:
        print("[WARNING] 找到多个文件，将处理第一个:", files[0])
    return files[0]


def transcribe_to_segments(
    input_path: str,
    model_size: str = "base",
    language: str = "zh",
    use_opencc: bool = True,
    initial_prompt: str | None = DEFAULT_INITIAL_PROMPT,
) -> list[dict]:
    print(f"[INFO] 加载 whisper 模型 ({model_size}) …")
    model = whisper.load_model(model_size)

    kwargs = {"language": language}
    if initial_prompt:
        kwargs.update({
            "initial_prompt": initial_prompt,
            # 是否使用上一片段作为条件文本，按偏好可切换；这里保持默认 True
            "condition_on_previous_text": True,
        })

    print(f"[INFO] 开始识别: {os.path.basename(input_path)}  |  language={language}")
    result = model.transcribe(input_path, **kwargs)

    # 初始化 OpenCC（若可用且需要）
    cc = None
    if use_opencc:
        if OpenCC is None:
            print("[WARN] 未安装 opencc-python-reimplemented，无法自动繁->简。\n"
                  "       请运行: pip install opencc-python-reimplemented")
        else:
            cc = OpenCC("t2s")

    segments: list[dict] = []
    for seg in result["segments"]:
        text = seg["text"].strip()
        if cc is not None:
            text = cc.convert(text)
        segments.append({
            "start": float(seg["start"]),
            "end": float(seg["end"]),
            "text": text,
        })

    print(f"[INFO] 识别语言(模型返回): {result.get('language', 'unknown')}")
    return segments


def main():
    parser = argparse.ArgumentParser(
        description="自动转写媒体为 SRT/TXT（中文繁->简稳定输出）"
    )
    parser.add_argument("--model", default="base", help="Whisper 模型尺寸，默认 base")
    parser.add_argument("--lang", default="zh", help="语言代码，默认 zh")
    parser.add_argument("--no-opencc", action="store_true", help="关闭繁->简转换")
    parser.add_argument("--max-line-chars", type=int, default=42, help="SRT 单行最大字符数，默认 42")
    parser.add_argument("--prompt", default=None, help="自定义初始提示，强化简体输出（默认内置中文简体提示）")
    parser.add_argument("--no-prompt", action="store_true", help="不使用任何初始提示")
    args = parser.parse_args()

    in_file = find_input_file()
    in_path = os.path.abspath(in_file)
    base = os.path.splitext(os.path.basename(in_path))[0]

    # 提取音频（若是视频）
    try:
        audio_path = extract_audio(in_path)
    except Exception as e:  # noqa: BLE001
        print(f"[ERROR] 提取音频失败: {e}")
        sys.exit(2)

    # initial_prompt 选择
    if args.no_prompt:
        initial_prompt = None
    else:
        initial_prompt = args.prompt if args.prompt is not None else DEFAULT_INITIAL_PROMPT

    # 执行转写
    try:
        segments = transcribe_to_segments(
            audio_path,
            model_size=args.model,
            language=args.lang,
            use_opencc=(not args.no_opencc),
            initial_prompt=initial_prompt,
        )
    except Exception as e:  # noqa: BLE001
        print(f"[ERROR] 识别失败: {e}")
        sys.exit(3)

    # 输出文件
    srt_path = base + ".srt"
    txt_path = base + ".txt"

    try:
        write_srt(segments, srt_path, max_line_chars=args.max_line_chars)
        write_txt(segments, txt_path)
    except Exception as e:  # noqa: BLE001
        print(f"[ERROR] 写文件失败: {e}")
        sys.exit(4)

    # 清理临时音频
    if audio_path.endswith("__temp_audio.wav") and os.path.exists(audio_path):
        try:
            os.remove(audio_path)
        except OSError:
            pass

    print("[DONE] 已输出：")
    print(" -", srt_path)
    print(" -", txt_path)


if __name__ == "__main__":
    main()
