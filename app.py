from flask import Flask, request, send_file, jsonify
import cv2
import os
from PIL import Image

app = Flask(__name__)
UPLOAD_FOLDER = 'uploads'
os.makedirs(UPLOAD_FOLDER, exist_ok=True)
app.config['UPLOAD_FOLDER'] = UPLOAD_FOLDER

# 動画を圧縮する関数
def compress_video(input_path, output_path, resolution=(640, 480), fps=24):
    try:
        cap = cv2.VideoCapture(input_path)
        fourcc = cv2.VideoWriter_fourcc(*'mp4v')
        out = cv2.VideoWriter(output_path, fourcc, fps, resolution)

        while True:
            ret, frame = cap.read()
            if not ret:
                break
            
            # リサイズ
            resized_frame = cv2.resize(frame, resolution, interpolation=cv2.INTER_AREA)
            out.write(resized_frame)
            
        cap.release()
        out.release()
        return True
    except Exception as e:
        print(f"動画圧縮エラー: {e}")
        return False

# 動画をGIFに変換する関数
def convert_to_gif(input_path, output_path, fps=10):
    try:
        cap = cv2.VideoCapture(input_path)
        frames = []
        
        while True:
            ret, frame = cap.read()
            if not ret:
                break
            
            # フレームレートに応じてフレームをスキップ
            if cap.get(cv2.CAP_PROP_POS_FRAMES) % (30 / fps) == 0:
                frame_rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
                pil_image = Image.fromarray(frame_rgb)
                frames.append(pil_image)
        
        if frames:
            frames[0].save(output_path, save_all=True, append_images=frames[1:], duration=1000/fps, loop=0)
            return True
        return False
    except Exception as e:
        print(f"GIF変換エラー: {e}")
        return False

@app.route('/upload', methods=['POST'])
def upload_file():
    if 'file' not in request.files:
        return jsonify({"error": "ファイルがありません"}), 400
    
    file = request.files['file']
    if file.filename == '':
        return jsonify({"error": "ファイル名がありません"}), 400
    
    if file:
        filepath = os.path.join(app.config['UPLOAD_FOLDER'], file.filename)
        file.save(filepath)
        
        return jsonify({"message": "ファイルが正常にアップロードされました", "filepath": filepath})

@app.route('/process', methods=['POST'])
def process_video():
    data = request.json
    filepath = data.get('filepath')
    action = data.get('action') # 'compress' or 'gif'
    
    if not filepath or not action:
        return jsonify({"error": "無効なリクエストです"}), 400
    
    if not os.path.exists(filepath):
        return jsonify({"error": "ファイルが見つかりません"}), 404
        
    filename_without_ext = os.path.splitext(os.path.basename(filepath))[0]
    
    if action == 'compress':
        output_path = os.path.join(app.config['UPLOAD_FOLDER'], f"{filename_without_ext}_compressed.mp4")
        if compress_video(filepath, output_path):
            return send_file(output_path, as_attachment=True)
        else:
            return jsonify({"error": "動画の圧縮に失敗しました"}), 500
            
    elif action == 'gif':
        output_path = os.path.join(app.config['UPLOAD_FOLDER'], f"{filename_without_ext}.gif")
        if convert_to_gif(filepath, output_path):
            return send_file(output_path, as_attachment=True)
        else:
            return jsonify({"error": "GIF変換に失敗しました"}), 500

    else:
        return jsonify({"error": "サポートされていないアクションです"}), 400

if __name__ == '__main__':
    app.run(debug=True)