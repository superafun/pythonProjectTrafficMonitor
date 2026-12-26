"""
TrafficMonitor 简洁版。

只做两件事：
  1. 悬浮窗显示当前整机上传/下载速度；
  2. 系统托盘提供显示/隐藏与退出。
"""
import sys
from pathlib import Path

import psutil
from PySide6.QtCore import QThread, Signal, Qt
from PySide6.QtGui import QAction, QIcon, QMouseEvent
from PySide6.QtWidgets import (QApplication, QMainWindow, QLabel,
                               QSystemTrayIcon, QMenu, QVBoxLayout, QWidget)


def resource_path(name: str) -> str:
    """返回资源文件路径：打包运行时取解包目录，源码运行时取脚本所在目录。"""
    base_dir = getattr(sys, "_MEIPASS", Path(__file__).resolve().parent)
    return str(Path(base_dir) / name)


class NetSpeedThread(QThread):
    """网速监控线程：每秒采样一次整机累计字节数，算出上下行速度并发出信号。"""

    speed_updated = Signal(float, float)  # 参数为上传和下载速度（字节/秒）

    def __init__(self):
        super().__init__()
        self.running = True
        io = psutil.net_io_counters()
        self._sent = io.bytes_sent
        self._recv = io.bytes_recv

    def run(self):
        while self.running:
            QThread.sleep(1)
            io = psutil.net_io_counters()
            sent, recv = io.bytes_sent, io.bytes_recv
            upload_speed = sent - self._sent
            download_speed = recv - self._recv
            self._sent, self._recv = sent, recv
            # 累计值回退（网卡集合变化）时钳制为 0，避免界面出现负速度
            self.speed_updated.emit(max(upload_speed, 0),
                                    max(download_speed, 0))

    def stop(self):
        self.running = False
        self.wait()


class FloatingSpeedWindow(QMainWindow):
    """主悬浮窗口：显示实时网速，支持拖拽。"""

    def __init__(self):
        super().__init__()
        self.drag_position = None
        self.init_ui()

    def init_ui(self):
        self.setWindowFlags(Qt.WindowType.FramelessWindowHint |
                            Qt.WindowType.WindowStaysOnTopHint |
                            Qt.WindowType.Tool |
                            Qt.WindowType.NoDropShadowWindowHint)
        self.setAttribute(Qt.WidgetAttribute.WA_TranslucentBackground)
        self.setWindowOpacity(0.5)
        self.setFixedSize(50, 26)

        central_widget = QWidget()
        self.setCentralWidget(central_widget)
        layout = QVBoxLayout(central_widget)
        layout.setContentsMargins(0, 0, 0, 0)

        self.speed_label = QLabel("-- KB/s\n-- KB/s")
        self.speed_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.speed_label.setStyleSheet("""
            QLabel {
                background-color: black;
                color: white;
                padding: 1px;
                font-family: "Microsoft YaHei";
                font-size: 7pt;
            }
        """)
        layout.addWidget(self.speed_label)

        self.move(50, 50)

    def update_speed_display(self, upload, download):
        """更新网速显示。"""
        self.speed_label.setText(
            f"{self.format_speed(upload)}\n{self.format_speed(download)}")

    def format_speed(self, bytes_per_sec):
        """将速度值转换为易读的单位（KB/s, MB/s, GB/s）。"""
        if bytes_per_sec < 1048576:  # 1024 * 1024
            return f"{bytes_per_sec / 1024:.1f} KB/s"
        elif bytes_per_sec < 1073741824:  # 1024 * 1024 * 1024
            return f"{bytes_per_sec / 1048576:.1f} MB/s"
        else:
            return f"{bytes_per_sec / 1073741824:.1f} GB/s"

    def mousePressEvent(self, event: QMouseEvent):
        if event.button() == Qt.MouseButton.LeftButton:
            self.drag_position = (event.globalPosition().toPoint()
                                  - self.frameGeometry().topLeft())
            event.accept()

    def mouseMoveEvent(self, event: QMouseEvent):
        if event.buttons() == Qt.MouseButton.LeftButton and self.drag_position:
            self.move(event.globalPosition().toPoint() - self.drag_position)
            event.accept()

    def mouseReleaseEvent(self, event: QMouseEvent):
        if event.button() == Qt.MouseButton.LeftButton:
            self.drag_position = None
            event.accept()


class SystemTrayManager:
    """系统托盘管理器：图标、显示/隐藏与退出菜单。"""

    def __init__(self, main_window, app):
        self.main_window = main_window
        self.app = app

        self.tray_icon = QSystemTrayIcon()
        self.tray_icon.setIcon(QIcon(resource_path("icon.ico")))

        # 菜单必须挂父对象：setContextMenu 不接管所有权，无父对象的 QMenu
        # 会随 Python 引用回收被销毁，令托盘内部留下悬空指针
        tray_menu = QMenu(self.main_window)

        show_action = QAction("显示/隐藏", self.main_window)
        show_action.triggered.connect(self.toggle_window)

        quit_action = QAction("退出", self.main_window)
        quit_action.triggered.connect(self.quit_application)

        tray_menu.addAction(show_action)
        tray_menu.addAction(quit_action)

        self.tray_icon.setContextMenu(tray_menu)
        self.tray_icon.activated.connect(self.on_tray_icon_activated)
        self.tray_icon.show()

    def toggle_window(self):
        """切换主窗口显示状态。"""
        if self.main_window.isVisible():
            self.main_window.hide()
        else:
            self.main_window.show()
            self.main_window.raise_()

    def on_tray_icon_activated(self, reason):
        """处理托盘图标激活事件（双击）。"""
        if reason == QSystemTrayIcon.ActivationReason.DoubleClick:
            self.toggle_window()

    def quit_application(self):
        """退出应用程序。"""
        self.main_window.close()
        self.app.quit()


def main():
    app = QApplication(sys.argv)
    app.setQuitOnLastWindowClosed(False)

    main_window = FloatingSpeedWindow()
    main_window.show()
    # 必须用变量持有管理器：QSystemTrayIcon 无父对象，所有权在 Python 侧，
    # 若实例被回收，托盘图标会随之销毁，表现为看不到托盘图标
    tray_manager = SystemTrayManager(main_window, app)

    net_speed_thread = NetSpeedThread()
    net_speed_thread.speed_updated.connect(main_window.update_speed_display)
    net_speed_thread.start()

    app.aboutToQuit.connect(net_speed_thread.stop)

    sys.exit(app.exec())


if __name__ == "__main__":
    main()
