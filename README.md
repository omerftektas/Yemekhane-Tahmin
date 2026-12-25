# Yemekhane Talep Tahmin Paneli

Üniversite yemekhanesinde günlük porsiyon talebini tahmin etmek için geliştirilmiş, Python ve Streamlit tabanlı makine öğrenmesi uygulaması.

## Özellikler
- Takvim, sınav haftası, tatil, hava durumu ve menü değişkenlerini kullanan sentetik veri üretimi
- Doğrusal Regresyon, Random Forest ve Gradient Boosting modellerinin karşılaştırılması
- Zaman sıralı eğitim/test ayrımı
- MAE, RMSE ve R² değerlendirme metrikleri
- Tahmin için güven aralığı ve güvenlik payı
- Haftalık hazırlık planı ve CSV çıktısı
- Birim testleri

## Kurulum

Python 3.11 veya üzeri önerilir.

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
pip install -r requirements.txt
```

## Kullanım

Proje klasöründe:

```powershell
python egit.py
streamlit run uygulama.py
```

Testleri çalıştırmak için:

```powershell
python -m unittest test_proje -v
```

## Dosya yapısı

| Dosya | Açıklama |
|---|---|
| `config.py` | Proje sabitleri ve dosya yolları |
| `takvim.py` | Takvim, tatil ve sınav haftası özellikleri |
| `veri_uretici.py` | Sentetik veri üretimi |
| `model_egitici.py` | Modellerin eğitimi ve karşılaştırılması |
| `tahminci.py` | Tahmin ve hazırlık planı |
| `egit.py` | Eğitim komut satırı akışı |
| `uygulama.py` | Streamlit arayüzü |
| `test_proje.py` | Birim testleri |
| `veri/` | Örnek sentetik veri |
| `model/` | Eğitilmiş model ve karşılaştırma sonuçları |

## Teknolojiler
Python, Streamlit, Pandas, scikit-learn, Matplotlib ve Joblib.

> Bu proje eğitim ve demonstrasyon amacıyla geliştirilmiştir. Gerçek yemekhane operasyonlarında kullanılmadan önce gerçek verilerle doğrulanması gerekir.
