import os
import colorsys
from flask import Flask, render_template, request, jsonify
from werkzeug.utils import secure_filename
from PIL import Image
from dotenv import load_dotenv

load_dotenv()

app = Flask(__name__)
app.config['UPLOAD_FOLDER'] = 'static/uploads'
app.config['MAX_CONTENT_LENGTH'] = 16 * 1024 * 1024
ALLOWED_EXTENSIONS = {'png', 'jpg', 'jpeg', 'gif', 'webp'}

GEMINI_API_KEY = os.getenv('GEMINI_API_KEY', '')

# ── Táplálkozási adatok (100 g) ──────────────────────────────────────────────
NUTRITION_DATA = {
    'alma': {
        'nev': 'Alma 🍎', 'kaloria': 52, 'protein': 0.3, 'cukor': 10.4, 'vitamin_c': 4.6,
        'leiras': 'Ropogós, rostos gyümölcs – antioxidánsokban gazdag.',
    },
    'banan': {
        'nev': 'Banán 🍌', 'kaloria': 89, 'protein': 1.1, 'cukor': 12.2, 'vitamin_c': 8.7,
        'leiras': 'Energiadús, káliumban és B6-vitaminban gazdag gyümölcs.',
    },
    'narancs': {
        'nev': 'Narancs 🍊', 'kaloria': 47, 'protein': 0.9, 'cukor': 9.4, 'vitamin_c': 53.2,
        'leiras': 'C-vitamin bomba – kiváló immunerősítő, frissítő citrusfélék.',
    },
    'citrom': {
        'nev': 'Citrom 🍋', 'kaloria': 29, 'protein': 1.1, 'cukor': 2.5, 'vitamin_c': 53.0,
        'leiras': 'Erősen savanykás citrusgyümölcs, magas C-vitamin tartalommal.',
    },
    'eper': {
        'nev': 'Eper 🍓', 'kaloria': 32, 'protein': 0.7, 'cukor': 4.9, 'vitamin_c': 58.8,
        'leiras': 'Édes-savanykás bogyós gyümölcs, kiváló C-vitamin és antioxidáns forrás.',
    },
    'szolo': {
        'nev': 'Szőlő 🍇', 'kaloria': 69, 'protein': 0.7, 'cukor': 15.5, 'vitamin_c': 3.2,
        'leiras': 'Édes, lédús gyümölcs – resveratrolban gazdag, szív- és érrendszert véd.',
    },
    'dinnye': {
        'nev': 'Dinnye 🍉', 'kaloria': 30, 'protein': 0.6, 'cukor': 6.2, 'vitamin_c': 8.1,
        'leiras': 'Vízben gazdag, hűsítő gyümölcs – lykopénben kiemelkedő.',
    },
    'mango': {
        'nev': 'Mangó 🥭', 'kaloria': 60, 'protein': 0.8, 'cukor': 13.7, 'vitamin_c': 36.4,
        'leiras': 'Trópusi gyümölcs – A-vitaminban és enzimekben gazdag.',
    },
    'ananasz': {
        'nev': 'Ananász 🍍', 'kaloria': 50, 'protein': 0.5, 'cukor': 9.9, 'vitamin_c': 47.8,
        'leiras': 'Trópusi, savanykás gyümölcs – bromelain enzimet tartalmaz.',
    },
    'barack': {
        'nev': 'Barack 🍑', 'kaloria': 39, 'protein': 0.9, 'cukor': 8.4, 'vitamin_c': 6.6,
        'leiras': 'Lágyhúsú, illatos gyümölcs – A- és C-vitaminban gazdag.',
    },
    'meggy': {
        'nev': 'Meggy 🍒', 'kaloria': 50, 'protein': 1.0, 'cukor': 8.5, 'vitamin_c': 10.0,
        'leiras': 'Savanykás bogyós gyümölcs – antioxidáns és gyulladáscsökkentő.',
    },
    'korte': {
        'nev': 'Körte 🍐', 'kaloria': 57, 'protein': 0.4, 'cukor': 9.8, 'vitamin_c': 4.3,
        'leiras': 'Lágy, édes gyümölcs – rostokban és folátban gazdag.',
    },
}


def allowed_file(filename):
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS


def check_rot(pixels):
    """Rothadás észlelése barna/penészes pixelek alapján (Pillow-alapú)."""
    rot_count = 0
    total_valid = 0
    for r, g, b in pixels:
        h, s, v = colorsys.rgb_to_hsv(r / 255.0, g / 255.0, b / 255.0)
        h_deg = h * 360
        if v < 0.12 or (s < 0.08 and v > 0.85):
            continue
        total_valid += 1
        is_brown      = (15 <= h_deg <= 38)  and (0.25 <= s <= 0.85) and (0.15 <= v <= 0.65)
        is_dark_brown = (10 <= h_deg <= 40)  and s > 0.20 and v < 0.35
        is_mold       = (160 <= h_deg <= 260) and (0.08 <= s <= 0.45) and (0.20 <= v <= 0.70)
        if is_brown or is_dark_brown or is_mold:
            rot_count += 1
    if total_valid == 0:
        return False, 0.0
    rot_ratio = rot_count / total_valid
    return rot_ratio > 0.20, rot_ratio


def rot_severity(rot_ratio):
    if rot_ratio > 0.65:
        return 'erősen_rothadt'
    elif rot_ratio > 0.40:
        return 'közepesen_rothadt'
    return 'enyhén_rothadt'


def predict_fruit_gemini(img_path):
    """Gyümölcs felismerése az új google-genai SDK-val."""
    if not GEMINI_API_KEY:
        return None, 0.0, 'NO_API_KEY'

    try:
        from google import genai
        from google.genai import types

        client = genai.Client(api_key=GEMINI_API_KEY)

        with open(img_path, 'rb') as f:
            img_bytes = f.read()

        ext = img_path.rsplit('.', 1)[-1].lower()
        mime_map = {'jpg': 'image/jpeg', 'jpeg': 'image/jpeg',
                    'png': 'image/png', 'gif': 'image/gif', 'webp': 'image/webp'}
        mime_type = mime_map.get(ext, 'image/jpeg')

        fruit_keys = ', '.join(NUTRITION_DATA.keys())
        prompt = (
            f"Look at this image and identify the fruit shown.\n"
            f"Reply with ONLY one word from this exact list: {fruit_keys}\n"
            f"If none match, reply: ismeretlen\n"
            f"Write nothing else – only the single word from the list!"
        )

        response = client.models.generate_content(
            model='gemini-2.0-flash',
            contents=[
                types.Part.from_bytes(data=img_bytes, mime_type=mime_type),
                prompt,
            ],
        )

        raw = response.text.strip().lower()

        for key in NUTRITION_DATA:
            if key in raw:
                return key, 0.97, 'OK'

        return 'ismeretlen', 0.0, 'OK'

    except Exception as e:
        err = str(e)
        if 'API_KEY' in err.upper() or 'api key' in err.lower() or 'invalid' in err.lower():
            return None, 0.0, 'INVALID_KEY'
        if 'quota' in err.lower() or '429' in err:
            return None, 0.0, 'QUOTA'
        return None, 0.0, f'HIBA: {err}'


def predict_fruit(img_path):
    """Gyümölcs felismerése (Gemini AI) + rothadásvizsgálat (Pillow)."""
    img = Image.open(img_path).convert('RGB')
    small = img.resize((150, 150))
    pixels = list(small.getdata())

    is_rotten, rot_ratio = check_rot(pixels)
    fruit_key, confidence, status = predict_fruit_gemini(img_path)

    return fruit_key, confidence, is_rotten, rot_ratio, status


# ── Flask routes ─────────────────────────────────────────────────────────────

@app.route('/')
def index():
    fruits = [{'key': k, 'nev': v['nev']} for k, v in NUTRITION_DATA.items()]
    api_configured = bool(GEMINI_API_KEY)
    return render_template('index.html', fruits=fruits, api_configured=api_configured)


@app.route('/api-status')
def api_status():
    return jsonify({'configured': bool(GEMINI_API_KEY)})


@app.route('/upload', methods=['POST'])
def upload_file():
    if 'file' not in request.files:
        return jsonify({'error': 'Nincs fájl kiválasztva!'}), 400
    file = request.files['file']
    if file.filename == '':
        return jsonify({'error': 'Nincs fájl kiválasztva!'}), 400
    if not allowed_file(file.filename):
        return jsonify({'error': 'Nem támogatott formátum! Használj PNG, JPG vagy JPEG képet.'}), 400

    os.makedirs(app.config['UPLOAD_FOLDER'], exist_ok=True)
    filename = secure_filename(file.filename)
    filepath = os.path.join(app.config['UPLOAD_FOLDER'], filename)
    file.save(filepath)

    fruit_type, confidence, is_rotten, rot_ratio, status = predict_fruit(filepath)

    if status == 'NO_API_KEY':
        return jsonify({
            'success': False,
            'error_code': 'NO_API_KEY',
            'message': 'Nincs Gemini API kulcs! Hozd létre a .env fájlt: GEMINI_API_KEY=a_te_kulcsod',
        }), 503

    if status == 'INVALID_KEY':
        return jsonify({
            'success': False,
            'error_code': 'INVALID_KEY',
            'message': 'Érvénytelen Gemini API kulcs! Ellenőrizd a .env fájlt.',
        }), 401

    if status == 'QUOTA':
        return jsonify({
            'success': False,
            'error_code': 'QUOTA',
            'message': 'Gemini API napi limit elérve. Próbáld holnap!',
        }), 429

    if status != 'OK':
        return jsonify({
            'success': False,
            'error_code': 'API_ERROR',
            'message': f'API hiba: {status}',
        }), 500

    if fruit_type is None or fruit_type == 'ismeretlen':
        return jsonify({
            'success': False,
            'message': 'Nem sikerült felismerni a gyümölcsöt. Próbálj egyértelmű, jól megvilágított képet!',
        })

    nutrition = NUTRITION_DATA[fruit_type]

    rot_info = None
    if is_rotten:
        rot_info = {
            'rothadt': True,
            'arany': round(rot_ratio * 100, 1),
            'sulyossag': rot_severity(rot_ratio),
        }

    return jsonify({
        'success': True,
        'fruit': fruit_type,
        'fruit_nev': nutrition['nev'],
        'confidence': round(confidence * 100, 1),
        'leiras': nutrition['leiras'],
        'rot': rot_info,
        'nutrition': {
            'kaloria':   nutrition['kaloria'],
            'protein':   nutrition['protein'],
            'cukor':     nutrition['cukor'],
            'vitamin_c': nutrition['vitamin_c'],
        },
        'image_path': '/' + filepath.replace('\\', '/'),
    })


if __name__ == '__main__':
    os.makedirs('static/uploads', exist_ok=True)
    print("🍎 Gyümölcsfelismerő alkalmazás indítása...")
    print(f"🤖 Gemini API: {'✅ konfigurálva' if GEMINI_API_KEY else '❌ NINCS .env fájl – lásd README!'}")
    print("📱 Nyisd meg: http://localhost:5000")
    app.run(debug=True, port=5000)
