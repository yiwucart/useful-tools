# compass-overlay — 罗盘背景图叠加 GUI

PySide6 写的桌面小工具：加载罗盘背景图，在图上叠加可拖动/旋转的标记，支持 6 种底色（黑/白/黄/红/蓝 + 默认），可复位。

依赖：`pip install PySide6`

运行：`python compass_overlay_tk.py`

资源：`compass_bg*.png` 必须与脚本同目录。脚本内 `resource_path()` 同时兼容源码运行和 PyInstaller 单文件打包。

打包示例：
```bash
pyinstaller -F -w compass_overlay_tk.py --add-data "compass_bg*.png;."
```
