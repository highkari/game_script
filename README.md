# 🤖 MMORPG 游戏脚本框架 / MMORPG Game Bot Framework

> ⚡ 这是一个无需访问游戏内存的 MMORPG 游戏脚本框架，可以帮助你快速开发自己的自动化脚本。  
> ⚡ This is an MMORPG game bot framework that **does not require memory reading** and helps you quickly build your own automation scripts.

## 🚀 快速开始 / Quick Start

### 📦 安装依赖 / Install Dependencies
#### python >= 10
```bash
pip install -r requirements.txt

🧠 安装 Paddle OCR / Install Paddle OCR
pip install paddlepaddle-gpu==3.0.0 -i https://www.paddlepaddle.org.cn/packages/stable/cu118/
pip install "paddleocr[all]"
```
### 🪟 自行编译 winhelper.pyd 模块（可选） / Winhelper Module (optional)
cmake, vscode 2022 required
```bash
cd winhelp
mkdir build
cd build
cmake .. -G "Visual Studio 17 2022"  
cmake --build . --config Release
```

## 🖼️ 演示动画 / Demo

![演示动画](./demo-video.gif)


## 一些提示 / Risk notice

一些游戏会禁止使用windows消息机制去控制键盘鼠标, 无法使用后台控制(BindHwnd(hwnd,True)),参数需设置为False  
Some games are protected by AC and will be banned if you try to use mouse/keyboard background messages.
## 📄 License

本项目基于 MIT License 开源
This project is licensed under the MIT License.

> ⚡ 本项目中的所有示例游戏及相关脚本仅供 学习与技术交流使用，
>     禁止用于任何商业用途或违反相关法律法规的行为。
>     因使用本项目所产生的一切后果由使用者自行承担，项目作者不承担任何责任。  
> All sample games and scripts in this project are provided for learning and technical exchange purposes only.
> Commercial use or any activities in violation of applicable laws and regulations are strictly prohibited.
> The author assumes no responsibility for any consequences resulting from the use of this project.

## ⭐ Star 项目 / Support the Project

如果这个项目对你有帮助，请点一个 ⭐Star 支持！  
If you find this project useful, please consider giving it a ⭐ star on GitHub!
