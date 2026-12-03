# Little Browser

一个使用 Python 和 PySide6 构建的轻量桌面浏览器，支持多标签页、网址导航、关键词搜索、前进/后退/刷新、Chrome/Edge 扩展，以及德语、中文和英语界面。

## 运行

需要安装 Python 3.10 或更高版本和 PySide6 6.10 或更高版本（包含 Qt WebEngine）。进入项目目录后执行：

```powershell
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe browser.py
```

输入网址即可浏览；输入普通关键词会使用 Google 搜索。快捷键：`Ctrl+L` 聚焦地址栏、`Ctrl+T` 新建标签页、`Ctrl+W` 关闭标签页。

界面语言默认根据系统语言自动选择：德语系统显示德语，中文系统显示中文，其他系统默认显示英语。也可以通过工具栏的“语言”菜单随时切换为英语、德语、中文或跟随系统；手动选择会保存并在下次启动时生效。

通过工具栏的“扩展”菜单，可安装、启用/停用或卸载 Chrome/Edge 扩展。支持 Manifest V3 扩展的解包文件夹或 ZIP 包；`.crx` 安装包和 Manifest V2 扩展不受 Qt WebEngine 支持。

## 打包 Windows EXE

```powershell
.\.venv\Scripts\python.exe -m PyInstaller --noconfirm --clean --onefile --windowed --name LittleBrowser browser.py
```

生成的单文件程序位于 `dist\LittleBrowser.exe`。
