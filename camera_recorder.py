#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
相機錄影應用程式
使用PyQt5和OpenCV實現相機預覽和錄影功能
"""

import sys
import os
import cv2
import numpy as np
import gc  # 垃圾回收
from PyQt5.QtWidgets import (QApplication, QMainWindow, QWidget, QVBoxLayout, 
                             QHBoxLayout, QPushButton, QLabel, QComboBox, 
                             QSpinBox, QFileDialog, QMessageBox, QProgressBar,
                             QFrame, QSlider, QMenuBar, QAction)
from PyQt5.QtCore import Qt, QTimer, pyqtSignal, QThread, QMutex
from PyQt5.QtGui import QImage, QPixmap, QFont, QIcon, QFontMetrics
import time
from datetime import datetime
from languages import lang_manager


class VideoRecorderThread(QThread):
    """錄影執行緒"""
    frame_ready = pyqtSignal(np.ndarray)
    recording_finished = pyqtSignal(str)
    error_occurred = pyqtSignal(str)
    
    def __init__(self):
        super().__init__()
        self.cap = None
        self.writer = None
        self.recording = False
        self.running = False  # 控制執行緒運行
        self.output_path = ""
        self.frame_width = 640
        self.frame_height = 480
        self.fps = 30
        self.codec = 'mp4v'
        self.mutex = QMutex()
        self.frame_skip_counter = 0  # 幀跳過計數器
        self.preview_fps = 15  # 預覽幀率限制
        self.gc_counter = 0  # 垃圾回收計數器
        self.gc_interval = 100  # 每100幀執行一次垃圾回收
        
    def setup_camera(self, camera_index=0):
        """設置相機"""
        max_retries = 3
        retry_delay = 0.5
        
        for attempt in range(max_retries):
            try:
                print(f"Attempting to open camera {camera_index} (attempt {attempt + 1}/{max_retries})")
                
                # 如果已有相機打開，先釋放
                if self.cap:
                    self.cap.release()
                    import time
                    time.sleep(0.2)
                
                # 嘗試打開相機
                self.cap = cv2.VideoCapture(camera_index)
                
                # 設置相機緩衝區大小以減少記憶體使用
                self.cap.set(cv2.CAP_PROP_BUFFERSIZE, 1)
                
                if not self.cap.isOpened():
                    print(f"Camera {camera_index} failed to open on attempt {attempt + 1}")
                    if attempt < max_retries - 1:
                        import time
                        time.sleep(retry_delay)
                        continue
                    else:
                        raise Exception(f"Unable to open camera {camera_index} after {max_retries} attempts")
                
                # 測試讀取一幀
                ret, frame = self.cap.read()
                if not ret or frame is None:
                    print(f"Camera {camera_index} opened but cannot read frame")
                    self.cap.release()
                    if attempt < max_retries - 1:
                        import time
                        time.sleep(retry_delay)
                        continue
                    else:
                        raise Exception(f"Camera {camera_index} cannot read frames")
                
                # 設置相機解析度
                self.cap.set(cv2.CAP_PROP_FRAME_WIDTH, self.frame_width)
                self.cap.set(cv2.CAP_PROP_FRAME_HEIGHT, self.frame_height)
                self.cap.set(cv2.CAP_PROP_FPS, self.fps)
                
                print(f"Camera {camera_index} successfully initialized")
                return True
                
            except Exception as e:
                print(f"Error on attempt {attempt + 1}: {str(e)}")
                if attempt == max_retries - 1:
                    self.error_occurred.emit(f"Camera setup failed: {str(e)}")
                    return False
                import time
                time.sleep(retry_delay)
        
        return False
    
    def set_recording_params(self, width, height, fps, codec):
        """設置錄影參數"""
        self.frame_width = width
        self.frame_height = height
        self.fps = fps
        self.codec = codec
        
        # 更新相機解析度以匹配錄影參數
        if self.cap and self.cap.isOpened():
            self.cap.set(cv2.CAP_PROP_FRAME_WIDTH, width)
            self.cap.set(cv2.CAP_PROP_FRAME_HEIGHT, height)
            self.cap.set(cv2.CAP_PROP_FPS, fps)
            
            # 獲取實際設置的值
            actual_width = int(self.cap.get(cv2.CAP_PROP_FRAME_WIDTH))
            actual_height = int(self.cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
            actual_fps = self.cap.get(cv2.CAP_PROP_FPS)
            
            print(f"Requested: {width}x{height} @ {fps}fps")
            print(f"Actual: {actual_width}x{actual_height} @ {actual_fps}fps")
            
            # 使用實際的相機解析度
            self.frame_width = actual_width
            self.frame_height = actual_height
            if actual_fps > 0:
                self.fps = actual_fps
    
    def start_recording(self, output_path):
        """開始錄影"""
        try:
            self.output_path = output_path
            print(f"Starting recording to: {output_path}")
            print(f"Recording parameters: {self.frame_width}x{self.frame_height} @ {self.fps}fps, codec: {self.codec}")
            
            # 確保輸出目錄存在
            output_dir = os.path.dirname(output_path)
            if not os.path.exists(output_dir):
                os.makedirs(output_dir, exist_ok=True)
                print(f"Created output directory: {output_dir}")
            
            # 檢查檔案是否可寫入
            if os.path.exists(output_path):
                try:
                    os.remove(output_path)
                    print(f"Removed existing file: {output_path}")
                except Exception as e:
                    print(f"Failed to remove file: {e}")
            
            # 嘗試不同的編碼器
            codec_options = [self.codec, 'mp4v', 'XVID', 'MJPG', 'H264']
            self.writer = None
            
            for codec in codec_options:
                try:
                    fourcc = cv2.VideoWriter_fourcc(*codec)
                    self.writer = cv2.VideoWriter(output_path, fourcc, self.fps, 
                                                (self.frame_width, self.frame_height))
                    
                    if self.writer.isOpened():
                        print(f"Successfully using codec: {codec}")
                        print(f"VideoWriter status: isOpened={self.writer.isOpened()}")
                        break
                    else:
                        print(f"Codec {codec} cannot be opened")
                        if self.writer:
                            self.writer.release()
                            self.writer = None
                except Exception as e:
                    print(f"Codec {codec} failed: {e}")
                    if self.writer:
                        self.writer.release()
                        self.writer = None
            
            if not self.writer or not self.writer.isOpened():
                # 嘗試使用預設編碼器創建臨時檔案
                temp_path = output_path.replace('.mp4', '_temp.mp4')
                print(f"Trying to create temporary file: {temp_path}")
                fourcc = cv2.VideoWriter_fourcc(*'mp4v')
                self.writer = cv2.VideoWriter(temp_path, fourcc, self.fps, 
                                            (self.frame_width, self.frame_height))
                
                if not self.writer.isOpened():
                    raise Exception(lang_manager.get_text('cannot_create_video'))
                
                self.output_path = temp_path
                print(f"Using temporary file: {temp_path}")
            
            self.recording = True
            self.frame_count = 0  # 重置幀計數器
            self._resize_logged = False  # 重置日誌標記
            self._write_logged = False
            print("Recording state set to True")
            return True
            
        except Exception as e:
            error_msg = f"Recording start failed: {str(e)}"
            print(error_msg)
            self.error_occurred.emit(error_msg)
            return False
    
    def stop_recording(self):
        """停止錄影"""
        print("Stopping recording...")
        self.mutex.lock()
        self.recording = False
        self.mutex.unlock()
        
        # 等待一下確保最後的幀都寫入
        time.sleep(0.2)
        
        if self.writer:
            print(f"Releasing VideoWriter, file: {self.output_path}")
            if hasattr(self, 'frame_count'):
                print(f"Total frames written: {self.frame_count}")
            self.writer.release()
            self.writer = None
            print("VideoWriter released successfully")
        
        # 檢查檔案是否存在和大小
        if os.path.exists(self.output_path):
            file_size = os.path.getsize(self.output_path)
            print(f"Recording file size: {file_size} bytes")
            if file_size == 0:
                print("Warning: Recording file size is 0, recording may have failed")
        else:
            print("Warning: Recording file does not exist")
        
        # 如果使用了臨時檔案，嘗試重命名為最終檔案
        final_path = self.output_path
        if '_temp.mp4' in self.output_path:
            final_path = self.output_path.replace('_temp.mp4', '.mp4')
            try:
                if os.path.exists(final_path):
                    os.remove(final_path)
                os.rename(self.output_path, final_path)
                self.output_path = final_path
                print(f"Renamed file: {self.output_path} -> {final_path}")
            except Exception as e:
                print(f"Failed to rename file: {e}")
        
        print(f"Recording completed, final file: {self.output_path}")
        self.recording_finished.emit(self.output_path)
    
    def run(self):
        """主執行迴圈"""
        self.running = True
        print("Recording thread started")
        
        try:
            while self.running:
                # 檢查相機狀態
                if not self.cap or not self.cap.isOpened():
                    print("Camera not opened, exiting thread")
                    break
                
                # 嘗試讀取畫面
                try:
                    ret, frame = self.cap.read()
                    if not ret:
                        # 只在執行緒仍在運行時報告錯誤
                        if self.running:
                            print("Unable to read camera frame")
                            self.error_occurred.emit(lang_manager.get_text('unable_read_frame'))
                        break
                except Exception as e:
                    if self.running:
                        print(f"Error reading frame: {e}")
                    break
                
                # 限制預覽幀率以減少記憶體使用
                # 錄影時使用全幀率，預覽時降低幀率
                self.frame_skip_counter += 1
                preview_interval = max(1, int(self.fps / self.preview_fps))
                
                if self.frame_skip_counter >= preview_interval:
                    # 發送畫面到UI（降低解析度以減少記憶體）
                    preview_frame = cv2.resize(frame, (640, 480))
                    self.frame_ready.emit(preview_frame)
                    self.frame_skip_counter = 0
                
                # 如果正在錄影，寫入影片
                self.mutex.lock()
                recording_now = self.recording
                writer_available = self.writer is not None
                self.mutex.unlock()
                
                if recording_now and writer_available:
                    self.mutex.lock()
                    if self.writer:
                        # 確保畫面尺寸與VideoWriter一致
                        if frame.shape[1] != self.frame_width or frame.shape[0] != self.frame_height:
                            # 調整畫面大小
                            frame_resized = cv2.resize(frame, (self.frame_width, self.frame_height))
                            self.writer.write(frame_resized)
                            # 只在第一次調整時輸出日誌
                            if not hasattr(self, '_resize_logged'):
                                print(f"Resizing frames: {frame.shape} -> {frame_resized.shape}")
                                self._resize_logged = True
                        else:
                            self.writer.write(frame)
                            # 只在第一次寫入時輸出日誌
                            if not hasattr(self, '_write_logged'):
                                print(f"Writing frames to video file, size: {frame.shape}")
                                self._write_logged = True
                        
                        # 計數寫入的幀數
                        if hasattr(self, 'frame_count'):
                            self.frame_count += 1
                    self.mutex.unlock()
                
                # 定期執行垃圾回收以釋放記憶體
                self.gc_counter += 1
                if self.gc_counter >= self.gc_interval:
                    gc.collect()
                    self.gc_counter = 0
                
                # 不使用sleep控制幀率，讓相機以原生速度運行
                # 這樣可以避免影片速度異常
                # time.sleep(1.0 / self.fps)  # 移除這行
        
        except Exception as e:
            print(f"Error in recording thread: {e}")
            import traceback
            traceback.print_exc()
        
        print("Recording thread stopped")
        
        # 確保所有資源都被釋放
        try:
            if self.writer:
                self.writer.release()
                self.writer = None
        except:
            pass
        
        try:
            if self.cap:
                self.cap.release()
                self.cap = None
        except:
            pass
        
        # 執行最後的垃圾回收
        gc.collect()
    
    def cleanup(self):
        """清理資源"""
        print("Cleaning up recording thread...")
        
        # 設置停止標誌
        self.running = False
        
        # 等待一小段時間讓執行緒自然停止
        import time
        time.sleep(0.1)
        
        try:
            if hasattr(self, 'writer') and self.writer:
                print("Releasing video writer...")
                self.writer.release()
                self.writer = None
                print("Video writer released")
        except Exception as e:
            print(f"Error releasing writer: {e}")
        
        try:
            if hasattr(self, 'cap') and self.cap:
                print("Releasing camera...")
                self.cap.release()
                self.cap = None
                print("Camera released")
        except Exception as e:
            print(f"Error releasing camera: {e}")
        
        # 等待一小段時間確保資源完全釋放
        time.sleep(0.1)
        
        # 強制垃圾回收
        try:
            import gc
            gc.collect()
            print("Garbage collection completed")
        except Exception as e:
            print(f"Error during garbage collection: {e}")
        
        print("Recording thread cleanup completed")


class CameraRecorderApp(QMainWindow):
    """主應用程式類別"""
    
    def __init__(self):
        super().__init__()
        self.recorder_thread = None
        self.is_recording = False
        self.recording_start_time = None
        self.output_directory = os.path.expanduser("~/Videos")
        self.available_cameras = []
        
        self.init_ui()
        self.create_menu_bar()
        self.detect_available_cameras()
        self.setup_camera()
        
        # 添加定期記憶體清理計時器
        self.memory_cleanup_timer = QTimer()
        self.memory_cleanup_timer.timeout.connect(self.cleanup_memory)
        self.memory_cleanup_timer.start(30000)  # 每30秒清理一次
        
    def init_ui(self):
        """初始化用戶界面"""
        self.setWindowTitle(lang_manager.get_text('app_title'))
        self.setGeometry(100, 100, 1000, 700)
        
        # 創建中央widget
        central_widget = QWidget()
        self.setCentralWidget(central_widget)
        
        # 主布局
        main_layout = QVBoxLayout()
        central_widget.setLayout(main_layout)
        
        # 頂部控制面板
        self.create_control_panel(main_layout)
        
        # 相機預覽區域
        self.create_preview_area(main_layout)
        
        # 底部狀態欄
        self.create_status_bar(main_layout)
        
        # 設置樣式
        self.setStyleSheet("""
            QMainWindow {
                background-color: #f0f0f0;
            }
            QPushButton {
                background-color: #4CAF50;
                border: none;
                color: white;
                padding: 10px 15px;
                text-align: center;
                font-size: 14px;
                border-radius: 5px;
                min-width: 100px;
            }
            QPushButton:hover {
                background-color: #45a049;
            }
            QPushButton:pressed {
                background-color: #3d8b40;
            }
            QPushButton:disabled {
                background-color: #cccccc;
                color: #666666;
            }
            QLabel {
                color: #333333;
                font-size: 12px;
            }
            QComboBox, QSpinBox {
                padding: 5px;
                border: 1px solid #ddd;
                border-radius: 3px;
                background-color: white;
                color: #333;
            }
            QComboBox::drop-down {
                border: none;
                width: 20px;
            }
            QComboBox::down-arrow {
                image: none;
                border-left: 5px solid transparent;
                border-right: 5px solid transparent;
                border-top: 5px solid #666;
                margin-right: 5px;
            }
            QComboBox QAbstractItemView {
                background-color: white;
                color: #333;
                selection-background-color: #4CAF50;
                selection-color: white;
                border: 1px solid #ddd;
                outline: none;
            }
            QComboBox QAbstractItemView::item {
                padding: 5px;
                min-height: 25px;
            }
            QComboBox QAbstractItemView::item:selected {
                background-color: #4CAF50;
                color: white;
            }
            QComboBox QAbstractItemView::item:hover {
                background-color: #e8f5e9;
                color: #333;
            }
            QProgressBar {
                border: 1px solid #ddd;
                border-radius: 3px;
                text-align: center;
            }
            QProgressBar::chunk {
                background-color: #4CAF50;
                border-radius: 2px;
            }
        """)
    
    def auto_size_button(self, button, padding=30):
        """根據按鈕文字自動設定最小寬度，避免英文被擠壓或截斷"""
        metrics = QFontMetrics(button.font())
        try:
            text_width = metrics.horizontalAdvance(button.text())
        except AttributeError:
            # 舊版Qt的相容處理
            text_width = metrics.width(button.text())
        # 增加左右內邊距，確保留白
        button.setMinimumWidth(text_width + padding)
    
    def create_control_panel(self, parent_layout):
        """創建控制面板"""
        control_frame = QFrame()
        control_frame.setFrameStyle(QFrame.StyledPanel)
        control_frame.setMaximumHeight(120)
        
        layout = QHBoxLayout()
        control_frame.setLayout(layout)
        
        # 相機選擇
        self.camera_label = QLabel(lang_manager.get_text('camera_label'))
        layout.addWidget(self.camera_label)
        
        self.camera_combo = QComboBox()
        self.camera_combo.setMinimumWidth(250)
        self.camera_combo.currentIndexChanged.connect(self.on_camera_changed)
        layout.addWidget(self.camera_combo)
        
        # 重新檢測相機按鈕
        self.refresh_cameras_btn = QPushButton(lang_manager.get_text('refresh_cameras'))
        self.refresh_cameras_btn.clicked.connect(self.detect_available_cameras)
        self.refresh_cameras_btn.setMinimumWidth(180)
        layout.addWidget(self.refresh_cameras_btn)
        # 根據文字自動調整寬度（英文較長時不被截斷）
        self.auto_size_button(self.refresh_cameras_btn)
        
        # 解析度選擇
        self.resolution_label = QLabel(lang_manager.get_text('resolution_label'))
        layout.addWidget(self.resolution_label)
        
        self.resolution_combo = QComboBox()
        self.resolution_combo.setMinimumWidth(120)
        self.resolution_combo.addItems([
            "640x480",
            "800x600",
            "1024x768",
            "1280x720",
            "1920x1080"
        ])
        self.resolution_combo.setCurrentText("1280x720")
        layout.addWidget(self.resolution_combo)
        
        # FPS選擇
        self.fps_label = QLabel(lang_manager.get_text('fps_label'))
        layout.addWidget(self.fps_label)
        
        self.fps_spinbox = QSpinBox()
        self.fps_spinbox.setRange(15, 60)
        self.fps_spinbox.setValue(30)
        layout.addWidget(self.fps_spinbox)
        
        # 編碼格式
        self.codec_label = QLabel(lang_manager.get_text('codec_label'))
        layout.addWidget(self.codec_label)
        
        self.codec_combo = QComboBox()
        self.codec_combo.setMinimumWidth(100)
        self.codec_combo.addItems(["mp4v", "XVID", "MJPG"])
        layout.addWidget(self.codec_combo)
        
        # 輸出目錄
        self.output_dir_btn = QPushButton(lang_manager.get_text('select_output_dir'))
        self.output_dir_btn.clicked.connect(self.select_output_directory)
        self.output_dir_btn.setMinimumWidth(180)
        layout.addWidget(self.output_dir_btn)
        # 根據文字自動調整寬度
        self.auto_size_button(self.output_dir_btn)
        
        layout.addStretch()
        
        parent_layout.addWidget(control_frame)
        
        # 相機資訊顯示區域
        self.create_camera_info_panel(parent_layout)
    
    def create_camera_info_panel(self, parent_layout):
        """創建相機資訊面板"""
        info_frame = QFrame()
        info_frame.setFrameStyle(QFrame.StyledPanel)
        info_frame.setMaximumHeight(80)
        
        layout = QHBoxLayout()
        info_frame.setLayout(layout)
        
        # 相機資訊標籤
        self.camera_info_label = QLabel(lang_manager.get_text('camera_info') + ": " + lang_manager.get_text('please_select_camera'))
        self.camera_info_label.setFont(QFont("Arial", 10))
        self.camera_info_label.setStyleSheet("""
            QLabel {
                color: #666666;
                background-color: #f9f9f9;
                border: 1px solid #ddd;
                border-radius: 3px;
                padding: 5px;
            }
        """)
        layout.addWidget(self.camera_info_label)
        
        layout.addStretch()
        
        parent_layout.addWidget(info_frame)
    
    def create_preview_area(self, parent_layout):
        """創建預覽區域"""
        preview_frame = QFrame()
        preview_frame.setFrameStyle(QFrame.StyledPanel)
        preview_frame.setMinimumHeight(400)
        
        layout = QVBoxLayout()
        preview_frame.setLayout(layout)
        
        # 相機預覽標籤
        self.preview_label = QLabel()
        self.preview_label.setAlignment(Qt.AlignCenter)
        self.preview_label.setStyleSheet("""
            QLabel {
                background-color: #000000;
                border: 2px solid #ddd;
                border-radius: 5px;
            }
        """)
        self.preview_label.setText(lang_manager.get_text('preview_placeholder'))
        self.preview_label.setMinimumHeight(300)
        layout.addWidget(self.preview_label)
        
        # 控制按鈕
        button_layout = QHBoxLayout()
        
        self.start_preview_btn = QPushButton(lang_manager.get_text('start_preview'))
        self.start_preview_btn.clicked.connect(self.start_preview)
        button_layout.addWidget(self.start_preview_btn)
        
        self.stop_preview_btn = QPushButton(lang_manager.get_text('stop_preview'))
        self.stop_preview_btn.clicked.connect(self.stop_preview)
        self.stop_preview_btn.setEnabled(False)
        button_layout.addWidget(self.stop_preview_btn)
        
        self.start_recording_btn = QPushButton(lang_manager.get_text('start_recording'))
        self.start_recording_btn.clicked.connect(self.start_recording)
        self.start_recording_btn.setEnabled(False)
        button_layout.addWidget(self.start_recording_btn)
        
        self.stop_recording_btn = QPushButton(lang_manager.get_text('stop_recording'))
        self.stop_recording_btn.clicked.connect(self.stop_recording)
        self.stop_recording_btn.setEnabled(False)
        button_layout.addWidget(self.stop_recording_btn)
        
        button_layout.addStretch()
        layout.addLayout(button_layout)
        
        parent_layout.addWidget(preview_frame)
    
    def create_status_bar(self, parent_layout):
        """創建狀態欄"""
        status_frame = QFrame()
        status_frame.setFrameStyle(QFrame.StyledPanel)
        status_frame.setMaximumHeight(60)
        
        layout = QHBoxLayout()
        status_frame.setLayout(layout)
        
        # 狀態標籤
        self.status_label = QLabel(lang_manager.get_text('ready'))
        self.status_label.setFont(QFont("Arial", 10))
        layout.addWidget(self.status_label)
        
        layout.addStretch()
        
        # 錄影時間標籤
        self.recording_time_label = QLabel("")
        self.recording_time_label.setFont(QFont("Arial", 10, QFont.Bold))
        self.recording_time_label.setStyleSheet("color: red;")
        layout.addWidget(self.recording_time_label)
        
        # 結束按鈕
        self.exit_btn = QPushButton(lang_manager.get_text('exit'))
        self.exit_btn.clicked.connect(self.close)
        self.exit_btn.setMaximumWidth(100)
        self.exit_btn.setStyleSheet("""
            QPushButton {
                background-color: #f44336;
                border: none;
                color: white;
                padding: 8px;
                text-align: center;
                font-size: 12px;
                border-radius: 4px;
                min-width: 80px;
            }
            QPushButton:hover {
                background-color: #da190b;
            }
            QPushButton:pressed {
                background-color: #c1170a;
            }
        """)
        layout.addWidget(self.exit_btn)
        
        parent_layout.addWidget(status_frame)
        
        # 錄影計時器
        self.recording_timer = QTimer()
        self.recording_timer.timeout.connect(self.update_recording_time)
    
    def create_menu_bar(self):
        """創建菜單欄"""
        menubar = self.menuBar()
        
        # 語言菜單
        language_menu = menubar.addMenu("語言")  # 使用固定中文，避免循環依賴
        
        # 中文繁體
        zh_tw_action = QAction("繁體中文", self)
        zh_tw_action.triggered.connect(lambda: self.change_language('zh_tw'))
        language_menu.addAction(zh_tw_action)
        
        # 英文
        en_action = QAction("English", self)
        en_action.triggered.connect(lambda: self.change_language('en'))
        language_menu.addAction(en_action)
    
    def change_language(self, lang_code):
        """切換語言"""
        try:
            print(f"Changing language to: {lang_code}")
            lang_manager.set_language(lang_code)
            self.update_ui_text()
            print(lang_manager.get_text('debug_language_changed'))
        except Exception as e:
            print(f"Error changing language: {e}")
            import traceback
            traceback.print_exc()
    
    def update_ui_text(self):
        """更新界面文字"""
        # 更新窗口標題
        self.setWindowTitle(lang_manager.get_text('app_title'))
        
        # 更新菜單欄
        menubar = self.menuBar()
        if menubar.actions():
            language_menu = menubar.actions()[0].menu()
            if language_menu:
                language_menu.setTitle(lang_manager.get_text('language'))
                actions = language_menu.actions()
                if len(actions) >= 2:
                    actions[0].setText(lang_manager.get_text('chinese_traditional'))
                    actions[1].setText(lang_manager.get_text('english'))
        
        # 更新控制面板標籤
        self.camera_label.setText(lang_manager.get_text('camera_label'))
        self.resolution_label.setText(lang_manager.get_text('resolution_label'))
        self.fps_label.setText(lang_manager.get_text('fps_label'))
        self.codec_label.setText(lang_manager.get_text('codec_label'))
        
        # 更新控制面板按鈕
        self.refresh_cameras_btn.setText(lang_manager.get_text('refresh_cameras'))
        self.output_dir_btn.setText(lang_manager.get_text('select_output_dir'))
        # 語言切換後，重新計算按鈕寬度，避免英文被擠壓
        self.auto_size_button(self.refresh_cameras_btn)
        self.auto_size_button(self.output_dir_btn)
        
        # 更新按鈕文字
        self.start_preview_btn.setText(lang_manager.get_text('start_preview'))
        self.stop_preview_btn.setText(lang_manager.get_text('stop_preview'))
        self.start_recording_btn.setText(lang_manager.get_text('start_recording'))
        self.stop_recording_btn.setText(lang_manager.get_text('stop_recording'))
        self.exit_btn.setText(lang_manager.get_text('exit'))
        
        # 更新預覽區域
        if not hasattr(self, 'preview_label') or self.preview_label.pixmap() is None:
            self.preview_label.setText(lang_manager.get_text('preview_placeholder'))
        
        # 更新相機資訊顯示
        try:
            if hasattr(self, 'camera_info_label'):
                self.update_camera_info_display()
                print(lang_manager.get_text('debug_camera_info_updated'))
        except Exception as e:
            print(f"Error updating camera info display: {e}")
        
        # 不重新檢測相機，避免資源衝突
        # 只更新相機下拉選單的顯示文字
        try:
            if hasattr(self, 'camera_combo') and self.camera_combo.count() > 0:
                # 更新相機下拉選單的顯示文字
                for i in range(self.camera_combo.count()):
                    current_text = self.camera_combo.itemText(i)
                    camera_index = self.camera_combo.itemData(i)
                    if camera_index != -1 and camera_index is not None:
                        # 重新格式化顯示文字
                        if i < len(self.available_cameras):
                            camera_info = self.available_cameras[i]
                            display_text = f"Camera {camera_index} ({camera_info['width']}x{camera_info['height']} @ {camera_info['fps']:.1f}fps)"
                            self.camera_combo.setItemText(i, display_text)
                print(lang_manager.get_text('debug_camera_display_updated'))
            else:
                print(lang_manager.get_text('debug_no_cameras_to_update'))
        except Exception as e:
            print(f"Error updating camera display: {e}")
    
    def detect_available_cameras(self):
        """檢測所有可用的相機"""
        try:
            # 檢查是否有執行緒正在使用相機
            if self.recorder_thread and self.recorder_thread.isRunning():
                print("Warning: Cannot detect cameras while recording thread is running")
                return
            
            self.available_cameras = []
            self.camera_combo.clear()
            
            print("Detecting cameras...")
            
            # 檢測最多10個相機設備
            for i in range(10):
                cap = None
                try:
                    cap = cv2.VideoCapture(i)
                    if cap.isOpened():
                        # 嘗試讀取一幀來確認相機真的可用
                        ret, frame = cap.read()
                        if ret and frame is not None:
                            # 獲取相機資訊
                            width = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
                            height = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
                            fps = cap.get(cv2.CAP_PROP_FPS)
                            
                            camera_info = {
                                'index': i,
                                'width': width,
                                'height': height,
                                'fps': fps,
                                'name': f"Camera {i}"
                            }
                            self.available_cameras.append(camera_info)
                            
                            # 添加到下拉選單
                            display_text = f"Camera {i} ({width}x{height} @ {fps:.1f}fps)"
                            self.camera_combo.addItem(display_text, i)
                            
                            print(f"Found camera {i}: {width}x{height} @ {fps:.1f}fps")
                        
                        # 釋放相機
                        cap.release()
                        cap = None
                        
                        # 等待一下確保相機完全釋放
                        import time
                        time.sleep(0.1)
                        
                except Exception as e:
                    print(f"Error detecting camera {i}: {e}")
                    if cap:
                        try:
                            cap.release()
                        except:
                            pass
                    continue
        except Exception as e:
            print(f"Error in detect_available_cameras: {e}")
            import traceback
            traceback.print_exc()
        
        if not self.available_cameras:
            self.camera_combo.addItem(lang_manager.get_text('no_camera_detected'), -1)
            self.status_label.setText(lang_manager.get_text('no_camera_detected'))
            self.camera_info_label.setText(lang_manager.get_text('camera_info') + ": " + lang_manager.get_text('no_camera_detected'))
        else:
            self.status_label.setText(lang_manager.get_text('camera_detected', len(self.available_cameras)))
            # 更新相機資訊顯示
            self.update_camera_info_display()
    
    def update_camera_info_display(self):
        """更新相機資訊顯示"""
        if not self.available_cameras:
            self.camera_info_label.setText(lang_manager.get_text('camera_info') + ": " + lang_manager.get_text('no_camera_detected'))
            return
        
        current_index = self.camera_combo.currentIndex()
        if current_index < 0 or current_index >= len(self.available_cameras):
            self.camera_info_label.setText(lang_manager.get_text('camera_info') + ": " + lang_manager.get_text('please_select_camera'))
            return
        
        camera_info = self.available_cameras[current_index]
        info_text = (f"{lang_manager.get_text('camera_info')}: {camera_info['name']} | "
                    f"{lang_manager.get_text('resolution_label')}{camera_info['width']}x{camera_info['height']} | "
                    f"{lang_manager.get_text('fps_label')}{camera_info['fps']:.1f} FPS")
        self.camera_info_label.setText(info_text)
    
    def on_camera_changed(self, index):
        """相機選擇改變時的處理"""
        if self.available_cameras and index < len(self.available_cameras):
            camera_info = self.available_cameras[index]
            self.status_label.setText(f"已選擇 {camera_info['name']}")
            
            # 更新相機資訊顯示
            self.update_camera_info_display()
            
            # 如果當前正在預覽，重新設置相機
            if self.recorder_thread and self.recorder_thread.isRunning():
                self.stop_preview()
                self.start_preview()
    
    def setup_camera(self):
        """設置相機"""
        try:
            # 檢查是否有可用相機
            if not self.available_cameras:
                self.status_label.setText(lang_manager.get_text('no_camera_available'))
                return False
            
            # 獲取選中的相機索引
            current_index = self.camera_combo.currentIndex()
            if current_index < 0 or current_index >= len(self.available_cameras):
                self.status_label.setText(lang_manager.get_text('invalid_camera'))
                return False
            
            camera_info = self.available_cameras[current_index]
            camera_index = camera_info['index']
            
            # 如果已有執行緒在運行，先停止
            if self.recorder_thread and self.recorder_thread.isRunning():
                self.recorder_thread.cleanup()
                self.recorder_thread.quit()
                self.recorder_thread.wait()
            
            # 創建新的錄影執行緒
            self.recorder_thread = VideoRecorderThread()
            self.recorder_thread.frame_ready.connect(self.update_preview)
            self.recorder_thread.recording_finished.connect(self.on_recording_finished)
            self.recorder_thread.error_occurred.connect(self.on_error)
            
            # 設置相機
            if not self.recorder_thread.setup_camera(camera_index):
                self.status_label.setText(lang_manager.get_text('camera_connection_failed', camera_index))
                return False
            
            self.status_label.setText(lang_manager.get_text('camera_connected', camera_info['name']))
            return True
            
        except Exception as e:
            self.status_label.setText(lang_manager.get_text('camera_error', str(e)))
            return False
    
    def select_output_directory(self):
        """選擇輸出目錄"""
        directory = QFileDialog.getExistingDirectory(
            self, lang_manager.get_text('select_output_dir'), self.output_directory
        )
        if directory:
            self.output_directory = directory
            self.status_label.setText(lang_manager.get_text('output_directory', directory))
    
    def start_preview(self):
        """開始預覽"""
        # 檢查是否有選中的相機
        if not self.available_cameras:
            QMessageBox.warning(self, lang_manager.get_text('warning'), lang_manager.get_text('warning_detect_camera'))
            return
        
        current_index = self.camera_combo.currentIndex()
        if current_index < 0 or current_index >= len(self.available_cameras):
            QMessageBox.warning(self, lang_manager.get_text('warning'), lang_manager.get_text('warning_select_camera'))
            return
        
        if self.setup_camera():
            self.recorder_thread.start()
            self.start_preview_btn.setEnabled(False)
            self.stop_preview_btn.setEnabled(True)
            self.start_recording_btn.setEnabled(True)
            camera_name = self.available_cameras[current_index]['name']
            self.status_label.setText(lang_manager.get_text('preview_active', camera_name))
    
    def stop_preview(self):
        """停止預覽"""
        print("Stopping preview...")
        
        # 先更新UI狀態，避免用戶繼續操作
        try:
            self.start_preview_btn.setEnabled(True)
            self.stop_preview_btn.setEnabled(False)
            self.start_recording_btn.setEnabled(False)
            self.stop_recording_btn.setEnabled(False)
        except Exception as e:
            print(f"Error updating UI buttons: {e}")
        
        # 清理執行緒
        thread_to_cleanup = None
        try:
            if self.recorder_thread:
                thread_to_cleanup = self.recorder_thread
                # 先設置停止標誌
                thread_to_cleanup.running = False
                
                # 清理資源
                thread_to_cleanup.cleanup()
                
                # 停止執行緒
                thread_to_cleanup.quit()
                
                # 等待執行緒結束，最多等待1.5秒
                if not thread_to_cleanup.wait(1500):
                    print("Warning: Thread did not stop gracefully, forcing termination")
                    thread_to_cleanup.terminate()
                    thread_to_cleanup.wait(500)
                
        except Exception as e:
            print(f"Error stopping preview thread: {e}")
            import traceback
            traceback.print_exc()
        finally:
            # 無論如何都要清理引用
            self.recorder_thread = None
            thread_to_cleanup = None
        
        # 更新UI狀態
        try:
            self.preview_label.setText(lang_manager.get_text('preview_placeholder'))
            self.status_label.setText(lang_manager.get_text('preview_stopped'))
        except Exception as e:
            print(f"Error updating UI after stopping preview: {e}")
        
        # 強制垃圾回收
        try:
            import gc
            gc.collect()
        except Exception as e:
            print(f"Error during garbage collection: {e}")
        
        print("Preview stopped")
    
    def start_recording(self):
        """開始錄影"""
        if not self.is_recording and self.recorder_thread:
            # 獲取當前選中的相機資訊
            current_index = self.camera_combo.currentIndex()
            if current_index < 0 or current_index >= len(self.available_cameras):
                QMessageBox.warning(self, lang_manager.get_text('warning'), lang_manager.get_text('warning_select_camera'))
                return
            
            camera_info = self.available_cameras[current_index]
            
            # 獲取錄影參數
            resolution = self.resolution_combo.currentText().split('x')
            width, height = int(resolution[0]), int(resolution[1])
            fps = self.fps_spinbox.value()
            codec = self.codec_combo.currentText()
            
            print(f"Recording parameters: {width}x{height} @ {fps}fps, codec: {codec}")
            
            # 設置錄影參數
            self.recorder_thread.set_recording_params(width, height, fps, codec)
            
            # 生成檔案名稱（包含相機資訊）
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            camera_name = camera_info['name'].replace(" ", "_")
            filename = lang_manager.get_text('video_filename', camera_name, timestamp)
            output_path = os.path.join(self.output_directory, filename)
            
            # 確保錄影執行緒在運行
            if not self.recorder_thread.isRunning():
                print("Recording thread not running, restarting")
                self.recorder_thread.start()
                # 等待執行緒啟動
                time.sleep(0.1)
            
            # 開始錄影
            if self.recorder_thread.start_recording(output_path):
                self.is_recording = True
                self.recording_start_time = time.time()
                
                self.start_recording_btn.setEnabled(False)
                self.stop_recording_btn.setEnabled(True)
                self.start_preview_btn.setEnabled(False)
                self.stop_preview_btn.setEnabled(False)
                
                self.status_label.setText(lang_manager.get_text('recording_active', camera_info['name'], filename))
                self.recording_timer.start(1000)  # 每秒更新一次
                print("Recording started")
            else:
                print("Recording start failed")
    
    def stop_recording(self):
        """停止錄影"""
        if self.is_recording and self.recorder_thread:
            self.recorder_thread.stop_recording()
            self.is_recording = False
            self.recording_timer.stop()
            self.recording_time_label.setText("")
            
            self.start_recording_btn.setEnabled(True)
            self.stop_recording_btn.setEnabled(False)
            self.start_preview_btn.setEnabled(True)
            self.stop_preview_btn.setEnabled(True)
            
            self.status_label.setText(lang_manager.get_text('recording_stopped'))
    
    def update_recording_time(self):
        """更新錄影時間"""
        if self.is_recording and self.recording_start_time:
            elapsed_time = int(time.time() - self.recording_start_time)
            minutes = elapsed_time // 60
            seconds = elapsed_time % 60
            self.recording_time_label.setText(lang_manager.get_text('recording_time', f"{minutes:02d}", f"{seconds:02d}"))
    
    def update_preview(self, frame):
        """更新預覽畫面（記憶體優化版）"""
        try:
            # 轉換OpenCV格式到Qt格式
            rgb_image = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
            h, w, ch = rgb_image.shape
            bytes_per_line = ch * w
            
            # 使用 rgb_image.data 創建 QImage，確保數據連續
            qt_image = QImage(rgb_image.data, w, h, bytes_per_line, QImage.Format_RGB888).copy()
            
            # 縮放圖片以適應標籤（使用更快的變換）
            pixmap = QPixmap.fromImage(qt_image)
            scaled_pixmap = pixmap.scaled(
                self.preview_label.size(), 
                Qt.KeepAspectRatio, 
                Qt.FastTransformation  # 使用快速變換代替平滑變換
            )
            
            # 釋放舊的 pixmap（如果存在）
            old_pixmap = self.preview_label.pixmap()
            if old_pixmap:
                del old_pixmap
            
            self.preview_label.setPixmap(scaled_pixmap)
            
            # 強制刪除臨時對象以釋放記憶體
            del pixmap
            del qt_image
            del rgb_image
            
        except Exception as e:
            print(f"Preview update error: {e}")
    
    def on_recording_finished(self, output_path):
        """錄影完成回調"""
        QMessageBox.information(
            self, 
            lang_manager.get_text('recording_completed'), 
            lang_manager.get_text('recording_saved', output_path)
        )
    
    def on_error(self, error_message):
        """錯誤處理"""
        QMessageBox.critical(self, lang_manager.get_text('error_occurred'), error_message)
        self.status_label.setText(f"{lang_manager.get_text('error_occurred')}: {error_message}")
    
    def cleanup_memory(self):
        """定期清理記憶體"""
        try:
            # 執行垃圾回收
            gc.collect()
            
            # 如果沒有錄影，清理預覽標籤的pixmap
            if not self.is_recording and hasattr(self, 'preview_label'):
                pixmap = self.preview_label.pixmap()
                if pixmap and not pixmap.isNull():
                    # 不完全清空，保留最後一幀
                    pass
            
            # 打印記憶體狀態（調試用）
            # import psutil
            # process = psutil.Process()
            # print(f"Memory usage: {process.memory_info().rss / 1024 / 1024:.2f} MB")
            
        except Exception as e:
            print(f"Memory cleanup error: {e}")
    
    def closeEvent(self, event):
        """應用程式關閉事件"""
        print("Application closing...")
        
        try:
            # 停止記憶體清理計時器
            if hasattr(self, 'memory_cleanup_timer'):
                self.memory_cleanup_timer.stop()
            
            # 停止錄影計時器
            if hasattr(self, 'recording_timer'):
                self.recording_timer.stop()
            
            # 清理錄影執行緒
            if self.recorder_thread:
                try:
                    self.recorder_thread.cleanup()
                    if self.recorder_thread.isRunning():
                        self.recorder_thread.quit()
                        # 等待執行緒結束，最多等待2秒
                        if not self.recorder_thread.wait(2000):
                            print("Warning: Thread did not stop, forcing termination")
                            self.recorder_thread.terminate()
                            self.recorder_thread.wait(1000)
                except Exception as e:
                    print(f"Error during thread cleanup: {e}")
                finally:
                    self.recorder_thread = None
            
            # 強制垃圾回收
            import gc
            gc.collect()
            
        except Exception as e:
            print(f"Error during application shutdown: {e}")
        
        print("Application closed")
        event.accept()


def main():
    """主函數"""
    app = QApplication(sys.argv)
    
    # 設置應用程式資訊
    app.setApplicationName(lang_manager.get_text('app_title'))
    app.setApplicationVersion(lang_manager.get_text('app_version'))
    app.setOrganizationName("CameraRecorder")
    
    try:
        # 創建主視窗
        window = CameraRecorderApp()
        window.show()
        
        # 運行應用程式
        result = app.exec_()
        
        # 確保應用程式完全退出
        app.quit()
        return result
        
    except Exception as e:
        print(f"Application error: {e}")
        import traceback
        traceback.print_exc()
        return 1
    finally:
        # 強制清理
        try:
            import gc
            gc.collect()
        except:
            pass


if __name__ == "__main__":
    main()
