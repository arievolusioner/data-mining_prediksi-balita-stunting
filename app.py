from flask import Flask, render_template, request, jsonify
import joblib
import pandas as pd

app = Flask(__name__)

# Load Model
try:
    model = joblib.load('model_stunting_terbaik.pkl')
    print("Model berhasil dimuat.")
except:
    print("Model tidak ditemukan.")
    model = None

# Standar WHO Sederhana
def get_kategori(tinggi, umur):
    """Klasifikasi tinggi badan berdasarkan umur"""
    if umur <= 12:
        batas = [65, 70, 80]
    elif umur <= 24:
        batas = [75, 80, 90]
    elif umur <= 36:
        batas = [82, 87, 98]
    elif umur <= 48:
        batas = [90, 95, 105]
    else:
        batas = [97, 102, 115]
    
    if tinggi < batas[0]:
        return {
            'nama': 'Sangat Pendek',
            'deskripsi': 'Perlu perhatian medis segera',
            'warna': 'danger',
            'icon': '⚠️',
            'saran': [
                'Segera konsultasi ke dokter',
                'Perbaiki asupan gizi',
                'Pemeriksaan rutin'
            ]
        }
    elif tinggi < batas[1]:
        return {
            'nama': 'Pendek',
            'deskripsi': 'Perlu perbaikan gizi',
            'warna': 'warning',
            'icon': '⚡',
            'saran': [
                'Tingkatkan gizi seimbang',
                'Konsultasi tenaga kesehatan',
                'Monitor pertumbuhan'
            ]
        }
    elif tinggi < batas[2]:
        return {
            'nama': 'Normal',
            'deskripsi': 'Pertumbuhan baik',
            'warna': 'success',
            'icon': '✅',
            'saran': [
                'Pertahankan pola makan sehat',
                'Aktivitas fisik teratur',
                'Jaga kebersihan'
            ]
        }
    else:
        return {
            'nama': 'Tinggi',
            'deskripsi': 'Sangat baik',
            'warna': 'info',
            'icon': '🌟',
            'saran': [
                'Pertahankan gaya hidup sehat',
                'Olahraga teratur',
                'Nutrisi seimbang'
            ]
        }

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/predict', methods=['POST'])
def predict():
    try:
        # Ambil data
        umur = int(request.form.get('umur'))
        jenis_kelamin = int(request.form.get('jenis_kelamin'))
        status_gizi = int(request.form.get('status_gizi'))
        
        # Validasi
        if not (0 <= umur <= 60):
            return jsonify({'success': False, 'error': 'Umur 0-60 bulan'}), 400
        
        # Prediksi
        input_data = pd.DataFrame([[umur, jenis_kelamin, status_gizi]], 
                                  columns=['Umur (bulan)', 'Jenis Kelamin', 'Status Gizi'])
        tinggi = model.predict(input_data)[0]
        
        # Kategori
        kategori = get_kategori(tinggi, umur)
        
        # Label
        gender = "Laki-laki" if jenis_kelamin == 0 else "Perempuan"
        status = ["Normal", "Sangat Pendek", "Pendek", "Tinggi"][status_gizi]
        
        return jsonify({
            'success': True,
            'input': {
                'umur': umur,
                'jenis_kelamin': gender,
                'status_gizi': status
            },
            'prediksi': {
                'tinggi_badan': round(tinggi, 2),
                'kategori': kategori['nama'],
                'deskripsi': kategori['deskripsi'],
                'color': kategori['warna'],
                'icon': kategori['icon']
            },
            'rekomendasi': kategori['saran']
        })
        
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500

if __name__ == '__main__':
    app.run(debug=True)