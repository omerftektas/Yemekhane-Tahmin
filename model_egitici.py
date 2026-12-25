"""Birden fazla modeli egitip karsilastiran ve en iyisini kaydeden sinif."""
import joblib
import numpy as np
import pandas as pd
from sklearn.ensemble import GradientBoostingRegressor, RandomForestRegressor
from sklearn.linear_model import LinearRegression
from sklearn.metrics import mean_absolute_error, mean_squared_error, r2_score

import config

SAYISAL_OZELLIKLER = ["hafta_gunu", "ay", "yilin_gunu", "sinav_haftasi",
                      "tatil_donemi", "sicaklik", "yagmur"]


def ozellik_hazirla(df: pd.DataFrame) -> pd.DataFrame:
    """Menu sutununu one-hot'a cevirip modelin bekledigi sutunlari uretir.

    Menu listesi sabit oldugundan egitimde ve tahminde ayni sutunlar olusur.
    """
    x = df[SAYISAL_OZELLIKLER].copy()
    for menu in config.MENULER:
        x[f"menu_{menu}"] = (df["menu"] == menu).astype(int)
    return x


class ModelEgitici:
    """Veriyi okur, zamana gore boler, modelleri kiyaslar, en iyisini saklar."""

    def __init__(self, veri_dosyasi=config.VERI_DOSYASI):
        self.df = pd.read_csv(veri_dosyasi, parse_dates=["tarih"])
        self.modeller = {
            "Doğrusal Regresyon": LinearRegression(),
            "Rastgele Orman": RandomForestRegressor(
                n_estimators=200, random_state=config.RASTGELE_TOHUM),
            "Gradient Boosting": GradientBoostingRegressor(
                random_state=config.RASTGELE_TOHUM),
        }
        self.sonuclar = []

    def _bol(self):
        """Zaman serisinde rastgele degil, tarihe gore bolme yapilir (sizinti olmasin)."""
        df = self.df.sort_values("tarih")
        kesim = int(len(df) * (1 - config.TEST_ORANI))
        egitim, test = df.iloc[:kesim], df.iloc[kesim:]
        return (ozellik_hazirla(egitim), egitim["talep"],
                ozellik_hazirla(test), test["talep"])

    def egit_ve_kiyasla(self) -> pd.DataFrame:
        x_e, y_e, x_t, y_t = self._bol()
        en_iyi_ad, en_iyi_model, en_iyi_rmse, en_iyi_std = None, None, np.inf, 0
        for ad, model in self.modeller.items():
            model.fit(x_e, y_e)
            tahmin = model.predict(x_t)
            rmse = float(np.sqrt(mean_squared_error(y_t, tahmin)))
            self.sonuclar.append({
                "Model": ad,
                "MAE": round(mean_absolute_error(y_t, tahmin), 2),
                "RMSE": round(rmse, 2),
                "R2": round(r2_score(y_t, tahmin), 4),
            })
            if rmse < en_iyi_rmse:
                en_iyi_ad, en_iyi_model, en_iyi_rmse = ad, model, rmse
                en_iyi_std = float(np.std(y_t - tahmin))
        self._kaydet(en_iyi_ad, en_iyi_model, en_iyi_std, list(x_e.columns))
        tablo = pd.DataFrame(self.sonuclar).sort_values("RMSE")
        tablo.to_csv(config.METRIK_DOSYASI, index=False)
        return tablo

    @staticmethod
    def _kaydet(ad, model, hata_std, sutunlar):
        config.MODEL_DIZINI.mkdir(parents=True, exist_ok=True)
        joblib.dump({"ad": ad, "model": model, "hata_std": hata_std,
                     "sutunlar": sutunlar}, config.MODEL_DOSYASI)
