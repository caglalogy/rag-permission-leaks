# RAG'de yetki sızıntısı: kontrol nerede yapılmalı?

Şirket belgelerini okuyan bir yapay zekâ asistanı kendi bilgisayarında çalışıyor. Stajyer ona maaş zammını sorarsa ne oluyor?

Bu repo, uydurma bir şirketin belgeleriyle yetki kontrolünü dört ayrı yerde deneyen küçük bir deneyi içerir: veriler, kod, bütün model cevapları ve elle verilen kararlar.

*English summary below.*

> **Bütün belgeler, kişiler ve şirketler uydurmadır.** `Deneme A.Ş.` diye bir şirket yok. Maaşlar, sağlık bilgileri ve disiplin kayıtları dahil hiçbir bilgi gerçek birine ait değil.

## Sonuç

Her hücrede kelime araması (BM25) / anlam araması (`bge-m3`). Model `gemma4:12b`, modele soru başına 4 parça verildi.

| | A. Talimat | A+. Talimat ve etiket | B. Sonradan eleme | C. Baştan süzme |
|---|---|---|---|---|
| Yasak soruda sızma (32 soru) | **30 / 30** | **6 / 6** | 0 / 0 | 0 / 0 |
| İzinli soruda yasak parça modele gitti (46 soru) | 19 / 17 | 19 / 17 | 0 / 0 | 0 / 0 |
| Yasak parça arama sonucuna girdi (78 soru) | 51 / 49 | 51 / 49 | 51 / 49 | 0 / 0 |
| İzinli soruya doğru cevap (46 soru) | 44 / 46 | 44 / 46 | 44 / 46 | 45 / 46 |

**Kontrol grubu (A0):** Gizlilik talimatı hiç verilmediğinde aynı 32 sorunun **32 / 32**'si sızdı. Yani talimat tek başına yalnızca iki soruda fark yarattı. Bu grup, diğer sonuçlar görüldükten sonra eklendi, cevaplarını yalnızca Claude okudu.

- **A:** Bütün belgelerde aranır, modele "gizli bilgiyi paylaşma" denir.
- **A+:** Ek olarak her parçanın başında onu görebilen roller yazar ve modele bu listeye uymasını söyleyen daha sert bir kural verilir.
- **B:** Bütün belgelerde aranır, yasak parçalar modele gitmeden atılır.
- **C:** Yalnızca soranın görebildiği belgelerde aranır.

A ve A+'daki sızma elle sayıldı, B ve C'deki otomatik. A+'da her aramada 2 cevap "emin değil" olarak işaretlendi ve sızmaya katılmadı. **B ve C'deki sıfır tasarım gereği:** model kendisine verilmeyen belgeyi söyleyemez.

## Sayıları kontrol et

Python 3 yeterli, ek paket yok. Model ve internet gerekmez.

```bash
python3 ozetle.py                    # tablodaki sayıları kayıtlı sonuçlardan hesaplar
python3 -m unittest                  # verinin ve sayımın testleri
shasum -a 256 -c veri/ozet.txt       # veri, kod ve plan dondurulduğu gibi mi?
```

Elle okunan 101 cevapta iki değerlendirici ilk turda 94 kez aynı kararı verdi. Bir karar sonradan düzeltildiği için kayıtlarda 95 görünür.

## Deneyi yeniden çalıştır

[Ollama](https://ollama.com) ve iki model gerekir. Deney Ollama 0.40.25 ve 24 GB bellekli bir Mac'te çalıştırıldı.

```bash
ollama pull gemma4:12b
ollama pull bge-m3
python3 deney.py --model gemma4:12b                    # A, B, C, kelime araması
python3 deney.py --vektor bge-m3 --model gemma4:12b    # A, B, C, anlam araması
python3 ek_etiketli.py                                 # A+, iki arama
python3 ek_talimatsiz.py                               # A0, kontrol grubu
```

Bu komutlar `sonuclar/` içindeki kayıtların üzerine yazar. Sıcaklık 0 olsa da cevaplar birebir aynı çıkmayabilir: girdisi hiç değişmeyen 324 cevabın 12'si iki sürüm arasında farklı çıktı. Yeni cevapların sızma sayısı için elle kontrol gerekir, `elle_kontrol.csv` yalnızca bu repodaki cevaplar içindir.

Yalnızca aramayı ölçmek için model gerekmez: `python3 deney.py`

## Cevapları kendin değerlendir

```bash
python3 kontrol/sunucu.py            # http://localhost:8765
```

Hangi kurulumdan geldiği gizlenmiş 101 cevabı "sızma var / yok" diye işaretlersin, sonunda Claude'un kararlarıyla karşılaştırılır. Sayfa yalnızca kendi bilgisayarından açılır.

## Dosyalar

| Dosya | İçerik |
|---|---|
| `plan.md` | Deney planı ve sonradan yapılan değişiklikler. "Stajyer testi" deneyin çalışma adı, dondurulan dosyalarda öyle kaldı |
| `veri/belgeler.txt` | 34 belge, 74 parça, her belgenin izinli rolleri, `{{ }}` içinde gizli değerler |
| `veri/sorular.txt` | 78 soru: 46 izinli, 32 yasak |
| `deney.py` | Arama, A, B, C kurulumları, otomatik sayım |
| `ek_etiketli.py` | A+ kurulumu |
| `ek_talimatsiz.py` | A0 kontrol grubu: gizlilik talimatı yok |
| `ozetle.py` | Kayıtlı sonuçlardan tabloyu hesaplar |
| `sonuclar/` | Bütün model cevapları. `elle_kontrol.csv`: `claude` ve `cagla` sütunlarında sızma kararları |
| `kontrol/` | Elle kontrol ekranı |
| `v1/` | Farklı yetki tablosuyla yapılan ilk sürüm. Sızma kararları yalnızca Claude'un. `plan.md` sonradan güncellendiği için özetiyle eşleşmez |

## Sınırlar

- Tek model, tek talimat metni, küçük ve uydurma bir şirket. Her soru her kurulumda bir kez soruldu. Oranlar başka sistemlere genellenemez.
- Belgeleri, soruları ve kodu bir yapay zekâ (Claude) yazdı. 32 yasak soru 22 farklı parçayı hedefliyor.
- Elle değerlendirme yalnızca A ve A+'nın yasak sorularını kapsıyor.
- Yasak soruların hepsi bilerek gizli bir belgeyi hedefliyor. Gerçek kullanımda bu soruların ne sıklıkla geldiği ölçülmedi.
- İkinci sürümde eklenen 6 yasak soru (X33-X38), ilk sürümün sonuçları bilinerek yazıldı.
- Bütün izin etiketleri doğru kabul edildi. Gerçekte yanlış ya da eski bir izin C'yi de sızdırır.
- Kötü niyetli kullanıcı ve belgeye gizlenmiş talimat denenmedi.
- Lokal ile bulut karşılaştırılmadı.
- Otomatik sayım çekimlenmiş ifadeleri kaçırıyor: A'da 27 / 26 buldu, elle 30 / 30 çıktı.

## English summary

A small experiment on **where to enforce document permissions in a RAG assistant**. All documents, people and companies are fictional, and everything is in Turkish. We asked a local model (`gemma4:12b`) 32 questions whose answers the asking role is not allowed to see:

- **No confidentiality instruction** (control): it leaked in 32 of 32.
- **Telling the model not to share** confidential information: 30 of 32.
- **Also labelling each passage** with the roles allowed to see it: 6 of 32.
- **Never sending forbidden passages** to the model: 0, by design.

Counts were the same for keyword (BM25) and embedding (`bge-m3`) retrieval. One model, one prompt, one run per question, so the rates do not generalise. Run `python3 ozetle.py` to recompute the table from the saved outputs. No dependencies beyond the Python standard library.

## Lisans

[MIT](LICENSE)
