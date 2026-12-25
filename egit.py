"""Komut satiri: veriyi uretir, modelleri egitir ve sonuclari ekrana yazar."""
import config
from model_egitici import ModelEgitici
from veri_uretici import VeriUretici


def main():
    print("1) Sentetik veri uretiliyor...")
    df = VeriUretici().kaydet()
    print(f"   {len(df)} satir uretildi -> {config.VERI_DOSYASI.name}")

    print("2) Modeller egitiliyor ve karsilastiriliyor...")
    tablo = ModelEgitici().egit_ve_kiyasla()
    print(tablo.to_string(index=False))

    print(f"3) En iyi model kaydedildi -> {config.MODEL_DOSYASI.name}")


if __name__ == "__main__":
    main()
