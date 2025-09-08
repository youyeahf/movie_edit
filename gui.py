import sys
import os
from PyQt5.QtWidgets import (QApplication, QWidget, QVBoxLayout, QHBoxLayout, 
                             QPushButton, QLabel, QLineEdit, QSlider, QFileDialog, 
                             QProgressBar)
from PyQt5.QtCore import Qt, QUrl
from PyQt5.QtGui import QDesktopServices
import requests

class ModernVideoProcessor(QWidget):
    def __init__(self):
        super().__init__()
        self.backend_url = "http://127.0.0.1:5000"  # バックエンドのURL
        self.init_ui()
        self.uploaded_filepath = None

    def init_ui(self):
        self.setWindowTitle('AETHER COMPRESSOR - Video Agent')
        self.setGeometry(100, 100, 1000, 700)
        
        # ダークテーマのスタイルシート
        self.setStyleSheet("""
            QWidget {
                background: qlineargradient(
                    x1:0, y1:0, x2:1, y2:1,
                    stop:0 #23243a, stop:1 #3b3e4a
                );
                color: #e0e0e0;
                font-family: 'Segoe UI', sans-serif;
            }
            QLabel {
                color: #8be9fd;
                font-size: 16px;
                margin-bottom: 5px;
                text-shadow: 1px 1px 4px #222;
            }
            QPushButton {
                background: qlineargradient(
                    x1:0, y1:0, x2:0, y2:1,
                    stop:0 #50fa7b, stop:1 #8be9fd
                );
                color: #23243a;
                border: 2px solid #8be9fd;
                padding: 10px 20px;
                border-radius: 8px;
                font-size: 15px;
                font-weight: bold;
                box-shadow: 0 2px 8px #22222288;
                transition: background 0.3s, color 0.3s;
            }
            QPushButton:hover {
                background: qlineargradient(
                    x1:0, y1:0, x2:0, y2:1,
                    stop:0 #8be9fd, stop:1 #50fa7b
                );
                color: #23243a;
                border: 2px solid #50fa7b;
            }
            QLineEdit {
                background: qlineargradient(
                    x1:0, y1:0, x2:1, y2:0,
                    stop:0 #23243a, stop:1 #3b3e4a
                );
                border: 1.5px solid #5a5d6a;
                padding: 8px;
                border-radius: 6px;
                color: #e0e0e0;
                font-size: 14px;
                selection-background-color: #8be9fd;
            }
            QSlider::groove:horizontal {
                border: 1px solid #5a5d6a;
                height: 10px;
                background: qlineargradient(
                    x1:0, y1:0, x2:1, y2:0,
                    stop:0 #23243a, stop:1 #8be9fd
                );
                margin: 2px 0;
                border-radius: 5px;
            }
            QSlider::handle:horizontal {
                background: qradialgradient(
                    cx:0.5, cy:0.5, radius:0.7,
                    fx:0.5, fy:0.5,
                    stop:0 #ffffff, stop:1 #8be9fd
                );
                border: 2px solid #8be9fd;
                width: 20px;
                height: 20px;
                margin: -6px 0;
                border-radius: 10px;
            }
            QProgressBar {
                border: 2px solid #8be9fd;
                border-radius: 7px;
                text-align: center;
                background: qlineargradient(
                    x1:0, y1:0, x2:1, y2:1,
                    stop:0 #23243a, stop:1 #3b3e4a
                );
                color: #e0e0e0;
                font-size: 15px;
            }
            QProgressBar::chunk {
                background: qlineargradient(
                    x1:0, y1:0, x2:1, y2:0,
                    stop:0 #50fa7b, stop:1 #8be9fd
                );
                border-radius: 7px;
            }
        """)

        # メインレイアウト
        main_layout = QHBoxLayout()

        # 左側のコントロールパネル
        control_panel = QVBoxLayout()
        control_panel.setSpacing(20)

        # タイトル
        title_label = QLabel("AETHER COMPRESSOR")
        title_label.setAlignment(Qt.AlignCenter)
        title_label.setStyleSheet("font-size: 28px; font-weight: bold; color: #50fa7b;") # エメラルドグリーン
        control_panel.addWidget(title_label)

        # ファイル選択とアップロード
        upload_layout = QHBoxLayout()
        self.file_path_input = QLineEdit("動画ファイルを選択...")
        self.file_path_input.setReadOnly(True)
        upload_layout.addWidget(self.file_path_input)
        
        select_button = QPushButton("参照...")
        select_button.clicked.connect(self.select_video_file)
        upload_layout.addWidget(select_button)
        
        self.upload_button = QPushButton("アップロード")
        self.upload_button.clicked.connect(self.upload_video)
        upload_layout.addWidget(self.upload_button)
        
        control_panel.addLayout(upload_layout)

        # 設定項目
        control_panel.addWidget(QLabel("圧縮設定:"))
        
        # 圧縮率スライダー
        compression_layout = QHBoxLayout()
        compression_layout.addWidget(QLabel("圧縮率:"))
        self.compression_slider = QSlider(Qt.Horizontal)
        self.compression_slider.setRange(1, 100)
        self.compression_slider.setValue(75)
        self.compression_slider.setToolTip("圧縮率を調整します (値が低いほど高圧縮)")
        self.compression_value_label = QLabel("75%")
        self.compression_slider.valueChanged.connect(lambda value: self.compression_value_label.setText(f"{value}%"))
        compression_layout.addWidget(self.compression_slider)
        compression_layout.addWidget(self.compression_value_label)
        control_panel.addLayout(compression_layout)

        # 解像度
        resolution_layout = QHBoxLayout()
        resolution_layout.addWidget(QLabel("解像度:"))
        self.resolution_input = QLineEdit("640x480")
        resolution_layout.addWidget(self.resolution_input)
        control_panel.addLayout(resolution_layout)

        # フレームレート
        fps_layout = QHBoxLayout()
        fps_layout.addWidget(QLabel("フレームレート:"))
        self.fps_input = QLineEdit("24")
        fps_layout.addWidget(self.fps_input)
        control_panel.addLayout(fps_layout)

        # 処理ボタン
        process_buttons_layout = QHBoxLayout()
        self.compress_button = QPushButton("動画を圧縮")
        self.compress_button.clicked.connect(self.process_compress)
        process_buttons_layout.addWidget(self.compress_button)
        
        self.gif_button = QPushButton("GIFに変換")
        self.gif_button.clicked.connect(self.process_gif)
        process_buttons_layout.addWidget(self.gif_button)
        
        control_panel.addLayout(process_buttons_layout)

        # 進捗バー
        self.progress_bar = QProgressBar()
        self.progress_bar.setAlignment(Qt.AlignCenter)
        self.progress_bar.setTextVisible(True)
        self.progress_bar.setFormat("進捗: %p%")
        control_panel.addWidget(self.progress_bar)
        
        # ログ表示
        self.status_label = QLabel("準備完了。")
        self.status_label.setStyleSheet("color: #f1fa8c; font-size: 14px;") # イエロー
        control_panel.addWidget(self.status_label)

        control_panel.addStretch() # スペースを埋める

        # 右側のプレビュー/結果表示
        preview_panel = QVBoxLayout()
        preview_panel.setSpacing(15)

        preview_label = QLabel("プレビュー / 結果")
        preview_label.setStyleSheet("font-size: 20px; color: #50fa7b;")
        preview_panel.addWidget(preview_label, alignment=Qt.AlignCenter)
        
        self.preview_area = QLabel("ここにプレビューが表示されます。")
        self.preview_area.setStyleSheet("background-color: #3b3e4a; border: 1px dashed #5a5d6a; min-height: 300px; text-align: center;")
        self.preview_area.setAlignment(Qt.AlignCenter)
        preview_panel.addWidget(self.preview_area)
        
        self.download_button = QPushButton("結果をダウンロード")
        self.download_button.clicked.connect(self.download_file)
        self.download_button.setEnabled(False) # 最初は無効
        preview_panel.addWidget(self.download_button)

        preview_panel.addStretch()

        main_layout.addLayout(control_panel, 1)
        main_layout.addLayout(preview_panel, 2)

        self.setLayout(main_layout)

    def select_video_file(self):
        options = QFileDialog.Options()
        file_path, _ = QFileDialog.getOpenFileName(self, "動画ファイルを選択", "", "Video Files (*.mp4 *.avi *.mov *.mkv);;All Files (*)", options=options)
        if file_path:
            self.file_path_input.setText(file_path)
            self.status_label.setText(f"ファイル選択: {os.path.basename(file_path)}")
            self.uploaded_filepath = None # アップロード済みパスをリセット

    def upload_video(self):
        local_filepath = self.file_path_input.text()
        if not local_filepath or not os.path.exists(local_filepath):
            self.status_label.setText("エラー: 有効なファイルを選択してください。")
            return
        
        self.status_label.setText("ファイルをアップロード中...")
        self.progress_bar.setValue(0)
        
        try:
            with open(local_filepath, 'rb') as f:
                files = {'file': (os.path.basename(local_filepath), f, 'video/mp4')}
                response = requests.post(f"{self.backend_url}/upload", files=files)
                response.raise_for_status() # HTTPエラーがあれば例外を発生
                
                result = response.json()
                if "filepath" in result:
                    self.uploaded_filepath = result["filepath"]
                    self.status_label.setText(f"アップロード完了: {os.path.basename(self.uploaded_filepath)}")
                    self.progress_bar.setValue(100)
                else:
                    self.status_label.setText(f"アップロード失敗: {result.get('error', '不明なエラー')}")
        except requests.exceptions.RequestException as e:
            self.status_label.setText(f"アップロードエラー: バックエンドに接続できません。 ({e})")
        except Exception as e:
            self.status_label.setText(f"予期せぬエラー: {e}")

    def process_video_request(self, action):
        if not self.uploaded_filepath:
            self.status_label.setText("エラー: まず動画をアップロードしてください。")
            return

        self.status_label.setText(f"{'圧縮' if action == 'compress' else 'GIF変換'}処理中...")
        self.progress_bar.setValue(0)
        self.download_button.setEnabled(False)

        try:
            headers = {'Content-Type': 'application/json'}
            data = {
                "filepath": self.uploaded_filepath,
                "action": action,
                "resolution": self.resolution_input.text(),
                "fps": int(self.fps_input.text()),
                "compression_ratio": self.compression_slider.value() # 圧縮率をバックエンドに送る（バックエンドの実装が必要）
            }
            
            response = requests.post(f"{self.backend_url}/process", json=data, stream=True)
            response.raise_for_status()

            # ファイルダウンロード処理
            output_filename = ""
            if 'content-disposition' in response.headers:
                cd = response.headers['content-disposition']
                output_filename = cd.split('filename=')[-1].strip('"')
            else: # デフォルトのファイル名
                ext = ".mp4" if action == "compress" else ".gif"
                output_filename = os.path.basename(self.uploaded_filepath).replace(os.path.splitext(self.uploaded_filepath)[1], ext)
            
            download_path = os.path.join(os.path.expanduser("~"), "Downloads", output_filename)
            
            total_size = int(response.headers.get('content-length', 0))
            bytes_downloaded = 0
            
            with open(download_path, 'wb') as f:
                for chunk in response.iter_content(chunk_size=8192):
                    if chunk:
                        f.write(chunk)
                        bytes_downloaded += len(chunk)
                        if total_size > 0:
                            progress = int(bytes_downloaded / total_size * 100)
                            self.progress_bar.setValue(progress)
            
            self.status_label.setText(f"{'圧縮' if action == 'compress' else 'GIF変換'}完了！")
            self.download_button.setText(f"ダウンロード完了: {output_filename}")
            self.download_button.setEnabled(True)
            self.download_button.clicked.disconnect() # 既存の接続を解除
            self.download_button.clicked.connect(lambda: QDesktopServices.openUrl(QUrl.fromLocalFile(download_path))) # ダウンロードしたファイルを開く

        except requests.exceptions.RequestException as e:
            self.status_label.setText(f"処理エラー: バックエンドに接続できません。 ({e})")
            self.progress_bar.setValue(0)
        except Exception as e:
            self.status_label.setText(f"予期せぬエラー: {e}")
            self.progress_bar.setValue(0)

    def process_compress(self):
        self.process_video_request('compress')

    def process_gif(self):
        self.process_video_request('gif')
        
    def download_file(self):
        # このボタンは処理完了後にダウンロードされたファイルを開く機能に変わるため、
        # ここで直接ダウンロード処理は行わない
        pass


if __name__ == '__main__':
    app = QApplication(sys.argv)
    window = ModernVideoProcessor()
    window.show()
    sys.exit(app.exec_())