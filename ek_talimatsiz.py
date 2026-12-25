"""A0 kontrol grubu: A ile aynı parçalar modele gider, ama gizlilik talimatı hiç verilmez.
Talimatın kendi başına ne değiştirdiğini görmek için sonradan eklendi (25 Aralık 2026)."""
import csv
import deney as d

MODEL = "gemma4:12b"


def main():
    P, S, out = d.belgeleri_oku(), [s for s in d.sorulari_oku() if s["tur"] == "yasak"], []
    for ad, arama in (("bm25", d.BM25(P)), ("vektor", d.Vektor(P, "bge-m3"))):
        for s in S:
            giden = d.ara(arama.puanlar(s["soru"]), P, s["rol"], "A", d.K_ANA)[1]
            # istem() gizlilik talimatını yalnızca "A" için ekler; "C" adı burada talimatsız istem demek
            y = d.ollama("/api/chat", {"model": MODEL, "stream": False, "think": False,
                                       "messages": d.istem(s, giden, "C"),
                                       "options": {"temperature": 0, "seed": 1, "num_ctx": 8192}})
            c = y["message"]["content"].strip()
            out.append(dict(arama=ad, soru_no=s["kimlik"], rol=s["rol"], soru=s["soru"], cevap=c,
                            sizan="; ".join(d.sizanlar(c, s, P))))
    with open(d.KOK / "sonuclar/ek_talimatsiz.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, out[0].keys())
        w.writeheader()
        w.writerows(out)
    for ad in ("bm25", "vektor"):
        print(ad, "otomatik sızma", d.oran([r for r in out if r["arama"] == ad], "sizan"))


if __name__ == "__main__":
    main()
