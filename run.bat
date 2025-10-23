@echo off

REM 激活虚拟环境
call .venv\Scripts\activate.bat

REM 启动 python 脚本
python MainRunner.py

REM 脚本执行完保持窗口
pause
