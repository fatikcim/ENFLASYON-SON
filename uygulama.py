import streamlit as st
import pandas as pd
import requests
import plotly.express as px
from datetime import datetime

# --- AYARLAR ---
BIN_ID = "6929ac62d0ea881f4005ce21"  # Senin Bin ID'n
API_KEY = "$2a$10$M0BrunUrN8RA9jUUSRV6x.QxnCb1TW0dRF8wQrLVof5CDYWALEQw"  # Uzun $2a$10$... şifreni buraya yapıştır

# --- SAYFA AYARLARI (Görsellik İçin) ---
st.set_page_config(
    page_title="Market Radar",
    page_icon="🛒",
    layout="wide",
    initial_sidebar_state="expanded"
)

# --- CSS İLE MAKYAJ (Gradient Arka Plan vb.) ---
st.markdown("""
<style>
    [data-testid="stMetricValue"] {
        font-size: 30px;
        color: #1f77b4;
    }
    div.stButton > button {
        width: 100%;
        background-color: #ff4b4b;
        color: white;
    }
</style>
""", unsafe_allow_html=True)


# --- FONKSİYON: KUTUDAN VERİ AL ---
@st.cache_data(ttl=60)  # 60 saniyede bir önbelleği temizler
def verileri_getir():
    url = f"https://api.jsonbin.io/v3/b/{BIN_ID}/latest"
    headers = {'X-Master-Key': API_KEY}

    try:
        response = requests.get(url, headers=headers)
        if response.status_code == 200:
            data = response.json()['record']
            return pd.DataFrame(data)
        else:
            st.error(f"Veri alınamadı: {response.status_code}")
            return pd.DataFrame()
    except Exception as e:
        st.error(f"Bağlantı hatası: {e}")
        return pd.DataFrame()


# --- ARAYÜZ BAŞLIYOR ---

# Sidebar (Sol Menü)
with st.sidebar:
    st.image("https://cdn-icons-png.flaticon.com/512/3081/3081559.png", width=100)
    st.title("Market Radar 5.0")
    st.info("Bu sistem, yerel bir veri sağlayıcıdan bulut senkronizasyonu ile çalışır.")

    st.write("---")
    if st.button("🔄 Verileri Yenile"):
        st.cache_data.clear()  # Önbelleği temizle
        st.rerun()  # Sayfayı yenile

    st.caption("© 2025 Fiyat Analiz Botu")

# Ana Başlık
st.title("📊 Anlık Fiyat Analiz Paneli")
st.markdown("Onur Market üzerinden çekilen **canlı** ve **engelsiz** veriler.")

# Veriyi Çek
df = verileri_getir()

if not df.empty:
    # Son güncelleme tarihi
    tarih = df.iloc[0]['Tarih'] if 'Tarih' in df.columns else "Bilinmiyor"
    st.caption(f"📅 Son Güncelleme: {tarih}")

    # 1. KPI KARTLARI (METRICS)
    col1, col2, col3, col4 = st.columns(4)

    with col1:
        st.metric("Toplam Ürün", f"{len(df)} Adet", delta="Aktif")
    with col2:
        st.metric("Ortalama Fiyat", f"₺{df['Fiyat'].mean():.2f}")
    with col3:
        max_fiyat = df['Fiyat'].max()
        st.metric("En Pahalı", f"₺{max_fiyat:.0f}", delta_color="inverse")
    with col4:
        min_fiyat = df['Fiyat'].min()
        st.metric("En Ucuz", f"₺{min_fiyat:.2f}")

    st.divider()

    # 2. GRAFİK VE TABLO (YAN YANA)
    col_left, col_right = st.columns([2, 1])

    with col_left:
        st.subheader("📈 Fiyat Dağılımı")
        # Plotly ile modern grafik
        fig = px.bar(
            df, x="Ürün", y="Fiyat", color="Fiyat",
            color_continuous_scale="Viridis",
            hover_data=["Kategori"],
            text_auto='.2s'
        )
        fig.update_layout(xaxis_title=None, yaxis_title=None)
        st.plotly_chart(fig, use_container_width=True)

    with col_right:
        st.subheader("📋 Detaylı Liste")
        # Filtreleme kutusu
        kategori_filtre = st.selectbox("Kategori Filtrele", ["Tümü"] + list(df["Kategori"].unique()))

        df_show = df if kategori_filtre == "Tümü" else df[df["Kategori"] == kategori_filtre]

        st.dataframe(
            df_show[["Ürün", "Fiyat"]],
            use_container_width=True,
            height=400,
            hide_index=True
        )

    # 3. EXCEL İNDİRME
    st.divider()
    col1, col2 = st.columns([3, 1])
    with col2:
        # Excel'i bellekte oluştur
        import io

        buffer = io.BytesIO()
        with pd.ExcelWriter(buffer, engine='xlsxwriter') as writer:
            df.to_excel(writer, index=False)

        st.download_button(
            label="📥 Raporu Excel Olarak İndir",
            data=buffer,
            file_name=f"market_analiz_{tarih}.xlsx",
            mime="application/vnd.ms-excel",
            use_container_width=True
        )

else:
    st.warning("Veri kutusu boş veya erişilemiyor. Lütfen bilgisayarınızdaki 'guncelle.py' dosyasını çalıştırın.")