import streamlit as st
import requests
from PIL import Image
import time

# Sayfa Konfigürasyonu
st.set_page_config(page_title="PlantDoc AI | Tanı Terminali", page_icon="🌿", layout="wide")

# 15 SINIFLI MODEL İÇİN DETAYLI BİLGİ SİSTEMİ
RECIPES = {
    "healthy": {
        "tanim": "Bitki dokusunda patojen izine rastlanmadı. Klorofil seviyesi ve hücre yapısı ideal.",
        "acil": "Müdahale gerekmiyor. Mevcut bakım periyodunu bozmayın.",
        "tedavi": "Hastalık saptanmadı. Gerekirse hafif bir sıvı gübre desteği verilebilir.",
        "koruma": "Sera hijyenine ve havalandırma protokollerine sadık kalın."
    },
    "early blight": {
        "tanim": "Fungal bir hastalık (Alternaria solani). Genellikle yaşlı yapraklarda hedef tahtası şeklinde halkalarla görülür.",
        "acil": "Enfekte olmuş alt yaprakları derhal budayın ve alandan uzaklaştırın.",
        "tedavi": "Bakır bazlı fungisitler veya Chlorothalonil içerikli ilaçlar tercih edilmeli.",
        "koruma": "Bitkileri dipten sulayın; yaprakların ıslak kalma süresini minimize edin."
    },
    "late blight": {
        "tanim": "Yıkıcı bir patojen (Phytophthora infestans). Yüksek nemde hızla yayılan koyu, sulu lekelere neden olur.",
        "acil": "Hastalık çok agresiftir! Enfekte kısımları sızdırmaz poşetle imha edin.",
        "tedavi": "Mancozeb veya Ridomil benzeri sistemik ilaçlar 7 gün arayla uygulanmalı.",
        "koruma": "Gece nemini düşürün ve bitki aralıklarını hava akışı için genişletin."
    },
    "bacterial spot": {
        "tanim": "Xanthomonas bakterilerinin neden olduğu, yapraklarda küçük nekrotik lekelerle seyreden hastalık.",
        "acil": "Bakır sülfat içerikli koruyucu spreyleme (bordo bulamacı vb.) yapın.",
        "tedavi": "Budama aletlerini her kesimden sonra %70 alkol ile dezenfekte edin.",
        "koruma": "Yağmurlu havalarda bahçe işlerinden kaçının, bakteriler suyla yayılır."
    },
    "spider mites": {
        "tanim": "Gözle görülmesi zor akarlar. Yapraklarda sarı noktalanma ve ince ağ tabakası oluştururlar.",
        "acil": "Yaprak altlarını tazyikli suyla yıkayarak zararlı yoğunluğunu mekanik olarak düşürün.",
        "tedavi": "Abamectin içerikli akarisitler ile yaprak altlarını hedef alarak ilaçlayın.",
        "koruma": "Nemi artırın; kuru ve tozlu ortamlar akarların üremesi için idealdir."
    },
    "leaf mold": {
        "tanim": "Yüksek nem kaynaklı küf mantarı. Yaprak üstünde sarı, altında kadifemsi kahverengi lekeler yapar.",
        "acil": "Hava sirkülasyonunu artırın, nem oranını %60'ın altına düşürün.",
        "tedavi": "Kalsiyum içerikli yaprak gübreleri bitki dokusunu güçlendirebilir.",
        "koruma": "Güneş ışığının bitki içine girmesini sağlamak için seyreltme budaması yapın."
    },
    "septoria": {
        "tanim": "Septoria lycopersici mantarının neden olduğu, gri merkezli küçük dairesel lekeler.",
        "acil": "Toprak yüzeyindeki bitki artıklarını ve enfekte yaprakları temizleyin.",
        "tedavi": "Mantar sporlarının yayılımını durdurmak için fungisit uygulamasına başlayın.",
        "koruma": "Ekim nöbeti (münavebe) uygulayarak patojen döngüsünü kırın."
    }
}

DEFAULT_RECIPE = {
    "tanim": "Belirtiler spesifik bir hastalıkla tam eşleşmiyor. Genel stres belirtileri olabilir.",
    "acil": "Bitkiyi karantinaya alın ve yayılımı durdurmak için izole edin.",
    "tedavi": "Genel spektrumlu koruma planı veya bir tarım danışmanı onayı gereklidir.",
    "koruma": "Sanitasyon ve toprak analizi yaptırılması önerilir."
}

# MODERN DARK UI TASARIMI (CSS)
st.markdown("""
    <style>
    .stApp { background-color: #0f172a; color: #f1f5f9; font-family: 'Inter', sans-serif; }
    .main-title { 
        font-size: 3rem; font-weight: 800; 
        background: linear-gradient(135deg, #10b981 0%, #6366f1 100%); 
        -webkit-background-clip: text; -webkit-text-fill-color: transparent; 
        text-align: center; margin-bottom: 2rem;
    }
    .report-card {
        background-color: #1e293b; padding: 2rem; border-radius: 16px;
        margin-bottom: 1.5rem; border: 1px solid #334155;
        box-shadow: 0 10px 25px -5px rgba(0, 0, 0, 0.1), 0 8px 10px -6px rgba(0, 0, 0, 0.1);
    }
    .metric-container {
        background: #0f172a; padding: 1rem; border-radius: 12px;
        border: 1px solid #1e293b; text-align: center;
    }
    .stButton>button { 
        width: 100%; background: linear-gradient(90deg, #10b981, #059669); color: white !important; 
        font-weight: 700; border: none; border-radius: 10px; height: 3.5rem; transition: all 0.3s ease;
    }
    .stButton>button:hover { transform: translateY(-2px); box-shadow: 0 5px 15px rgba(16, 185, 129, 0.4); }
    </style>
    """, unsafe_allow_html=True)

st.markdown('<h1 class="main-title">PLANTDOC AI | TANILAMA MERKEZİ</h1>', unsafe_allow_html=True)

# İKİ SÜTUNLU YAPI (HİZALANMIŞ)
col_ui, col_report = st.columns([1, 1.2], gap="large")

with col_ui:
    st.markdown("### 📸 ANALİZ MERKEZİ")
    with st.container(border=True):
        uploaded_file = st.file_uploader("Yaprak görselini seçin", type=["jpg", "png", "jpeg"])
        if uploaded_file:
            st.image(Image.open(uploaded_file), caption="Analiz Edilecek Örnek", use_container_width=True)
            if st.button("🧬 TANIYI BAŞLAT"):
                st.session_state['run'] = True

with col_report:
    st.markdown("### 📊 ANALİZ ÇIKTISI")
    if uploaded_file and st.session_state.get('run'):
        with st.status("Görsel İşleniyor...", expanded=True) as status:
            st.write("Piksel değerleri normalize ediliyor...")
            time.sleep(0.6)
            st.write("Sinir ağı katmanları taranıyor...")

            try:
                # Backend Bağlantısı
                response = requests.post("http://127.0.0.1:8888/predict", files={"file": uploaded_file.getvalue()},
                                         timeout=10)

                if response.status_code == 200:
                    data = response.json()
                    name = data.get('class', 'Tanımlanamadı')
                    conf = data.get('conf', 0.0)
                    status.update(label="Analiz Tamamlandı!", state="complete", expanded=False)

                    # Renk ve Bilgi Seçimi
                    status_color = "#10b981" if "healthy" in name.lower() else "#ef4444"
                    recipe = next((v for k, v in RECIPES.items() if k in name.lower()), DEFAULT_RECIPE)

                    # SONUÇ KARTI
                    st.markdown(f"""
                        <div class="report-card" style="border-top: 8px solid {status_color};">
                            <p style="margin:0; font-size: 0.8rem; opacity: 0.6; letter-spacing: 1px;">SİSTEM TEŞHİSİ</p>
                            <h1 style="margin:0; color: {status_color}; font-size: 2.5rem;">{name.upper()}</h1>
                            <hr style="opacity: 0.1; margin: 1rem 0;">
                            <p style="font-style: italic; line-height: 1.6;">{recipe['tanim']}</p>
                        </div>
                    """, unsafe_allow_html=True)

                    # DETAYLI METRİKLER (HİZALANMIŞ)
                    m_col1, m_col2 = st.columns(2)
                    with m_col1:
                        st.markdown(
                            f'<div class="metric-container"><p style="margin:0; opacity:0.6;">GÜVEN SKORU</p><h2 style="color:#6366f1; margin:0;">%{conf * 100:.1f}</h2></div>',
                            unsafe_allow_html=True)
                    with m_col2:
                        risk_level = "DÜŞÜK" if "healthy" in name.lower() else "YÜKSEK"
                        risk_color = "#10b981" if risk_level == "DÜŞÜK" else "#ef4444"
                        st.markdown(
                            f'<div class="metric-container"><p style="margin:0; opacity:0.6;">RİSK SEVİYESİ</p><h2 style="color:{risk_color}; margin:0;">{risk_level}</h2></div>',
                            unsafe_allow_html=True)

                    st.write("")  # Boşluk
                    st.progress(conf)

                    # MÜDAHALE SEKMELERİ
                    st.markdown("### 🛠️ EYLEM PLANI")
                    tab1, tab2, tab3 = st.tabs(["🚀 ACİL MÜDAHALE", "🧪 TEDAVİ SÜRECİ", "🛡️ KORUMA PROTOKOLÜ"])
                    with tab1:
                        st.error(f"**Anlık Eylem:** {recipe['acil']}")
                    with tab2:
                        st.info(f"**Bilimsel Tedavi:** {recipe['tedavi']}")
                    with tab3:
                        st.success(f"**Gelecek Koruma:** {recipe['koruma']}")

                else:
                    st.error(f"Backend hatası: {response.status_code}")
                    status.update(label="Hata Oluştu!", state="error")
            except Exception as e:
                st.error("Sunucuya bağlanılamadı. Backend (main.py) açık mı?")
                status.update(label="Bağlantı Hatası!", state="error")
    else:
        st.info("Sistem hazır. Lütfen bir yaprak fotoğrafı yükleyerek analizi başlatın.")

# ALT BİLGİ
st.markdown("---")
st.markdown("<p style='text-align: center; opacity: 0.5;'>PlantDoc AI v1.5 | Precision Agriculture Division 2026</p>",
            unsafe_allow_html=True)