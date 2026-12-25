"""Streamlit arayuzu: Yemekhane Talep Tahmin Paneli.

Calistirma:  streamlit run uygulama.py
"""
from datetime import date, timedelta

import matplotlib.pyplot as plt
import pandas as pd
import streamlit as st

import config
from model_egitici import ModelEgitici, ozellik_hazirla
from tahminci import Tahminci
from takvim import yemekhane_acik_mi
from veri_uretici import VeriUretici

def sonraki_acik_gun(baslangic: date) -> date:
    """Verilen tarihten sonraki ilk yemekhane acik gununu bulur."""
    gun = baslangic + timedelta(days=1)
    while not yemekhane_acik_mi(gun):
        gun += timedelta(days=1)
    return gun


GUN_ADLARI = ["Pazartesi", "Salı", "Çarşamba", "Perşembe", "Cuma", "Cumartesi", "Pazar"]

st.set_page_config(page_title="Yemekhane Talep Tahmin Paneli", page_icon="🍽️", layout="wide")


@st.cache_data
def veriyi_yukle() -> pd.DataFrame:
    """Veri yoksa otomatik uretir, varsa diskten okur."""
    if not config.VERI_DOSYASI.exists():
        VeriUretici().kaydet()
    return pd.read_csv(config.VERI_DOSYASI, parse_dates=["tarih"])


@st.cache_resource
def tahminciyi_yukle() -> Tahminci:
    """Model yoksa ilk acilista egitir; sonra bellekte tutar."""
    if not config.MODEL_DOSYASI.exists():
        veriyi_yukle()
        ModelEgitici().egit_ve_kiyasla()
    return Tahminci()


df = veriyi_yukle()
tahminci = tahminciyi_yukle()

st.title("🍽️ Yemekhane Talep Tahmin Paneli")
st.caption(f"Aktif model: **{tahminci.model_adi}** • Veri: {len(df)} günlük kayıt")

sekme_genel, sekme_model, sekme_tahmin, sekme_plan = st.tabs(
    ["📊 Genel Bakış", "🤖 Model Karşılaştırma", "🔮 Tahmin Yap", "📅 Haftalık Plan"])

# ---------------------------------------------------------------- Genel bakış
with sekme_genel:
    c1, c2, c3, c4 = st.columns(4)
    c1.metric("Ortalama günlük talep", f"{df['talep'].mean():.0f}")
    c2.metric("En yüksek talep", f"{df['talep'].max()}")
    c3.metric("En düşük talep", f"{df['talep'].min()}")
    c4.metric("Kayıt sayısı", f"{len(df)}")

    st.subheader("Zaman içinde günlük talep")
    st.line_chart(df.set_index("tarih")["talep"])

    sol, sag = st.columns(2)
    with sol:
        st.subheader("Haftanın gününe göre ortalama")
        gun_ort = df.groupby("hafta_gunu")["talep"].mean()
        gun_ort.index = [GUN_ADLARI[i] for i in gun_ort.index]
        st.bar_chart(gun_ort)
    with sag:
        st.subheader("Menüye göre ortalama")
        st.bar_chart(df.groupby("menu")["talep"].mean())

# ---------------------------------------------------------- Model karşılaştırma
with sekme_model:
    st.subheader("Model performansları (test seti)")
    if config.METRIK_DOSYASI.exists():
        metrikler = pd.read_csv(config.METRIK_DOSYASI)
        st.dataframe(metrikler, width="stretch", hide_index=True)
        st.caption("MAE: ortalama mutlak hata (porsiyon) • RMSE: büyük hatalara duyarlı hata • "
                   "R²: modelin varyansı açıklama oranı (1'e yakın iyi)")
        st.bar_chart(metrikler.set_index("Model")[["MAE", "RMSE"]])

    st.subheader("Özellik önem düzeyleri")
    if hasattr(tahminci.model, "feature_importances_"):
        onem = pd.Series(tahminci.model.feature_importances_,
                         index=tahminci.sutunlar).sort_values()
        fig, ax = plt.subplots(figsize=(7, 4))
        onem.plot.barh(ax=ax, color="#2a7de1")
        ax.set_xlabel("Önem")
        st.pyplot(fig)
    else:
        st.info("Aktif model özellik önemi sunmuyor.")

# ------------------------------------------------------------------ Tahmin yap
with sekme_tahmin:
    st.subheader("Tek gün için tahmin")
    a, b = st.columns(2)
    with a:
        tarih = st.date_input("Tarih", value=sonraki_acik_gun(date.today()))
        menu = st.selectbox("Menü", config.MENULER)
    with b:
        sicaklik = st.slider("Tahmini sıcaklık (°C)", -5, 40, 18)
        yagmur = st.checkbox("Yağmur bekleniyor")

    if st.button("Tahmin et", type="primary"):
        try:
            s = tahminci.tahmin_et(tarih, menu, sicaklik, yagmur)
            m1, m2, m3 = st.columns(3)
            m1.metric("Tahmini talep", f"{s['tahmin']} porsiyon")
            m2.metric("%95 güven aralığı", f"{s['alt_sinir']} – {s['ust_sinir']}")
            m3.metric("Önerilen hazırlık", f"{s['onerilen_hazirlik']} porsiyon")
            if s["sinav_haftasi"]:
                st.info("📚 Seçilen tarih sınav haftasında: talep normalden yüksek olabilir.")
            if s["tatil_donemi"]:
                st.warning("🏖️ Seçilen tarih tatil döneminde: kampüs yoğunluğu düşük.")
        except ValueError as hata:
            st.error(str(hata))

# ---------------------------------------------------------------- Haftalık plan
with sekme_plan:
    st.subheader("Önümüzdeki iş günleri için hazırlık planı")
    p1, p2 = st.columns(2)
    with p1:
        baslangic = st.date_input("Başlangıç tarihi", value=date.today(), key="plan_tarih")
        gun_sayisi = st.slider("Kaç iş günü?", 3, 20, 5)
    with p2:
        secili = st.multiselect("Menü sırası (döngüsel)", config.MENULER,
                                default=["Tavuk", "Et", "Balık", "Vejetaryen", "Makarna"])
        plan_sicaklik = st.slider("Ortalama sıcaklık (°C)", -5, 40, 18, key="plan_sic")
    if secili:
        plan = tahminci.haftalik_plan(baslangic, gun_sayisi, secili, plan_sicaklik, False)
        st.dataframe(plan, width="stretch", hide_index=True)
        st.bar_chart(plan.set_index("Tarih")[["Tahmin", "Önerilen Hazırlık"]])
        st.download_button("Planı CSV olarak indir",
                           plan.to_csv(index=False).encode("utf-8-sig"),
                           file_name="haftalik_plan.csv", mime="text/csv")
    else:
        st.warning("En az bir menü seçin.")
