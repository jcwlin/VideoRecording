#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
多語言支援模組
支援中文繁體和英文
"""

# 中文繁體語言包
LANG_ZH_TW = {
    # 應用程式標題
    'app_title': '相機錄影器',
    'app_version': '1.0',
    
    # 控制面板
    'camera_label': '相機:',
    'resolution_label': '解析度:',
    'fps_label': '幀率:',
    'codec_label': '編碼:',
    'refresh_cameras': '重新檢測相機',
    'select_output_dir': '選擇輸出目錄',
    
    # 相機資訊
    'camera_info': '相機資訊',
    'no_camera_detected': '未檢測到可用相機',
    'please_select_camera': '請選擇相機',
    'camera_detected': '檢測到 {} 台相機',
    'camera_connected': '已連接 {}',
    'preview_active': '預覽中 - {}',
    'recording_active': '錄影中 - {}: {}',
    'recording_time': '錄影時間: {}:{}',
    
    # 按鈕文字
    'start_preview': '開始預覽',
    'stop_preview': '停止預覽',
    'start_recording': '開始錄影',
    'stop_recording': '停止錄影',
    'preview_stopped': '預覽已停止',
    
    # 狀態訊息
    'ready': '就緒',
    'previewing': '預覽中...',
    'recording': '錄影中',
    'recording_stopped': '錄影已停止',
    'output_directory': '輸出目錄: {}',
    
    # 解析度選項
    'resolution_640x480': '640x480',
    'resolution_800x600': '800x600',
    'resolution_1024x768': '1024x768',
    'resolution_1280x720': '1280x720',
    'resolution_1920x1080': '1920x1080',
    
    # 編碼選項
    'codec_mp4v': 'mp4v',
    'codec_xvid': 'XVID',
    'codec_mjpg': 'MJPG',
    
    # 預覽區域
    'preview_placeholder': '相機預覽\n點擊\'開始預覽\'以查看畫面',
    
    # 檔案命名
    'video_filename': '錄影_{}_{}.mp4',
    
    # 錯誤訊息
    'camera_setup_failed': '相機設置失敗',
    'camera_error': '相機設置錯誤: {}',
    'no_camera_available': '沒有可用相機',
    'invalid_camera': '請選擇有效的相機',
    'recording_start_failed': '開始錄影失敗: {}',
    'camera_connection_failed': '相機 {} 設置失敗',
    'unable_read_frame': '無法讀取相機畫面',
    'cannot_create_video': '無法創建影片檔案，請檢查目錄權限和磁碟空間',
    
    # 警告訊息
    'warning_detect_camera': '請先檢測可用的相機',
    'warning_select_camera': '請選擇一台相機',
    
    # 對話框
    'recording_completed': '錄影完成',
    'recording_saved': '影片已保存到:\n{}',
    'error_occurred': '錯誤',
    'warning': '警告',
    
    # 語言選單
    'language': '語言',
    'chinese_traditional': '繁體中文',
    'english': 'English',
    
    # 按鈕
    'exit': '結束',
    
    # 調試訊息
    'debug_language_changed': '語言切換成功',
    'debug_camera_info_updated': '相機資訊顯示已更新',
    'debug_camera_display_updated': '相機顯示文字已更新',
    'debug_no_cameras_to_update': '無相機需要更新',
}

# 英文語言包
LANG_EN = {
    # 應用程式標題
    'app_title': 'Camera Recorder',
    'app_version': '1.0',
    
    # 控制面板
    'camera_label': 'Camera:',
    'resolution_label': 'Resolution:',
    'fps_label': 'Frame Rate:',
    'codec_label': 'Codec:',
    'refresh_cameras': 'Refresh Cameras',
    'select_output_dir': 'Select Output Directory',
    
    # 相機資訊
    'camera_info': 'Camera Info',
    'no_camera_detected': 'No cameras detected',
    'please_select_camera': 'Please select camera',
    'camera_detected': '{} cameras detected',
    'camera_connected': 'Connected to {}',
    'preview_active': 'Previewing - {}',
    'recording_active': 'Recording - {}: {}',
    'recording_time': 'Recording Time: {}:{}',
    
    # 按鈕文字
    'start_preview': 'Start Preview',
    'stop_preview': 'Stop Preview',
    'start_recording': 'Start Recording',
    'stop_recording': 'Stop Recording',
    'preview_stopped': 'Preview Stopped',
    
    # 狀態訊息
    'ready': 'Ready',
    'previewing': 'Previewing...',
    'recording': 'Recording',
    'recording_stopped': 'Recording Stopped',
    'output_directory': 'Output Directory: {}',
    
    # 解析度選項
    'resolution_640x480': '640x480',
    'resolution_800x600': '800x600',
    'resolution_1024x768': '1024x768',
    'resolution_1280x720': '1280x720',
    'resolution_1920x1080': '1920x1080',
    
    # 編碼選項
    'codec_mp4v': 'mp4v',
    'codec_xvid': 'XVID',
    'codec_mjpg': 'MJPG',
    
    # 預覽區域
    'preview_placeholder': 'Camera Preview\nClick \'Start Preview\' to view',
    
    # 檔案命名
    'video_filename': 'Recording_{}_{}.mp4',
    
    # 錯誤訊息
    'camera_setup_failed': 'Camera setup failed',
    'camera_error': 'Camera setup error: {}',
    'no_camera_available': 'No camera available',
    'invalid_camera': 'Please select a valid camera',
    'recording_start_failed': 'Recording start failed: {}',
    'camera_connection_failed': 'Camera {} setup failed',
    'unable_read_frame': 'Unable to read camera frame',
    'cannot_create_video': 'Cannot create video file, please check directory permissions and disk space',
    
    # 警告訊息
    'warning_detect_camera': 'Please detect available cameras first',
    'warning_select_camera': 'Please select a camera',
    
    # 對話框
    'recording_completed': 'Recording Completed',
    'recording_saved': 'Video saved to:\n{}',
    'error_occurred': 'Error',
    'warning': 'Warning',
    
    # 語言選單
    'language': 'Language',
    'chinese_traditional': '繁體中文',
    'english': 'English',
    
    # 按鈕
    'exit': 'Exit',
    
    # 調試訊息
    'debug_language_changed': 'Language changed successfully',
    'debug_camera_info_updated': 'Camera info display updated',
    'debug_camera_display_updated': 'Camera display text updated',
    'debug_no_cameras_to_update': 'No cameras to update',
}

# 語言管理器
class LanguageManager:
    def __init__(self):
        self.current_lang = 'zh_tw'
        self.languages = {
            'zh_tw': LANG_ZH_TW,
            'en': LANG_EN
        }
    
    def get_text(self, key, *args):
        """獲取翻譯文字"""
        try:
            text = self.languages[self.current_lang].get(key, key)
            if args:
                return text.format(*args)
            return text
        except Exception:
            return key
    
    def set_language(self, lang_code):
        """設置語言"""
        if lang_code in self.languages:
            self.current_lang = lang_code
            return True
        return False
    
    def get_available_languages(self):
        """獲取可用語言列表"""
        return [
            ('zh_tw', self.get_text('chinese_traditional')),
            ('en', self.get_text('english'))
        ]

# 全局語言管理器實例
lang_manager = LanguageManager()
