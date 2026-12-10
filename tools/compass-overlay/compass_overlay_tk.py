import os
import sys
from PySide6.QtCore import Qt, QPoint
from PySide6.QtGui import QPixmap, QTransform
from PySide6.QtWidgets import (
    QApplication, QWidget, QLabel,
    QVBoxLayout, QHBoxLayout, QPushButton
)


def resource_path(rel_path: str) -> str:
    """
    兼容 PyInstaller（单文件）与源码运行的资源路径。
    """
    base = getattr(sys, "_MEIPASS", os.path.abspath(os.path.dirname(__file__)))
    return os.path.join(base, rel_path)


class Overlay(QWidget):
    # ====== 默认状态（复位会回到这里） ======
    DEFAULT_ANGLE = 0
    DEFAULT_COLOR_KEY = "黑"
    DEFAULT_TARGET_PX = 520  # 初始罗盘直径（像素）——你说“再大一些”

    MIN_TARGET_PX = 200
    MAX_TARGET_PX = 2000

    def __init__(self):
        super().__init__()

        # 窗口：无边框、置顶、工具窗（不出现在任务栏）
        self.setWindowFlags(
            Qt.FramelessWindowHint |
            Qt.WindowStaysOnTopHint |
            Qt.Window
        )
        self.setAttribute(Qt.WA_TranslucentBackground, True)

        # 状态
        self.angle = self.DEFAULT_ANGLE
        self.target_px = self.DEFAULT_TARGET_PX
        self.color_key = self.DEFAULT_COLOR_KEY

        # 拖动与缩放
        self._dragging = False
        self._scaling = False
        self._drag_pos = QPoint()
        self._scale_start_y = 0

        # UI
        self._build_ui()

        # 资源（多配色罗盘）
        self.color_map = {
            "黑": "compass_bg_black.png",   # 没有黑色文件会自动回退到 compass_bg.png
            "白": "compass_bg_white.png",
            "黄": "compass_bg_yellow.png",
            "红": "compass_bg_red.png",
            "蓝": "compass_bg_blue.png",
        }

        self.base_pixmap = QPixmap()
        self._load_pixmap(self.color_key)

        # 初次显示：居中
        self._first_show = True

        # 透明度（固定）
        self.setWindowOpacity(0.85)

        self.render()

    # ---------------- UI ----------------
    def _btn(self, text, func, w=72, h=40):
        b = QPushButton(text)
        b.clicked.connect(func)
        b.setFixedSize(w, h)
        b.setStyleSheet("""
            QPushButton {
                background-color: rgba(0, 0, 0, 190);
                color: white;
                border: 1px solid rgba(255,255,255,40);
                border-radius: 10px;
                font-size: 16px;
            }
            QPushButton:hover {
                background-color: rgba(0, 0, 0, 220);
            }
            QPushButton:pressed {
                background-color: rgba(0, 0, 0, 240);
            }
        """)
        return b

    def _build_ui(self):
        # 罗盘显示
        self.label = QLabel(self)
        self.label.setAlignment(Qt.AlignCenter)
        # 关键：鼠标事件“穿过 label”，主窗口接管拖动/缩放
        self.label.setAttribute(Qt.WA_TransparentForMouseEvents, True)

        # 底部菜单（两行）
        self.btn_zoom_out = self._btn("−", self.zoom_out)
        self.btn_zoom_in = self._btn("+", self.zoom_in)
        self.btn_right90 = self._btn("+90", self.rotate_right)   # 删除 -90（按你的要求）
        self.btn_fine_left = self._btn("-1", self.rotate_fine_left)
        self.btn_fine_right = self._btn("+1", self.rotate_fine_right)
        self.btn_min = self._btn("收起", self.showMinimized, w=88)

        # 颜色
        self.btn_black = self._btn("黑", lambda: self.set_color("黑"))
        self.btn_white = self._btn("白", lambda: self.set_color("白"))
        self.btn_yellow = self._btn("黄", lambda: self.set_color("黄"))
        self.btn_red = self._btn("红", lambda: self.set_color("红"))
        self.btn_blue = self._btn("蓝", lambda: self.set_color("蓝"))

        # 退出放第二行（按你的要求）
        self.btn_close = self._btn("退出", self.close, w=88)

        # 第一行
        row1 = QHBoxLayout()
        row1.setSpacing(10)
        row1.addWidget(self.btn_zoom_out)
        row1.addWidget(self.btn_zoom_in)
        row1.addWidget(self.btn_right90)
        row1.addWidget(self.btn_fine_left)
        row1.addWidget(self.btn_fine_right)
        row1.addWidget(self.btn_min)

        # 第二行
        row2 = QHBoxLayout()
        row2.setSpacing(10)
        row2.addWidget(self.btn_black)
        row2.addWidget(self.btn_white)
        row2.addWidget(self.btn_yellow)
        row2.addWidget(self.btn_red)
        row2.addWidget(self.btn_blue)
        row2.addStretch(1)
        row2.addWidget(self.btn_close)

        self.controls = QWidget(self)
        ctrl_v = QVBoxLayout(self.controls)
        ctrl_v.setSpacing(10)
        ctrl_v.setContentsMargins(16, 14, 16, 14)
        ctrl_v.addLayout(row1)
        ctrl_v.addLayout(row2)

        self.controls.setStyleSheet("""
            QWidget {
                background-color: rgba(0, 0, 0, 90);
                border-radius: 18px;
            }
        """)

        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(12)

        layout.addWidget(self.label, alignment=Qt.AlignHCenter | Qt.AlignTop)
        layout.addWidget(self.controls, alignment=Qt.AlignHCenter | Qt.AlignBottom)

    # ---------------- 资源/渲染 ----------------
    def _load_pixmap(self, key: str):
        fname = self.color_map.get(key, "compass_bg.png")
        p = resource_path(fname)
        if not os.path.exists(p):
            p = resource_path("compass_bg.png")

        pm = QPixmap(p)
        if pm.isNull():
            # 兜底：避免闪退
            pm = QPixmap(1, 1)
            pm.fill(Qt.transparent)

        self.base_pixmap = pm

    def render(self):
        # Qt 原生旋转（避免“红边/粉边”）
        t = QTransform().rotate(self.angle)
        pm = self.base_pixmap.transformed(t, Qt.SmoothTransformation)

        # 缩放（保持正方形）
        target = int(max(self.MIN_TARGET_PX, min(self.MAX_TARGET_PX, self.target_px)))
        pm = pm.scaled(target, target, Qt.KeepAspectRatio, Qt.SmoothTransformation)

        self.label.setPixmap(pm)
        self.label.setFixedSize(pm.size())

        # 控件面板尺寸
        ctrl_w = self.controls.sizeHint().width()
        ctrl_h = self.controls.sizeHint().height()

        # 窗口尺寸：宽至少容纳菜单；高=罗盘高度+菜单高度+间距
        w = max(pm.width(), ctrl_w)
        h = pm.height() + ctrl_h + 12
        self.resize(w, h)

        # 手动摆放：保证“罗盘以菜单中心为参考居中”
        label_x = (w - pm.width()) // 2
        self.label.move(label_x, 0)

        ctrl_x = (w - ctrl_w) // 2
        self.controls.setFixedWidth(ctrl_w)
        self.controls.move(ctrl_x, pm.height() + 12)

    # ---------------- 操作：缩放/旋转/复位/颜色 ----------------
    def zoom_in(self):
        self.target_px = min(self.MAX_TARGET_PX, int(self.target_px * 1.12))
        self.render()

    def zoom_out(self):
        self.target_px = max(self.MIN_TARGET_PX, int(self.target_px / 1.12))
        self.render()

    def rotate_right(self):
        self.angle = (self.angle + 90) % 360
        self.render()

    def rotate_fine_left(self):
        self.angle = (self.angle - 1) % 360
        self.render()

    def rotate_fine_right(self):
        self.angle = (self.angle + 1) % 360
        self.render()

    def set_color(self, key: str):
        self.color_key = key
        self._load_pixmap(key)
        self.render()

    def reset_view(self):
        self.angle = self.DEFAULT_ANGLE
        self.target_px = self.DEFAULT_TARGET_PX
        self.color_key = self.DEFAULT_COLOR_KEY
        self._load_pixmap(self.color_key)
        self.render()

    # ---------------- 鼠标：拖动/缩放 ----------------
    def mousePressEvent(self, e):
        if e.button() == Qt.LeftButton:
            self._dragging = True
            self._drag_pos = e.globalPosition().toPoint() - self.frameGeometry().topLeft()

        # 右键拖动缩放：窗口+罗盘一起变
        if e.button() == Qt.RightButton:
            self._scaling = True
            self._scale_start_y = int(e.globalPosition().y())

    def mouseMoveEvent(self, e):
        if self._dragging:
            self.move(e.globalPosition().toPoint() - self._drag_pos)

        if self._scaling:
            y = int(e.globalPosition().y())
            delta = y - self._scale_start_y
            self.target_px = int(max(self.MIN_TARGET_PX, min(self.MAX_TARGET_PX, self.target_px + delta * 2)))
            self._scale_start_y = y
            self.render()

    def mouseReleaseEvent(self, e):
        self._dragging = False
        self._scaling = False

    # ---------------- 初次居中 ----------------
    def showEvent(self, e):
        super().showEvent(e)
        if self._first_show:
            self._first_show = False
            screen = QApplication.primaryScreen().availableGeometry()
            x = screen.x() + (screen.width() - self.width()) // 2
            y = screen.y() + (screen.height() - self.height()) // 2
            self.move(x, y)

    # ---------------- 快捷键 ----------------
    def keyPressEvent(self, e):
        if e.key() == Qt.Key_Escape:
            self.close()


if __name__ == "__main__":
    app = QApplication(sys.argv)
    w = Overlay()
    w.show()
    sys.exit(app.exec())
