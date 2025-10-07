@echo off
chcp 65001 >nul
echo ========================================
echo 相機錄影器 - Windows 打包工具
echo ========================================
echo.

REM 檢查 Python 是否安裝
python --version >nul 2>&1
if errorlevel 1 (
    echo [錯誤] 未找到 Python，請先安裝 Python 3.8 或更高版本
    pause
    exit /b 1
)

echo [1/5] 檢查 Python 版本...
python --version

echo.
echo [2/5] 安裝依賴套件...
pip install -r requirements.txt
if errorlevel 1 (
    echo [錯誤] 依賴套件安裝失敗
    pause
    exit /b 1
)

echo.
echo [3/5] 清理舊的打包文件...
if exist build rmdir /s /q build
if exist dist rmdir /s /q dist
if exist __pycache__ rmdir /s /q __pycache__

echo.
echo [4/5] 開始打包...
python -m PyInstaller --clean camera_recorder.spec
if errorlevel 1 (
    echo [錯誤] 打包失敗
    pause
    exit /b 1
)

echo.
echo [5/5] 創建說明文件...
python build.py >nul 2>&1

echo.
echo ========================================
echo 打包完成！
echo ========================================
echo.
echo 可執行檔位置: dist\CameraRecorder.exe
echo.
echo 您可以執行以下命令測試：
echo   cd dist
echo   CameraRecorder.exe
echo.
pause

