from flask import Flask, render_template, request, jsonify, send_file
import io
import requests
import json
import os
import qrcode
from dotenv import load_dotenv

load_dotenv()  # 讀取同資料夾的 .env

app = Flask(__name__)

# GAS 部署網址放在 .env 的 GAS_URL（2027 版：不寫死在程式裡）
GAS_URL = os.getenv("GAS_URL", "")

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/generate', methods=['POST'])
def generate():
    try:
        data = request.get_json()
        print(f"接收到的資料: {data}")

        # 傳送到 Google Apps Script
        response = requests.post(
            GAS_URL, 
            json=data,
            headers={'Content-Type': 'application/json'}
        )
        
        print(f"GAS 回傳狀態碼: {response.status_code}")
        print(f"GAS 回傳內容: {response.text}")

        if response.status_code == 200:
            try:
                result = response.json()
                return jsonify(result)
            except json.JSONDecodeError:
                return jsonify({
                    "status": "error", 
                    "message": f"GAS 回傳格式錯誤: {response.text}"
                })
        else:
            return jsonify({
                "status": "error", 
                "message": f"GAS 回傳錯誤，狀態碼: {response.status_code}"
            })
            
    except Exception as e:
        print(f"發生錯誤: {str(e)}")
        return jsonify({
            "status": "error", 
            "message": str(e)
        })

@app.route('/qrcode')
def generate_qrcode():
    url = request.args.get('url', '').strip()
    if not url or not url.startswith(('http://', 'https://')):
        return jsonify({
            "status": "error",
            "message": "請提供有效的 http:// 或 https:// 網址"
        }), 400

    qr = qrcode.QRCode(
        version=None,
        error_correction=qrcode.constants.ERROR_CORRECT_M,
        box_size=8,
        border=4,
    )
    qr.add_data(url)
    qr.make(fit=True)

    img = qr.make_image(fill_color="black", back_color="white")
    buf = io.BytesIO()
    img.save(buf, format='PNG')
    buf.seek(0)
    return send_file(buf, mimetype='image/png')

if __name__ == '__main__':
    app.run(host='127.0.0.1', port=5000, debug=True)