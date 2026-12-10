# image-utils — 图片处理三件套

| 脚本 | 用途 | 用法 |
|---|---|---|
| `resize_images.py` | 批量改尺寸，支持等比缩放 | 改脚本内 `target_width` / `target_height` 参数，或调用 `batch_resize_images()` |
| `convert_img.py` | 文件夹内图片按顺序合成一个 PDF | `python convert_img.py`，按脚本内提示输入图片目录 |
| `make_collage_9x16.py` | 随机取 N 张图拼成 9:16 长图 | 调用 `make_collage(image_folder, num_images=5)` |

依赖：`pip install Pillow img2pdf`

支持格式：jpg/jpeg/png/bmp/gif/tiff。
