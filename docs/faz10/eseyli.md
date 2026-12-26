# Faz 10 — eşeyli üreme zemini onarmadı

Ölçüt (koşumlardan önce yazıldı): **[olcut.md](olcut.md)** ·
Ön-iş (saldırı motoru): **[saldiri_motoru.md](saldiri_motoru.md)**

25 koşum: 5 kol × 5 seed, 12000 adım, `experiments/faz10_eseyli.yaml`.

## Karar

| ölçüt | sonuç | karar |
|---|---|---|
| **Ö** yabancı ebeveynli doğum ≥ %5 | 3/5 seed | ❌ (≥4/5 gerekiyordu) |
| **Z** zemin ölçülebilir | **0/5** seed | ❌ |
| Z, lokus mutasyonu 0 | 0/5 seed | ❌ |
| **Y** işaret, genoma klonlardakinden daha yakın | **0/5** seed | ❌ |
| mandal (dış pay yarıdan fazla düşüyor) | 2/5 seed | kural gereği "mandal yok" |
| **E** eş seçimi | **koşulmadı** | Ö geçmedi |
| **İ** işbirliği | **koşulmadı** | Z geçmedi |

Faz 9'dan sonra eşeyli üremeyi "etiket sorununun doğru çözümü" diye önermiştim.
**Öneri yanlış çıktı**, üstelik iki ayrı nedenle.

## 1. Yabancı daha da hızlı yok oluyor

Dış-grup fırsat payı (r < 0.25), son çeyrek:

| seed | eşeysiz | eş şart, yavru klon | **eşeyli** | eşeyli, mutasyon 0 |
|---|---|---|---|---|
| 42 | %21.4 | %0.2 | **%3.1** | %0.7 |
| 7 | %13.6 | %11.8 | **koloni tükendi** | %0.0 |
| 123 | %2.6 | %0.0 | **%0.9** | %0.0 |
| 1 | %12.2 | %0.2 | **%7.6** | %0.0 |
| 777 | %40.6 | %10.4 | **%6.9** | %0.0 |

Kayıp ilk çeyrekte bitmiş oluyor (yaşayan 4 seed'de %1.7–5.5; eşeysizde
%12.6–24.2). "Mandal yok" hükmü bu yüzden **iyi haber değil**: pay düşmüyor,
çünkü zaten dipte başlıyor.

Etkin alel sayısı 4/5 seed'de 5.0'ı geçiyor, ama bu benim koyduğum lokus
mutasyonundan geliyor: mutasyon 0'da 1.04–3.45. Kurucu soyların kendisi yaşamıyor.

**Ne kadarı rekombinasyondan?** Asıl kontrol ("eş şart, yavru klon") 3/5 seed'de
aynı dibe iniyor. Yani kaybın önemli kısmı karışmadan değil, **eş bulma
zorunluluğundan** geliyor: eşi yakınında olan soy ürüyor, seyrek olan ürüyemiyor.

## 2. Koloni ince bir boğazdan geçiyor

| | en düşük N (5 seed) |
|---|---|
| eşeysiz | 132–217 |
| eş şart, klon | 70–143 |
| **eşeyli** | **0–108** |
| eşeyli, mutasyon 0 | 23–97 |

Seed 7'de koloni 2680. adımda tükendi. Zorunlu eş, seyrelen bir kolonide
kendini besleyen bir çöküş üretiyor (Allee etkisi): sayı azaldıkça eş bulmak
zorlaşıyor, o da sayıyı azaltıyor. Boğazı atlatan 4 seed'de koloni eşeysiz kadar
kalabalık (N oranı 0.99–1.06) ve kişi başı eşit topluyor (0.92–1.00). Yani
eşeyli üreme bu dünyada ne bedel ne kazanç bırakıyor; **zarar yalnızca başta**.

## 3. İddiamın kendisi ters çıktı: işaret genomdan uzaklaşıyor

corr(işaret r, genom benzerliği), son popülasyonun bütün çiftleri:

| seed | eşeyli | eş şart, klon | eşeysiz |
|---|---|---|---|
| 42 | +0.274 | +0.850 | +0.707 |
| 7 | — | +0.564 | +0.725 |
| 123 | +0.210 | +0.681 | +0.674 |
| 1 | +0.437 | +0.758 | +0.825 |
| 777 | +0.454 | +0.611 | +0.932 |

Geriye bakınca açık: klonlarda bütün genom **tek parça** kalıtılır, nötr etiket
de onunla gider. Rekombinasyon bu bağı koparır; bir lokusun nereden geldiği
artık ağırlıkların nereden geldiğini az söyler. Soy adı, aseksüel bir kolonide
eşeyli bir kolonidekinden **daha iyi** bir akrabalık ölçüsüdür.

## Yan bulgu: Faz 8 zemininin seviyesi kısmen etiketten

`eseysiz_m0` kolunda etiket hiç bölünmez, yani sayılan şey gerçek kurucu
soylardır: etkin sayı **1.20–3.09**, 5.0 eşiğinin altında (dış-grup payı 3/5
seed'de yine de ≥ %27). Faz 8'in "etkin soy ≥ 5" değerlerinin bir kısmı
`split_rate = 0.01`'in açtığı yeni etiketlerdir; ayrılma anında bunlar genetik
olarak yabancı değildir. Faz 8'in **kontrole karşı** sonucu bundan etkilenmez
(üç kolda da aynı `split_rate` vardı), mutlak seviyesi etkilenir. Bu ölçüt
dosyasında yoktu; gözlem olarak yazılıyor.

## Doğrulananlar

- Enerji korunumu: 25/25 koşumda `energy_created` = 0; eş, enerji defterine girmiyor.
- İşaret akrabalığı aseksüel üremede soyisimle birebir aynı (test).
- Faz 1–9: 23/23 deneyin `state_hash`'i değişmedi.
- Rekombinasyon Mendel oranlarını veriyor (ebeveyn–yavru 0.5, yarı kardeş 0.25; test).

## Ne denenebilir (hiçbiri koşulmadı)

1. **İsteğe bağlı eş**: menzilde eş yoksa klon. Boğazı kaldırır; karışmanın
   kendi etkisi ancak o zaman tek başına ölçülür.
2. **Coğrafi ayrışma**: daha geniş dünya ya da sığınaklar. Doğada da eşeyli
   türlerde "yabancı"yı koruyan şey budur; Faz 8'in denenmemiş iki kaldıracı.
3. Bu ikisi geçmeden eş seçimi ve işbirliği eşeyli zeminde **sorulmaz**.
   Sosyal sorular için en iyi zemin hâlâ aseksüel `faz8_yogunluk` (düzeltilmiş
   motorla 5/5).

Mekanik (`rules.mating`), eş seçimi ve kontrolleri kodda, testli ve kapalı duruyor.

## Bir sineğin 300 adımı

![eşeyli koloni, başlangıç](iz_eseyli_0.png)
![eşeyli koloni, adım 10000](iz_eseyli_10000.png)

`tools/agent_trace.py` çıktısı: satır = sinek, renk = o adımdaki eylem, altındaki
ince şerit = enerji. 10000. adımda izlenen 24 sineğin hepsi aynı anasoyundan.
