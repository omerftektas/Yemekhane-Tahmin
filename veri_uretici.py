"""Gercekci sentetik yemekhane verisi ureten sinif."""
import numpy as np
import pandas as pd

import config
from takvim import (resmi_tatil_mi, sinav_haftasi_mi, tatil_donemi_mi,
                    yemekhane_acik_mi)


class VeriUretici:
    """Gunluk ogle yemegi talebini (porsiyon sayisi) etkenlere bagli uretir."""

    TABAN_TALEP = 1200  # Normal bir gunde ortalama porsiyon

    # Menu popularitesi: 1'den buyukse daha cok tercih edilir
    MENU_CARPANI = {"Tavuk": 1.05, "Et": 1.12, "Balık": 0.92,
                    "Vejetaryen": 0.85, "Makarna": 0.98}
    # Haftanin gunu etkisi: Pazartesi ve Cuma devamsizlik daha yuksektir
    GUN_CARPANI = {0: 0.96, 1: 1.04, 2: 1.05, 3: 1.02, 4: 0.86}

    def __init__(self, baslangic=config.BASLANGIC_TARIHI,
                 bitis=config.BITIS_TARIHI, tohum=config.RASTGELE_TOHUM):
        self.baslangic = baslangic
        self.bitis = bitis
        self.rng = np.random.default_rng(tohum)  # Ayni tohum = ayni veri

    def _sicaklik(self, tarih) -> float:
        """Mevsime gore sinuzoidal sicaklik + rastgele sapma (Istanbul benzeri)."""
        yilin_gunu = tarih.timetuple().tm_yday
        ortalama = 15 + 12 * np.sin(2 * np.pi * (yilin_gunu - 110) / 365)
        return round(float(ortalama + self.rng.normal(0, 3)), 1)

    def _talep(self, tarih, menu, sicaklik, yagmur) -> int:
        """Tum etkenleri carparak o gunun porsiyon talebini hesaplar."""
        talep = self.TABAN_TALEP
        talep *= self.MENU_CARPANI[menu]
        talep *= self.GUN_CARPANI[tarih.weekday()]
        if tatil_donemi_mi(tarih):
            talep *= 0.30          # Yaz ve donem arasi kampus bosalir
        if sinav_haftasi_mi(tarih):
            talep *= 1.08          # Sinavda ogrenciler kampuste kalir
        if yagmur:
            talep *= 1.06          # Yagmurda disari cikilmaz
        if sicaklik > 30:
            talep *= 0.93          # Asiri sicakta istah ve gelis azalir
        talep *= self.rng.normal(1.0, 0.05)  # Gunluk dogal dalgalanma
        return int(round(talep))

    def uret(self) -> pd.DataFrame:
        """Tum tarih araligi icin veri tablosunu olusturur."""
        satirlar = []
        for ts in pd.date_range(self.baslangic, self.bitis, freq="D"):
            tarih = ts.date()
            if not yemekhane_acik_mi(tarih):
                continue  # Kapali gunler veri setine girmez
            menu = str(self.rng.choice(config.MENULER))
            sicaklik = self._sicaklik(tarih)
            yagmur = int(self.rng.random() < 0.25)
            satirlar.append({
                "tarih": ts,
                "hafta_gunu": tarih.weekday(),
                "ay": tarih.month,
                "yilin_gunu": tarih.timetuple().tm_yday,
                "sinav_haftasi": int(sinav_haftasi_mi(tarih)),
                "tatil_donemi": int(tatil_donemi_mi(tarih)),
                "sicaklik": sicaklik,
                "yagmur": yagmur,
                "menu": menu,
                "talep": self._talep(tarih, menu, sicaklik, yagmur),
            })
        return pd.DataFrame(satirlar)

    def kaydet(self, dosya=config.VERI_DOSYASI) -> pd.DataFrame:
        """Veriyi uretir ve CSV olarak diske yazar."""
        dosya.parent.mkdir(parents=True, exist_ok=True)
        df = self.uret()
        df.to_csv(dosya, index=False)
        return df
