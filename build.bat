@echo off
chcp 65001 >nul
echo ========================================
echo    PSQL 报表工具 - Windows 打包脚本
echo ========================================
echo.

REM 检查 Python 是否安装
python --version >nul 2>&1
if errorlevel 1 (
    echo [错误] 未找到 Python，请先安装 Python 3.8 或更高版本
    echo 下载地址: https://www.python.org/downloads/
    pause
    exit /b 1
)

echo [1/4] 检查 Python 环境...
python --version
echo.

echo [2/4] 安装/更新依赖...
pip install -r requirements.txt -i https://pypi.tuna.tsinghua.edu.cn/simple
if errorlevel 1 (
    echo [错误] 依赖安装失败，请检查网络连接
    pause
    exit /b 1
)
echo.

echo [3/4] 清理旧的打包文件...
if exist build rmdir /s /q build
if exist dist rmdir /s /q dist
echo 清理完成
echo.

echo [4/4] 开始打包...
pyinstaller build.spec --clean
if errorlevel 1 (
    echo [错误] 打包失败
    pause
    exit /b 1
)
echo.

echo ========================================
echo    打包完成！
echo ========================================
echo.
echo 可执行文件位置: dist\PSQL报表工具.exe
echo.
echo 如需在 Windows 7 上运行，请注意：
echo 1. 请使用 Python 3.8 或 3.9 进行打包（更高版本不支持 Win7）
echo 2. 确保目标 Windows 7 已安装 Visual C++ Redistributable
echo.
pause
