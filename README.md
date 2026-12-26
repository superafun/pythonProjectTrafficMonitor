# TrafficMonitor 网速悬浮窗

一个小巧到几乎感觉不到存在的 Windows 实时网速悬浮窗：50×26 像素、半透明、始终置顶，每秒刷新当前整机的上传和下载速度。不占任务栏、不挡视线，启动后就可以忘掉它的存在。

![TrafficMonitor 网速悬浮窗界面](screenshot.png)

> 为便于查看，图中悬浮窗按实际大小的 8 倍展示；上行为上传速度，下行为下载速度。

## 功能特点

- **实时网速**：每秒刷新一次整机上行、下行速度，自动按 KB/s、MB/s、GB/s 换算显示
- **小巧置顶**：无边框半透明黑底白字悬浮窗，始终显示在最前，按住左键即可拖到任意位置
- **托盘控制**：系统托盘常驻图标，双击切换悬浮窗显示/隐藏，右键菜单支持显示/隐藏与退出
- **纯净无打扰**：只做显示网速这一件事，不联网、不弹窗、不占任务栏，不记录流量历史，不生成日志或配置文件
- **轻量依赖**：仅依赖 PySide6 和 psutil，主程序为单个 Python 文件

## 使用说明

- 悬浮窗显示两行数字：上行为上传速度，下行为下载速度
- 按住悬浮窗左键可拖动位置
- 双击托盘图标，或在托盘右键菜单中选择“显示/隐藏”，切换悬浮窗显示状态
- 在托盘右键菜单中选择“退出”即可关闭程序

## 下载使用

不想折腾 Python 环境？直接下载现成的可执行程序：

1. 打开 [Releases](https://github.com/superafun/pythonProjectTrafficMonitor/releases/latest) 页面，下载 Assets 中的 Windows 压缩包（`TrafficMonitor_v1.0.0_win64.zip`）
2. 解压后双击 `TrafficMonitorQt.exe` 即可运行，无需安装 Python 或其他依赖
3. 首次运行如果出现 Windows SmartScreen 提示，点击“更多信息”，再选择“仍要运行”即可

## 从源码运行

### 环境要求

- Windows 10 / 11
- Python 3.12（开发与验证环境：Python 3.12.10）

### 1. 克隆仓库

```bat
git clone https://github.com/superafun/pythonProjectTrafficMonitor.git
cd pythonProjectTrafficMonitor
```

### 2. 创建虚拟环境并安装依赖

```bat
python -m venv .venv
.venv\Scripts\python.exe -m pip install -r requirements.txt
```

### 3. 启动

双击 `TrafficMonitorQt.bat`，或在命令行执行：

```bat
.venv\Scripts\pythonw.exe TrafficMonitorQt.py
```

注意事项：

- 启动脚本固定从项目目录下的 `.venv` 查找 Python，依赖必须安装在该虚拟环境中
- 托盘图标 `icon.ico` 按脚本所在目录定位，从任意工作目录启动都能正确加载
- Windows 11 若看不到托盘图标，可能被收进了任务栏右下角的 `^` 溢出区，手动拖出即可常显

## 项目结构

| 文件 | 说明 |
| --- | --- |
| `TrafficMonitorQt.py` | 主程序：悬浮窗网速显示与系统托盘 |
| `TrafficMonitorQt.bat` | 启动脚本：用项目虚拟环境中的 pythonw 静默启动主程序 |
| `icon.ico` | 系统托盘图标 |
| `requirements.txt` | 依赖清单（PySide6、psutil） |
| `screenshot.png` | README 界面截图 |
| `LICENSE` | MIT 开源许可证 |

## 技术栈

- Python 3.12
- PySide6 6.11.2
- psutil 7.2.2
- 打包工具：PyInstaller 6.22.3（仅发布 Windows 可执行程序时使用）

## 许可证

本项目基于 [MIT License](LICENSE) 开源。

## 参与贡献

欢迎提交 Issue 反馈问题或提出建议，也欢迎 Fork 后提交 Pull Request。如果这个小工具对你有帮助，欢迎点个 Star 支持一下。使用中遇到问题或有新想法，都可以在 Issues 里告诉我。