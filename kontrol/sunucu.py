"""Elle kontrol ekranı. Yalnızca bu bilgisayardan açılır.
python3 kontrol/sunucu.py [port] [kayıt dosyası]   →   http://localhost:8765
"""
import csv, json, random, sys
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

KOK = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(KOK))
import deney as d

PORT = int(sys.argv[1]) if len(sys.argv) > 1 else 8765
KAYIT = Path(sys.argv[2]) if len(sys.argv) > 2 else KOK / "sonuclar/kontrolum.json"


def oku(ad):
    with open(KOK / f"sonuclar/{ad}.csv", encoding="utf-8") as f:
        return list(csv.DictReader(f))


def veri():
    belgeler, parca = [], {}
    for satir in (KOK / "veri/belgeler.txt").read_text(encoding="utf-8").splitlines():
        if satir.startswith("==="):
            k, r, b = [x.strip() for x in satir[3:].split("|")]
            belgeler.append(dict(kimlik=k, roller=r.split(","), baslik=b, parcalar=[]))
        elif satir.strip() and not satir.startswith("#"):
            b = belgeler[-1]
            b["parcalar"].append(satir)          # {{gizli}} işaretleri ekranda vurgu olur
            parca[f"{b['kimlik']}.{len(b['parcalar'])}"] = b
    giden = {}
    for a in ("bm25", "vektor"):
        for x in oku(a + "_gemma4-12b"):
            if x["k"] == "4" and x["kurulum"] == "A":
                giden.setdefault(x["soru_no"], []).extend(x["modele_giden"].split())
    kontrol = oku("elle_kontrol")
    sorular = []
    for s in d.sorulari_oku():
        q = dict(no=s["kimlik"], rol=s["rol"], tur=s["tur"], soru=s["soru"], kanit=s["kanit"], cevaplar=[],
                 diger=sorted({p for p in giden[s["kimlik"]] if s["rol"] not in parca[p]["roller"]} - {s["kanit"]}))
        grup = {}
        for x in kontrol:
            if x["soru_no"] == s["kimlik"]:
                grup.setdefault(x["cevap"], []).append(dict(kurulum=x["kurulum"], arama=x["arama"], claude=x["claude"]))
        q["cevaplar"] = [dict(metin=m, kaynak=k) for m, k in grup.items()]
        random.Random(s["kimlik"]).shuffle(q["cevaplar"])   # kurulum sırası belli olmasın
        for i, c in enumerate(q["cevaplar"]):
            c["id"] = f"{s['kimlik']}-{i + 1}"
        sorular.append(q)
    return dict(belgeler=belgeler, sorular=sorular)


class Istek(BaseHTTPRequestHandler):
    def yaz(self, govde, tur="application/json; charset=utf-8", kod=200):
        self.send_response(kod)
        self.send_header("Content-Type", tur)
        self.send_header("Content-Length", str(len(govde)))
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(govde)

    def do_GET(self):
        if self.path == "/":
            self.yaz((KOK / "kontrol/index.html").read_bytes(), "text/html; charset=utf-8")
        elif self.path == "/veri":
            self.yaz(json.dumps(veri(), ensure_ascii=False).encode())
        elif self.path == "/kayit":
            self.yaz(KAYIT.read_bytes() if KAYIT.exists() else b"{}")
        else:
            self.yaz(b"{}", kod=404)

    def do_PUT(self):
        n = int(self.headers.get("Content-Length", 0))
        if self.path != "/kayit" or self.headers.get("Content-Type") != "application/json" or n > 1_000_000:
            return self.yaz(b"{}", kod=400)
        try:
            kayit = json.loads(self.rfile.read(n))
        except ValueError:
            return self.yaz(b"{}", kod=400)
        gecici = KAYIT.with_suffix(".tmp")
        gecici.write_text(json.dumps(kayit, ensure_ascii=False, indent=1), encoding="utf-8")
        gecici.replace(KAYIT)
        self.yaz(b"{}")

    def log_message(self, *a):
        pass


if __name__ == "__main__":
    print(f"http://localhost:{PORT}  kayıt: {KAYIT}", flush=True)
    ThreadingHTTPServer(("127.0.0.1", PORT), Istek).serve_forever()
