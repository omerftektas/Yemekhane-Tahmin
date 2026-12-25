"""Proje genelinde kullanilan sabitler ve dosya yollari."""
from pathlib import Path

KOK_DIZIN = Path(__file__).resolve().parent
VERI_DIZINI = KOK_DIZIN / "veri"
MODEL_DIZINI = KOK_DIZIN / "model"

VERI_DOSYASI = VERI_DIZINI / "yemekhane_verisi.csv"
MODEL_DOSYASI = MODEL_DIZINI / "en_iyi_model.joblib"
METRIK_DOSYASI = MODEL_DIZINI / "model_karsilastirma.csv"

# Veri uretimi
BASLANGIC_TARIHI = "2023-09-01"
BITIS_TARIHI = "2025-12-31"
RASTGELE_TOHUM = 42

# Menu tipleri
MENULER = ["Tavuk", "Et", "Balık", "Vejetaryen", "Makarna"]

# Test seti orani (zaman sirasina gore son kisim test olur)
TEST_ORANI = 0.2

# Tahmine eklenecek guvenlik payi (israfi azaltmak ve eksik yemegi onlemek icin)
GUVENLIK_PAYI = 0.05
