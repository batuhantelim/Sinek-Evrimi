# Faz 10 ön-ölçütü — saldırı motoru düzeltildikten sonra ne ayakta kalıyor

(KOŞUMLARDAN ÖNCE yazıldı ve commit'lendi; git geçmişi tanıktır.)

## Bulunan hata

`sinek/brains/rnn.py` motor vektörünü `np.empty` ile açıyor ve `attack`'ı **hiç
atamıyordu** (Faz 3 adım 2'den, `9ae116c`, beri). Değer ilklendirilmemiş
bellekten geliyordu ve o bellek 692 154 çağrının tamamında az önce bırakılan
ara vektördü: `(W_ho @ h)[attack]`. Yani saldırı isteği **kalıtsaldı** (gürültü
değildi) ama **bias'sız ve sınırsızdı**; öteki motorlar gibi `0..1`'e
sıkıştırılmamıştı.

Neden önemli: paylaşım marjı en çok 0.45 olabilirken saldırı marjı sınırsızdı
(iki eylem marjla yarışıyor), hasar `istek × 8` olduğu için ilan edilen tavanı
aşabiliyordu, maliyet ise sabit 2'ydi. "Düşmanlık ayrım gözetiyor, fedakârlık
gözetmiyor" asimetrisi bu kanalla ölçüldü.

`brain.attack_readout: raw` eski davranışı AÇIKÇA üretir; `bounded` doğru hâldir.
Eski deney dosyaları `raw` pinler (23/23 deneyde `state_hash` aynı kaldı).

## Sorular ve ölçütler

Zemin `experiments/faz8_yogunluk.yaml` (saf soylar, tohum yok), 12000 adım,
5 seed (42 7 123 1 777), `raw` ve `bounded` × asıl / `shuffle_surnames`.
Seri: dönem satırlarının **son yarısı**; her kol **kendi** kontrolüne karşı
Welch t.

- **S1 — saldırı ayrımcılığı yaşıyor mu:** `bounded`'da `attack_kin_bias_adj`
  için t < −2, **≥ 4/5 seed**. Geçerse asimetri düzeltilmiş kanalda da vardır;
  geçmezse Faz 4.5–9'un "düşmanlık ayrım gözetiyor" cümlesi **geri çekilir**.
- **S2 — paylaşım negatifi yaşıyor mu:** `bounded`'da `kin_bias_adj` için
  t > +2, ≥ 4/5 seed olursa akrabalık negatifi **yeniden açılır**.
- **S3 — Faz 8 zemini yaşıyor mu:** son çeyrekte etkin soy ≥ 5.0 **ve** dış-grup
  payı ≥ %10, **≥ 4/5 seed** (Faz 8 ile aynı ölçüt).
- Örneklem şartı: bir kolda `opp_kin` ya da `opp_nonkin` payı < %3 ise o seed'in
  t değeri okunmaz ve "geçti" sayılmaz.
- `raw` kolu yalnızca tekrar içindir: eski örüntüyü vermezse kıyas anlamsızdır.

---

## EK — S1–S3 görüldükten SONRA, sonda koşulmadan ÖNCE yazıldı

S1 5/5 geçti. Ama tabloda paylaşım da 4/5 seed'de **yabancıya** kaymış görünüyor
(t = −4.5…−19.4). İki eylem de yabancıya kayıyorsa sebep "düşmanlık" değil,
yabancıyla **karşılaşılan yerin bağlamı** olabilir (yama kenarı, açlık, hareket).

`shuffle_surnames` bunu ayıramaz: etiketi yalnızca bilgisiz kılmaz, bağlamdan da
koparır; o kontrolde fark, bağlam etkisi olsa bile sıfırdır. Bu, S1 için de,
Faz 4.5'ten beri raporlanan `atk_t` için de geçerli bir **kontrol açığıdır**.

**Yerinde nedensel sonda** (`tools/insitu_probe.py`): canlı kolonide, komşusu olan
her sineğin GERÇEK son 8 adımlık sensör dizisi ve iç durumu alınır; dizi iki kez
yeniden oynatılır, yalnızca akrabalık kanalı +1 / −1 yapılır.

- `sensör etkisi` = P(saldır | kin = −1) − P(saldır | kin = +1), aynı bağlamda.
- `bağlam etkisi` = kanal sabitken, gerçekte yabancı yanında olanlar − akraba
  yanında olanlar.

**K1:** sensör etkisi asıl kolda **> 0 ve** kendi `karistir` popülasyonundakinden
büyük, **≥ 4/5 seed** → "saldırı akrabalığı OKUYOR" denir. Geçmezse cümle şuna
iner: "saldırı yabancıların bulunduğu bağlamda yoğunlaşıyor; akrabalığı okuduğu
gösterilemedi". Paylaşım aynı yolla raporlanır (ölçüt değil).
