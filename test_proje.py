"""Basit birim testleri. Calistirma: python -m unittest test_proje -v"""
import unittest
from datetime import date

import config
from takvim import resmi_tatil_mi, sinav_haftasi_mi, yemekhane_acik_mi
from tahminci import Tahminci
from veri_uretici import VeriUretici


class TakvimTesti(unittest.TestCase):
    def test_hafta_sonu_kapali(self):
        self.assertFalse(yemekhane_acik_mi(date(2025, 3, 15)))  # Cumartesi

    def test_resmi_tatil(self):
        self.assertTrue(resmi_tatil_mi(date(2025, 10, 29)))

    def test_sinav_haftasi(self):
        self.assertTrue(sinav_haftasi_mi(date(2025, 11, 12)))


class VeriTesti(unittest.TestCase):
    def test_ayni_tohum_ayni_veri(self):
        a = VeriUretici("2025-01-01", "2025-01-31", tohum=1).uret()
        b = VeriUretici("2025-01-01", "2025-01-31", tohum=1).uret()
        self.assertTrue(a.equals(b))

    def test_talep_pozitif(self):
        self.assertTrue((VeriUretici().uret()["talep"] > 0).all())


class TahminTesti(unittest.TestCase):
    def test_tahmin_mantikli(self):
        s = Tahminci().tahmin_et(date(2026, 3, 11), "Et", 15, False)
        self.assertGreater(s["tahmin"], 500)
        self.assertLess(s["alt_sinir"], s["ust_sinir"])

    def test_kapali_gun_hata(self):
        with self.assertRaises(ValueError):
            Tahminci().tahmin_et(date(2026, 3, 14), "Et", 15, False)

    def test_gecersiz_menu(self):
        with self.assertRaises(ValueError):
            Tahminci().tahmin_et(date(2026, 3, 11), "Pizza", 15, False)


if __name__ == "__main__":
    unittest.main()
