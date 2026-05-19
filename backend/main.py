import os
import numpy as np
import tensorflow as tf
import uvicorn
from fastapi import FastAPI, File, UploadFile
from io import BytesIO
from PIL import Image

app = FastAPI()

CLASS_NAMES = [
    'Pepper__bell___Bacterial_spot',
    'Pepper__bell___healthy',
    'Potato___Early_blight',
    'Potato___Late_blight',
    'Potato___healthy',
    'Tomato_Bacterial_spot',
    'Tomato_Early_blight',
    'Tomato_Late_blight',
    'Tomato_Leaf_Mold',
    'Tomato_Septoria_leaf_spot',
    'Tomato_Spider_mites_Two_spotted_spider_mite',
    'Tomato__Target_Spot',
    'Tomato__Tomato_YellowLeaf__Curl_Virus',
    'Tomato__Tomato_mosaic_virus',
    'Tomato_healthy'
]

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
MODEL_NAME = "final_bitki_modeli.keras"

PATH_LOCAL = os.path.join(BASE_DIR, MODEL_NAME)
PATH_MODELS_FOLDER = os.path.normpath(os.path.join(BASE_DIR, "..", "models", MODEL_NAME))

MODEL_PATH = PATH_LOCAL if os.path.exists(PATH_LOCAL) else (
    PATH_MODELS_FOLDER if os.path.exists(PATH_MODELS_FOLDER) else None
)

MODEL = None
try:
    if MODEL_PATH:
        print(f"🔍 Eski Model Bulundu: {MODEL_PATH}")
        MODEL = tf.keras.models.load_model(MODEL_PATH, compile=False)
        print(f"✅ BAŞARILI: {MODEL_NAME} yüklendi. (15 Sınıf Modu Aktif)")
    else:
        print(f"❌ HATA: {MODEL_NAME} bulunamadı!")
except Exception as e:
    print(f"❌ KRİTİK HATA: {e}")

@app.post("/predict")
async def predict(file: UploadFile = File(...)):
    if MODEL is None:
        return {"class": "Model Dosyası Eksik!", "conf": 0.0}

    try:
        contents = await file.read()
        image = Image.open(BytesIO(contents)).convert('RGB').resize((224, 224))

        img_array = np.array(image).astype(np.float32)
        img_batch = np.expand_dims(img_array, 0)

        predictions = MODEL.predict(img_batch, verbose=0)
        predicted_index = int(np.argmax(predictions[0]))
        confidence = float(np.max(predictions[0]))

        if predicted_index < len(CLASS_NAMES):
            class_result = CLASS_NAMES[predicted_index]
        else:
            class_result = "Tanimlanamayan Sinif"

        display_name = class_result.replace("___", " ").replace("__", " ").replace("_", " ")

        print(f"📡 TAHMİN: {display_name} (%{confidence * 100:.2f})")
        return {"class": display_name, "conf": confidence}

    except Exception as e:
        print(f"❌ Hata: {e}")
        return {"class": f"İşlem Hatası: {str(e)}", "conf": 0.0}

if __name__ == "__main__":
    uvicorn.run(app, host="127.0.0.1", port=8888)