"""Akademik takvim yardimcilari: tatil, sinav haftasi ve resmi tatil kontrolleri.

Bu fonksiyonlar hem veri uretiminde hem de tahmin ekraninda ortak kullanilir.
"""
from datetime import date

# Sabit resmi tatiller (ay, gun)
RESMI_TATILLER = {(1, 1), (4, 23), (5, 1), (5, 19), (7, 15), (8, 30), (10, 29)}


def resmi_tatil_mi(tarih: date) -> bool:
    """Hafta ici olsa bile yemekhanenin kapali oldugu resmi tatil mi?"""
    return (tarih.month, tarih.day) in RESMI_TATILLER


def tatil_donemi_mi(tarih: date) -> bool:
    """Donem arasi (ocak sonu - subat basi) ve yaz tatili: ogrenci sayisi duser."""
    m, g = tarih.month, tarih.day
    donem_arasi = (m == 1 and g >= 20) or (m == 2 and g <= 7)
    yaz_tatili = (m == 6 and g >= 15) or m in (7, 8) or (m == 9 and g <= 10)
    return donem_arasi or yaz_tatili


def sinav_haftasi_mi(tarih: date) -> bool:
    """Vize ve final haftalarinda ogrenciler kampuste daha cok vakit gecirir."""
    m, g = tarih.month, tarih.day
    vize_guz = (m == 11 and 10 <= g <= 21)
    final_guz = (m == 12 and g >= 29) or (m == 1 and g <= 16)
    vize_bahar = (m == 4 and 7 <= g <= 18)
    final_bahar = (m == 5 and g >= 26) or (m == 6 and g <= 13)
    return vize_guz or final_guz or vize_bahar or final_bahar


def yemekhane_acik_mi(tarih: date) -> bool:
    """Hafta sonlari ve resmi tatillerde yemekhane kapali kabul edilir."""
    return tarih.weekday() < 5 and not resmi_tatil_mi(tarih)
