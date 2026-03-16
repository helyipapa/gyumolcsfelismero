# 🍎 Gyümölcsfelismerő Alkalmazás

Python Flask webalkalmazás, amely mesterséges intelligenciával (MobileNetV2) felismeri a képen látható gyümölcsöt, és megjeleníti a táplálkozási értékeket.

## Funkciók
- 📸 Kép feltöltése (drag & drop vagy kattintással)
- 🤖 AI alapú gyümölcsfelismerés
- 🍎 Alma és 🍌 Banán felismerése
- 📊 Táplálkozási értékek: kalória, protein, cukor, C-vitamin

## Telepítés és indítás

### 1. Python virtuális környezet létrehozása (ajánlott)
```powershell
python -m venv venv
.\venv\Scripts\Activate.ps1
```

### 2. Függőségek telepítése
```powershell
pip install -r requirements.txt
```

### 3. Alkalmazás indítása
```powershell
python app.py
```

### 4. Megnyitás böngészőben
Navigálj a következő címre: [http://localhost:5000](http://localhost:5000)

## Használat
1. Nyisd meg az alkalmazást a böngészőben
2. Töltsd fel egy alma vagy banán képét
3. Kattints a **"Felismerés indítása"** gombra
4. Az alkalmazás megjeleníti a gyümölcs nevét és táplálkozási értékeit

## Technológiák
- **Python 3** – backend
- **Flask** – webes keretrendszer
- **TensorFlow / Keras MobileNetV2** – képfelismerő modell (ImageNet előtanított)
- **PIL / Pillow** – képfeldolgozás
- **HTML/CSS/JS** – reszponzív frontend (sötét téma)
