# Faz 10 ön-iş — saldırı motoru ilklendirilmemiş bellekten okunuyordu

Ölçüt (koşumlardan önce yazıldı): **[olcut_saldiri.md](olcut_saldiri.md)**

## Hata

`sinek/brains/rnn.py` motor vektörünü `np.empty` ile açıyor, beş motordan
dördünü yazıyor, **`attack`'ı hiç yazmıyordu**. Faz 3 adım 2'den (`9ae116c`)
Faz 9'un sonuna kadar her saldırı kararı bellekte kalan değerden okundu.

O değer rastgele değildi: 692 154 çağrının **tamamında** az önce serbest bırakılan
ara vektördü, `(W_ho @ h)[attack]`. Bu yüzden hiçbir test yakalamadı: koşumlar
deterministikti, saldırı kalıtsaldı ve seçilime yanıt veriyordu. Yanlış olan üç şey:

| | ilan edilen | gerçekte |
|---|---|---|
| aralık | 0..1 | sınırsız (ölçülen en büyük 5.7) |
| bias ağırlığı | var | okunmuyordu |
| vuruş başına hasar | en çok 8 | 39.5'e kadar |

Paylaşım isteği 0..1'e sıkışmışken saldırı isteği sınırsızdı ve iki eylem
**marjla yarışıyor**. Yani "düşmanlık ayrım gözetiyor, fedakârlık gözetmiyor"
asimetrisi eşit olmayan iki kanalla ölçülmüştü.

Tasarım gereği yakalandı: bireysel iz üzerinde çalışırken tek bir ajanın tek bir
vuruşunun ilan edilen tavanı aştığı görüldü. Ortalamalar bunu göstermiyordu.

## Düzeltme

`brain.attack_readout: bounded` (yeni varsayılan) öteki motorlarla aynı okumayı
yapar. `raw` eski davranışı **açıkça** üretir; Faz 3b–9 deney dosyaları onu
pinler ve 23/23 deneyin `state_hash`'i değişmedi. `np.empty` → `np.zeros`, ve
`test_every_motor_is_written` belleği önceden kirletip yazılmayan motoru arar.

## Sonuç: sosyal bulgular ayakta (5 seed, 12000 adım, asıl / karıştırma)

`bounded` motor:

| seed | saldırı `t` | paylaşım `t` | saldırı iç / dış | kontrolde iç / dış | etkin soy | dış-grup payı |
|---|---|---|---|---|---|---|
| 42 | −6.92 | −19.36 | %5.72 / %16.97 | %4.90 / %4.05 | 8.87 | %42.1 |
| 7 | −9.81 | −5.80 | %12.58 / %21.57 | %11.45 / %3.76 | 5.59 | %31.0 |
| 123 | −12.10 | +31.74 | %9.01 / %34.68 | %9.41 / %5.73 | 6.96 | %19.5 |
| 1 | −17.12 | −9.21 | %10.01 / %42.79 | %6.94 / %5.67 | 6.41 | %23.6 |
| 777 | −28.56 | −4.52 | %5.59 / %15.99 | %3.11 / %1.03 | 10.20 | %43.0 |

- **S1 GEÇTİ, 5/5.** Saldırı ayrımcılığı düzeltilmiş kanalda da var.
- **S2 geçmedi, 1/5.** Akrabalık yoluyla fedakârlık negatifi yeniden açılmıyor.
  ⚠ Seed 123 güçlü bir istisna (iç %19.6, dış %4.7); tek seed, bulgu değil.
- **S3 GEÇTİ, 5/5** (eski motorla 4/5). Faz 8 zemini düzeltmeden sağlam çıktı.
- Tekrar kolu (`raw`) Faz 8–9'un sayılarını birebir verdi (etkin soy
  10.24 / 4.43 / 5.64 / 15.11 / 10.93); kıyas geçerli.

## ⚠ Kontrolün göremediği şey, ve onu kapatan sonda

S1 tek başına yetmiyordu. Tabloda paylaşım da 4/5 seed'de yabancıya kaymış.
İki eylem birden kayıyorsa neden "düşmanlık" değil, **yabancıyla karşılaşılan
yer** olabilir. `shuffle_surnames` bunu ayıramaz: etiketi bilgisiz kılarken
**bağlamdan da koparır**. Aynı açık Faz 4.5'ten beri her `atk_t` için geçerliydi.

`tools/insitu_probe.py` bağlamı sabit tutar: canlı kolonide her sineğin gerçek
son 8 adımı yeniden oynatılır, yalnızca akrabalık kanalı çevrilir. Karar kuralı
(K1) sonda yazılmadan önce commit'lendi. Puan, yabancı − akraba:

| seed | saldırı: **sensör** | bağlam | bilgisiz evrimde sensör | paylaşım: sensör |
|---|---|---|---|---|
| 42 | **+40.2** | +0.5 | −7.6 | +0.1 |
| 7 | **+27.0** | −5.2 | −16.8 | +1.5 |
| 123 | **+43.0** | −2.0 | −7.3 | −8.9 |
| 1 | **+53.4** | −0.9 | −2.0 | +0.8 |
| 777 | **+27.0** | −6.4 | −4.2 | +0.4 |

**K1 GEÇTİ, 5/5.** Farkın tamamı kanaldan geliyor, bağlam payı sıfıra yakın ya da
ters yönde. Bu, projede bir sosyal ayrımcılığın nedensel olarak gösterildiği ilk
ölçüm. Paylaşım aynı sondada kanala neredeyse kör (4/5 seed'de |etki| ≤ 1.5
puan): paylaşımdaki negatif `t`'ler büyük değil, yalnızca düşük gürültülü.

Sonda kayıtlı koloniyi yeni bir dünyada yeniden başlatır; seviyeler ana koşumla
aynı olmak zorunda değil, işaret ve kontrol farkı okunur. İlk koşumda sondanın
kendisinde bir hata vardı (yoğunluk etiketi yüklenmiyordu, ceza kapalı kaldı);
test yakaladı, düzeltilip tekrarlandı. Yön ve karar iki koşumda da aynıydı.

## Ne değişti, ne değişmedi

- **Güçlendi:** "saldırı ayrım gözetir". Artık sınırlı kanalda, 5/5 seed ve
  nedensel sondayla.
- **Değişmedi:** akrabalık yoluyla işbirliği yok.
- **Geri okunmamalı:** Faz 3b–9 raporlarındaki saldırı **seviyeleri** (oran,
  hasar, öldürme). Yönleri doğrulandı, büyüklükleri sınırsız motora ait.
- **Sınanmadı:** Faz 4 (avcı), 5, 6 ve 9 `bounded` motorla tekrarlanmadı.
- Yan ölçüm: Faz 8'in kova tabanlı komşu sayımı adım içinde yer değiştiren
  komşuları kaçırabiliyor; kaçan gider **%0.01**, sonuçlara etkisi yok.
