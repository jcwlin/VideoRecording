# 相機錄影器 / Camera Recorder

一個使用PyQt5開發的專業相機錄影應用程式，支援Windows系統。  
A professional camera recording application developed with PyQt5, supporting Windows systems.

## 功能特色 / Features

- 🎥 即時相機預覽 / Real-time camera preview
- 📷 多相機支援 / Multi-camera support
- 🎬 高品質錄影 / High-quality recording
- 🌐 中英文雙語界面 / Bilingual interface (Chinese/English)
- ⚡ 記憶體優化 / Memory optimization
- 🛡️ 分段錯誤保護 / Segmentation fault protection

## 支援的錄影設定 / Supported Recording Settings

### 解析度選項 / Resolution Options
- 640x480 (VGA)
- 800x600 (SVGA)
- 1024x768 (XGA)
- 1280x720 (HD)
- 1920x1080 (Full HD)

### 幀率選項 / Frame Rate Options
- 15-60 FPS (可調整 / adjustable)

### 編碼格式 / Codec Formats
- MP4V (預設 / default)
- XVID
- MJPG

## 系統需求 / System Requirements

- **作業系統 / Operating System**: Windows 7/8/10/11
- **Python**: 3.7+ (開發環境 / development environment)
- **相機 / Camera**: USB相機或內建相機 / USB camera or built-in camera
- **記憶體 / Memory**: 至少 4GB RAM / At least 4GB RAM
- **硬碟 / Storage**: 足夠空間存放錄影檔案 / Sufficient space for video files

## 安裝與使用 / Installation and Usage

### 方法一：直接執行可執行檔 / Method 1: Direct Execution (推薦 / Recommended)

1. 下載 / Download `dist/CameraRecorder.exe`
2. 雙擊執行即可使用 / Double-click to run

### 方法二：從源碼運行 / Method 2: Run from Source Code

1. **安裝依賴 / Install Dependencies**
   ```bash
   pip install -r requirements.txt
   ```

2. **運行應用程式 / Run Application**
   ```bash
   python camera_recorder.py
   ```

## 打包為 Windows 可執行檔 / Building Windows Executable

### 快速打包 / Quick Build

1. **執行打包 / Execute Build**
   ```bash
   python build.py
   ```

2. **輸出位置 / Output Location**
   - 可執行檔 / Executable: `dist/CameraRecorder.exe`
   - 檔案大小 / File size: 約 150-250 MB / ~150-250 MB
   - 單一檔案，無需其他依賴 / Single file, no additional dependencies

## 使用說明 / Usage Instructions

1. **相機檢測 / Camera Detection** - 應用程式會自動檢測可用相機 / Application automatically detects available cameras
2. **錄影設定 / Recording Settings** - 選擇解析度、幀率、編碼格式 / Choose resolution, frame rate, codec format
3. **語言切換 / Language Switch** - 點擊菜單欄的「語言」選單 / Click "Language" in menu bar
4. **錄影檔案 / Video Files** - 自動保存為 MP4 格式 / Automatically saved as MP4 format

## 常見問題 / Common Issues

### Q: 錄影檔案創建失敗？/ Failed to create video file?
A: 應用程式會自動嘗試多種編碼器，確保輸出目錄有寫入權限 / Application automatically tries multiple codecs, ensure output directory has write permissions

### Q: 錄影檔案長度為0或無法播放？/ Video file length is 0 or cannot be played?
A: 確保相機預覽正常顯示，檢查相機是否被其他程式佔用 / Ensure camera preview displays normally, check if camera is occupied by other programs

### Q: 關閉應用程式時出現錯誤訊息？/ Error message when closing application?
A: 確保先停止預覽再關閉應用程式 / Make sure to stop preview before closing application

### Q: 使用2-3次後電腦變慢？/ Computer slows down after 2-3 uses?
A: 已優化記憶體使用，不使用時請停止預覽以釋放資源 / Memory usage has been optimized, stop preview when not in use to release resources

### Q: 語言切換時出現分段錯誤？/ Segmentation fault during language switch?
A: 此問題已透過改進的執行緒管理和資源清理機制解決 / This issue has been resolved with improved thread management and resource cleanup

## 技術架構 / Technical Architecture

- **GUI框架 / GUI Framework**: PyQt5
- **影像處理 / Image Processing**: OpenCV
- **數值計算 / Numerical Computing**: NumPy
- **執行緒處理 / Threading**: QThread
- **打包工具 / Packaging Tool**: PyInstaller

## 項目結構 / Project Structure

```
windows-recorder/
├── camera_recorder.py      # 主程式 / Main application
├── languages.py           # 語言包 / Language pack
├── requirements.txt       # 依賴清單 / Dependencies
├── camera_recorder.spec   # PyInstaller 配置 / PyInstaller configuration
├── build.py              # 打包腳本 / Build script
├── build.bat             # Windows 打包批次檔 / Windows build batch file
└── README.md             # 使用說明 / Documentation
```

## 版本歷史 / Version History

- **v1.8.0** - 修復語言切換時的 segmentation fault 問題 / Fixed segmentation fault during language switching
- **v1.7.0** - 記憶體優化，CI/CD 配置 / Memory optimization, CI/CD configuration
- **v1.6.1** - 修復英文界面按鈕文字擠在一起 / Fixed English interface button text overlapping
- **v1.6.0** - 添加結束按鈕，支援雙語控制面板 / Added exit button, bilingual control panel support
- **v1.5.0** - 修復錄影速度異常和關閉錯誤 / Fixed recording speed issues and closing errors
- **v1.4.0** - 修復錄影檔案長度為0問題 / Fixed zero-length video files
- **v1.3.0** - 多語言支援 / Multi-language support
- **v1.2.0** - 修復錄影檔案創建失敗 / Fixed video file creation failure
- **v1.1.0** - 多相機支援 / Multi-camera support
- **v1.0.0** - 初始版本 / Initial release

## 開發者 / Developer

**Dr. Jerry Chun-Wei Lin**

專精於電腦視覺、機器學習和多媒體應用程式開發。本相機錄影器應用程式展現了在 PyQt5 GUI 開發、OpenCV 整合和跨平台軟體部署方面的專業技能。

Specialized in computer vision, machine learning, and multimedia applications. This camera recorder application demonstrates expertise in PyQt5 GUI development, OpenCV integration, and cross-platform software deployment.

## 授權 / License

本項目採用 MIT 授權條款 / This project is licensed under the MIT License

## 致謝 / Acknowledgments

- PyQt5 提供強大的 GUI 框架 / PyQt5 for the robust GUI framework
- OpenCV 提供全面的電腦視覺功能 / OpenCV for comprehensive computer vision capabilities
- PyInstaller 實現無縫可執行檔打包 / PyInstaller for seamless executable packaging
- 開源社群持續的支持和改進 / The open-source community for continuous support and improvements