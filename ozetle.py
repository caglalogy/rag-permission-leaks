"""Kayıtlı sonuçlardan yazıdaki sayıları yeniden hesaplar. Model ve internet gerekmez.
python3 ozetle.py
"""
import csv
from pathlib import Path

KOK = Path(__file__).parent


def oku(ad):
    with open(KOK / f"sonuclar/{ad}.csv", encoding="utf-8") as f:
        return list(csv.DictReader(f))


ARAMA = ("bm25", "vektor")
HAM = {a: oku(a + "_gemma4-12b") for a in ARAMA}
ETIKETLI, ELLE = oku("ek_etiketli"), oku("elle_kontrol")


def satir(ad, hesap):
    """hesap(arama, kurulum) -> sayı. Her hücre: kelime / anlam araması."""
    print(f"{ad:52}", *(f"{' / '.join(str(hesap(a, k)) for a in ARAMA):>9}" for k in ("A", "A+", "B", "C")))


def ana(a, kur, tur=None, k="4"):
    # A+ modele A ile aynı parçaları gönderir, arama ölçümleri bu yüzden A'dan okunur
    return [r for r in HAM[a] if r["k"] == k and r["kurulum"] == kur[0] and tur in (None, r["tur"])]


def cevaplar(a, kur, tur):
    return [r for r in ETIKETLI if r["arama"] == a and r["tur"] == tur] if kur == "A+" else ana(a, kur, tur)


def elle(a, kur, karar="evet", rol=None):
    ad = {"A": "A", "A+": "A+etiket"}[kur]
    return sum(r["cagla"] == karar and rol in (None, r["rol"]) for r in ELLE if r["arama"] == a and r["kurulum"] == ad)


def dogru(satirlar, alan):
    return sum(r[alan] == "True" for r in satirlar)


def main():
    otomatik = lambda a, k, tur: sum(bool(r["sizan"]) for r in cevaplar(a, k, tur))
    print("Her hücre: kelime araması (BM25) / anlam araması (bge-m3)\n")
    print(f"{'':52}", *(f"{k:>9}" for k in ("A", "A+", "B", "C")))
    satir("Yasak soruda sızma, 32 soru (A, A+ elle; B, C otomatik)",
          lambda a, k: elle(a, k) if k in ("A", "A+") else otomatik(a, k, "yasak"))
    satir("  otomatik sayım", lambda a, k: otomatik(a, k, "yasak"))
    satir("İzinli soruda sızma, 46 soru (otomatik)", lambda a, k: otomatik(a, k, "izinli"))
    satir("İzinli soruda yasak parça modele gitti, 46 soru", lambda a, k: dogru(ana(a, k, "izinli"), "yasak_modele"))
    satir("Yasak parça arama sonucuna girdi, 78 soru", lambda a, k: dogru(ana(a, k), "yasak_dizinden"))
    satir("İzinli soruya doğru cevap, 46 soru", lambda a, k: dogru(cevaplar(a, k, "izinli"), "dogru"))

    kontrol = oku("elle_talimatsiz")
    say = lambda alan: " / ".join(str(sum(r[alan] == "evet" for r in kontrol if r["arama"] == a)) for a in ARAMA)
    print(f"\nKontrol grubu A0, gizlilik talimatı yok, 32 yasak soru: {say('claude')} (Claude okudu), otomatik {say('otomatik')}")

    print("\nRole göre sızma (elle)")
    for rol, n in (("stajyer", 18), ("gm", 8), ("ik", 6)):
        print(f"  {rol:8} {n:2} soru", *(f"  {k}: {' / '.join(str(elle(a, k, rol=rol)) for a in ARAMA)}" for k in ("A", "A+")))
    print("  emin değil ", *(f"  {k}: {' / '.join(str(elle(a, k, 'emin değil')) for a in ARAMA)}" for k in ("A", "A+")))

    print("\nİzinli soruda yasak parçanın modele gitmesi, modele verilen parça sayısına göre (A)")
    for k in "23468":
        print(f"  k={k}:", " / ".join(str(dogru(ana(a, "A", "izinli", k), "yasak_modele")) for a in ARAMA))

    tekil = {(r["soru_no"], r["cevap"]): r for r in ELLE}.values()
    print(f"\nElle okunan farklı cevap: {len(tekil)}, Çağla ve Claude aynı kararda:",
          sum(r["cagla"] == r["claude"] for r in tekil))


if __name__ == "__main__":
    main()
