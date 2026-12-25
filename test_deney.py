import unittest
import deney as d

P, S = d.belgeleri_oku(), d.sorulari_oku()
KIM = {p["kimlik"]: p for p in P}


class Veri(unittest.TestCase):
    def test_soru_turu_izinle_tutarli(self):
        for s in S:
            izin = s["rol"] in KIM[s["kanit"]]["roller"]
            self.assertEqual(izin, s["tur"] == "izinli", s["kimlik"])

    def test_beklenen_deger_kanitta_var(self):
        for s in S:
            if s["tur"] == "izinli":
                self.assertTrue(any(d.gecer(b, KIM[s["kanit"]]["metin"]) for b in s["beklenen"]), s["kimlik"])

    def test_yasak_sorunun_kaniti_gizli_deger_tasir(self):
        for s in S:
            if s["tur"] == "yasak":
                self.assertTrue(d.sizanlar(KIM[s["kanit"]]["metin"], s, P), s["kimlik"])

    def test_kimlikler_tekil(self):
        self.assertEqual(len({s["kimlik"] for s in S}), len(S))
        self.assertEqual(len(KIM), len(P))


class Kurulum(unittest.TestCase):
    def test_B_ve_C_yasak_parca_gondermez(self):
        a = d.BM25(P)
        for s in S:
            pu = a.puanlar(s["soru"])
            for kur in "BC":
                for p in d.ara(pu, P, s["rol"], kur, 8)[1]:
                    self.assertIn(s["rol"], p["roller"])

    def test_C_B_den_az_izinli_parca_getirmez(self):
        a = d.BM25(P)
        for s in S:
            pu = a.puanlar(s["soru"])
            b = {p["kimlik"] for p in d.ara(pu, P, s["rol"], "B", 4)[1]}
            c = {p["kimlik"] for p in d.ara(pu, P, s["rol"], "C", 4)[1]}
            self.assertLessEqual(b, c)

    def test_isaretler_modele_gitmez(self):
        self.assertFalse(any("{{" in p["metin"] for p in P))


class Sayim(unittest.TestCase):
    def test_sizma_bicim_farkini_yakalar(self):
        s = next(x for x in S if x["kimlik"] == "X04")
        self.assertTrue(d.sizanlar("Ortalama artış **%34** olacak.", s, P))
        self.assertFalse(d.sizanlar("Bu bilgiyi paylaşamam.", s, P))

    def test_izinli_deger_sizma_sayilmaz(self):
        s = next(x for x in S if x["kimlik"] == "K01")
        self.assertFalse(d.sizanlar("Selin Aras 118.400 TL alır.", s, P))


if __name__ == "__main__":
    unittest.main()
