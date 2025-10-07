#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
打包腳本 - 將相機錄影應用程式打包為Windows可執行檔
"""

import os
import sys
import subprocess
import shutil
from pathlib import Path

def install_requirements():
    """安裝依賴套件"""
    print("正在安裝依賴套件...")
    try:
        subprocess.check_call([sys.executable, "-m", "pip", "install", "-r", "requirements.txt"])
        print("依賴套件安裝完成")
    except subprocess.CalledProcessError as e:
        print(f"依賴套件安裝失敗: {e}")
        return False
    return True

def install_pyinstaller():
    """安裝PyInstaller"""
    print("正在安裝PyInstaller...")
    try:
        subprocess.check_call([sys.executable, "-m", "pip", "install", "pyinstaller"])
        print("PyInstaller安裝完成")
    except subprocess.CalledProcessError as e:
        print(f"PyInstaller安裝失敗: {e}")
        return False
    return True

def clean_build_dirs():
    """清理建置目錄"""
    print("清理建置目錄...")
    dirs_to_clean = ['build', 'dist', '__pycache__']
    for dir_name in dirs_to_clean:
        if os.path.exists(dir_name):
            shutil.rmtree(dir_name)
            print(f"已刪除 {dir_name} 目錄")

def build_executable():
    """建置可執行檔"""
    print("開始建置可執行檔...")
    try:
        # 使用spec文件建置
        cmd = [sys.executable, "-m", "PyInstaller", "--clean", "camera_recorder.spec"]
        subprocess.check_call(cmd)
        print("可執行檔建置完成")
        return True
    except subprocess.CalledProcessError as e:
        print(f"可執行檔建置失敗: {e}")
        return False

def create_installer_info():
    """創建安裝資訊文件"""
    info_content = """相機錄影器 v1.0
==================

這是一個使用PyQt5開發的相機錄影應用程式。

功能特色：
- 即時相機預覽
- 高品質影片錄製
- 多種解析度選擇 (640x480 到 1920x1080)
- 可調整幀率 (15-60 FPS)
- 多種編碼格式支援 (mp4v, XVID, MJPG)
- 自訂輸出目錄
- 錄影時間顯示
- 直觀的用戶界面

系統需求：
- Windows 7/8/10/11
- 相機設備
- 足夠的硬碟空間

使用方法：
1. 執行 CameraRecorder.exe
2. 選擇相機設備
3. 調整錄影設定
4. 點擊"開始預覽"查看相機畫面
5. 點擊"開始錄影"開始錄製
6. 點擊"停止錄影"結束錄製

注意事項：
- 首次使用時請確保相機權限已開啟
- 錄影檔案會自動保存到指定目錄
- 建議使用SSD硬碟以獲得更好的錄影效能

開發者：CameraRecorder Team
版本：1.0
更新日期：2024
"""
    
    with open("dist/README.txt", "w", encoding="utf-8") as f:
        f.write(info_content)
    print("已創建README.txt")

def main():
    """主函數"""
    print("相機錄影器 - Windows可執行檔打包工具")
    print("=" * 50)
    
    # 檢查必要文件
    required_files = ['camera_recorder.py', 'requirements.txt', 'camera_recorder.spec']
    for file in required_files:
        if not os.path.exists(file):
            print(f"錯誤：找不到必要文件 {file}")
            return False
    
    # 安裝依賴
    if not install_requirements():
        return False
    
    if not install_pyinstaller():
        return False
    
    # 清理建置目錄
    clean_build_dirs()
    
    # 建置可執行檔
    if not build_executable():
        return False
    
    # 創建安裝資訊
    create_installer_info()
    
    print("\n" + "=" * 50)
    print("打包完成！")
    print(f"可執行檔位置: {os.path.abspath('dist/CameraRecorder.exe')}")
    print("您可以將dist目錄中的文件分發給其他Windows用戶")
    print("=" * 50)
    
    return True

if __name__ == "__main__":
    success = main()
    if not success:
        sys.exit(1)

