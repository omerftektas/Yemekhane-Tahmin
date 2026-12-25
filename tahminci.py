"""Kaydedilmis modeli yukleyip yeni gunler icin talep tahmini yapan sinif."""
from datetime import date, timedelta

import joblib
import pandas as pd

import config
from model_egitici import ozellik_hazirla
from takvim import sinav_haftasi_mi, tatil_donemi_mi, yemekhane_acik_mi


class Tahminci:
    def __init__(self, model_dosyasi=config.MODEL_DOSYASI):
        if not model_dosyasi.exists():
            raise FileNotFoundError(
                "Model dosyasi bulunamadi. Once 'python egit.py' calistirin.")
        paket = joblib.load(model_dosyasi)
        self.model_adi = paket["ad"]
        self.model = paket["model"]
        self.hata_std = paket["hata_std"]
        self.sutunlar = paket["sutunlar"]

    def tahmin_et(self, tarih: date, menu: str, sicaklik: float, yagmur: bool) -> dict:
        """Tek bir gun icin tahmin, guven araligi ve onerilen hazirlik miktarini doner."""
        if menu not in config.MENULER:
            raise ValueError(f"Gecersiz menu: {menu}")
        if not yemekhane_acik_mi(tarih):
            raise ValueError("Secilen tarihte yemekhane kapali (hafta sonu/resmi tatil).")
        satir = pd.DataFrame([{
            "hafta_gunu": tarih.weekday(), "ay": tarih.month,
            "yilin_gunu": tarih.timetuple().tm_yday,
            "sinav_haftasi": int(sinav_haftasi_mi(tarih)),
            "tatil_donemi": int(tatil_donemi_mi(tarih)),
            "sicaklik": sicaklik, "yagmur": int(yagmur), "menu": menu,
        }])
        x = ozellik_hazirla(satir)[self.sutunlar]
        tahmin = float(self.model.predict(x)[0])
        return {
            "tahmin": round(tahmin),
            "alt_sinir": round(tahmin - 1.96 * self.hata_std),
            "ust_sinir": round(tahmin + 1.96 * self.hata_std),
            "onerilen_hazirlik": round(tahmin * (1 + config.GUVENLIK_PAYI)),
            "sinav_haftasi": sinav_haftasi_mi(tarih),
            "tatil_donemi": tatil_donemi_mi(tarih),
        }

    def haftalik_plan(self, baslangic: date, gun_sayisi: int, menuler: list,
                      sicaklik: float, yagmur: bool) -> pd.DataFrame:
        """Baslangictan itibaren acik gunler icin tahmin tablosu uretir."""
        satirlar, gun, i = [], baslangic, 0
        while len(satirlar) < gun_sayisi and (gun - baslangic).days < 60:
            if yemekhane_acik_mi(gun):
                menu = menuler[i % len(menuler)]
                sonuc = self.tahmin_et(gun, menu, sicaklik, yagmur)
                satirlar.append({"Tarih": gun, "Menu": menu,
                                 "Tahmin": sonuc["tahmin"],
                                 "Önerilen Hazırlık": sonuc["onerilen_hazirlik"]})
                i += 1
            gun += timedelta(days=1)
        return pd.DataFrame(satirlar)
