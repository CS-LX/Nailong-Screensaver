# 奶龙屏保 · Nailong Screensaver

[![CI](https://github.com/CS-LX/Nailong-Screensaver/actions/workflows/ci.yml/badge.svg)](https://github.com/CS-LX/Nailong-Screensaver/actions/workflows/ci.yml)
[![Release](https://img.shields.io/github/v/release/CS-LX/Nailong-Screensaver)](https://github.com/CS-LX/Nailong-Screensaver/releases/latest)

奶龙站在世界原点，镜头绕着它旋转。每隔 5.6 秒，视口就在同一机位渐变到下一个渲染通道。12 个通道循环一次约 67 秒，镜头按独立节奏环绕和俯仰。

![棚拍渲染、线框、视图法线与全息扫描](Preview.png)

## 在 Windows 上运行

从 [最新 Release](https://github.com/CS-LX/Nailong-Screensaver/releases/latest) 下载 `Nailong.exe`，双击全屏播放。无需安装 Python 或 Blender。需要 Windows 10 或 11 x64，以及支持 OpenGL 3.3 和 8 位模板缓冲的显卡。

| 按键 | 功能 |
| --- | --- |
| Esc | 退出 |
| 空格 | 切换到下一通道 |
| H | 隐藏或显示视口图标、通道名和 XYZ 导航球 |

要用作 Windows 屏保，可下载 `Nailong.scr`。两个文件的程序内容一致，选择其中一个即可。程序支持全屏屏保模式，系统设置中的小预览窗口不播放动画。视口工具图标仅作展示。

## 渲染通道

线框 → 白模 → 材质预览 → 棚拍渲染 → 视图法线 → 线性深度 → Stencil 遮罩 → 环境遮蔽 → UV 棋盘 → 世界坐标 → 虹彩金属 → 全息扫描。

默认从棚拍渲染开始。Python 调用 pygame-ce 和 ModernGL 创建实时 3D 视口。线框由三角形重心坐标生成，遮罩使用 OpenGL 模板缓冲。环境遮蔽和主光阴影由静态网格预先烘焙。

## 从源码运行

在 Windows 上使用 Python 3.12。以下命令在项目根目录执行。

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe Nailong.py
```

- `--clean` 启动时隐藏视口界面。
- `--test --size 2560x1440` 在隐藏窗口中遍历 12 个通道并模拟 Esc 退出。
- `--frames shots` 导出各通道和环绕视角的截图。

## 构建与 CI

```powershell
.\.venv\Scripts\python.exe -m pip install pyinstaller==6.22.3
.\.venv\Scripts\python.exe -m PyInstaller --windowed --onefile --add-data "assets:assets" --icon nailong.ico --exclude-module numpy --hidden-import glcontext.wgl Nailong.py
Copy-Item -LiteralPath .\dist\Nailong.exe -Destination .\dist\Nailong.scr
```

推送到 main 或提交 PR 时，GitHub Actions 会在 Linux 上使用 Mesa 软件渲染，检查 12 个通道、模板遮罩及退出逻辑。Windows 任务检查网格和贴图，打包并上传 EXE、SCR 构建产物。

## 模型与贴图

静态网格及颜色、法线贴图取自 nailong_by_bingloe 模型包。运行时使用 18,007 个顶点和 36,001 个三角面。仓库仅包含运行所需的转换后网格和贴图，未包含原始 Blender 工程。模型与贴图的权利归原权利人所有。
