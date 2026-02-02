@echo off
chcp 65001 >nul
echo ========================================
echo   A股智能分析系统 - 启动脚本
echo ========================================
echo.

REM 检查Python
python --version >nul 2>&1
if errorlevel 1 (
    echo [错误] 未找到Python，请先安装Python 3.8+
    pause
    exit /b 1
)

echo 选择启动方式:
echo   1. React前端 + FastAPI后端 (推荐)
echo   2. Streamlit界面 (简单)
echo   3. 命令行界面
echo   4. 仅启动后端API
echo   5. 安装依赖
echo.
set /p choice=请输入选择 (1-5):

if "%choice%"=="1" (
    echo.
    echo [启动] React前端 + FastAPI后端
    echo.
    echo 正在启动后端API (端口8000)...
    start cmd /k "cd /d %~dp0backend && python api_server.py"

    echo 等待后端启动...
    timeout /t 3 /nobreak >nul

    echo 正在启动前端 (端口5173)...
    cd /d %~dp0frontend
    if not exist node_modules (
        echo 首次运行，安装前端依赖...
        npm install
    )
    npm run dev

) else if "%choice%"=="2" (
    echo.
    echo [启动] Streamlit界面
    streamlit run %~dp0web_app.py

) else if "%choice%"=="3" (
    echo.
    echo [启动] 命令行界面
    python %~dp0main.py

) else if "%choice%"=="4" (
    echo.
    echo [启动] 后端API
    echo 访问: http://localhost:8000/docs
    cd /d %~dp0backend
    python api_server.py

) else if "%choice%"=="5" (
    echo.
    echo [安装] Python依赖
    pip install -r %~dp0requirements.txt -i https://pypi.tuna.tsinghua.edu.cn/simple

    echo.
    echo [安装] 前端依赖
    cd /d %~dp0frontend
    npm install

    echo.
    echo 依赖安装完成！
)

pause
