# Faz 10 ölçütü — eşeyli üreme + rekombinasyon

(KOŞUMLARDAN ÖNCE yazıldı ve commit'lendi; git geçmişi tanıktır.)

## Soru

Faz 9'da melez etiket aseksüel üremenin üstüne eklenmişti; "melez saf döller"
kuralı bir mandal üretti ve "yabancı" kategorisi eridi. İddiam: **iki ebeveynli
üremede mandal yoktur ve etiket akrabalığı genetik akrabalığa yakınsar.**

⚠ İddianın aksi de ciddi biçimde mümkün ve önceden yazılıyor: serbest karışan
eşeyli bir popülasyonda herkes ~log2(N) nesilde ortak ataya sahip olur. "Yabancı"
bu kez **karışarak** eriyebilir. Hangisi olduğu ölçülür.

## Mekanik

- **Zorunlu eş.** Üreme eşiğini geçen ajan, menzilinde (5.0) yaşayan ve olgun
  bir eş yoksa üreyemez. Hak yanmaz, bekler (`mate_blocked`).
- **Rekombinasyon.** Her bağlantı grubu yazı-tura ile bir ebeveynden gelir. Grup =
  bir gizli nöronun bütün giriş/çıkış ağırlıkları (ağırlık ağırlık karıştırmak
  devreyi parçalardı); her isimli parametre ayrı bir gruptur. Sonra mutasyon.
- **Enerji defteri değişmez.** Maliyeti yalnızca taşıyan ebeveyn öder; eş hiçbir
  şey ödemez ve almaz.
- **Akrabalık = işaret lokuslarında IBD.** 32 nötr lokus; her kurucunun aleli
  benzersiz, yavru her lokusu rastgele bir ebeveynden alır.
  `r = eşit lokus oranı`. Aseksüel üremede bu tam olarak "aynı soy"dur.
  Lokus mutasyonu `0.01` = eski `split_rate` (doğum başına yeni alel).
- Sensöre ham `2r − 1` girer. **`out_threshold: 0.25` SALT ANALİZ eşiğidir**:
  haploid iki ebeveynlide yarı kardeş / büyük ebeveyn düzeyi. Karara girmez.
- Faz 8'in yoğunluk gideri `cost × Σ r(komşu)` olur; klonlarda eski sayıma eşittir.
- `rules.mating.enabled: false` ve eski `kin_mode`'da Faz 1–9 hash'leri korunur.

## Kollar (5 seed: 42 7 123 1 777; 12000 adım; `attack_readout: bounded`)

| kol | ne için |
|---|---|
| `eseysiz` | referans: eş gerekmez, klon |
| `eslikopya` | **asıl kontrol**: eş gerekir ama yavru klondur. Aynı eş bulma kısıtı, sıfır karışım |
| `eseyli` | asıl kol |
| `eseysiz_m0`, `eseyli_m0` | duyarlılık: lokus mutasyonu 0 |

## Ölçüt Ö — önkoşul (mekanik canlı mı)

Son çeyrekte doğumların **≥ %5'i** r < 0.25 olan iki ebeveynden, ve koloni
yaşıyor. Geçmezse "eşeyli üreme sınandı" denemez: yalnızca kardeşler çiftleşmiş
demektir.

## Ölçüt Z — zemin ölçülebilir mi (ASIL), son çeyrek, **≥ 4/5 seed**

1. dış-grup fırsat payı (r < 0.25) **≥ %10**, **ve iç-grup payı da ≥ %10**
   (karışım yabancıyı değil akrabayı da yok edebilir),
2. `marker_effective` (lokus başına etkin alel sayısı) **≥ 5.0**,
3. N ≥ `eseysiz`in %50'si ve kişi başı toplama ≥ %70'i,
4. `energy_created` = 0.

Z yalnızca lokus mutasyonu 0.01'de geçer, 0'da geçmezse: **"zemin benim koyduğum
mutasyon hızına bağlı"** diye yazılır.

## Ölçüt Y — iddia: etiket genoma yakınsıyor mu

Son popülasyondaki bütün çiftlerde `corr(işaret r, genom benzerliği)`:
`eseyli` > `eslikopya`, **≥ 4/5 seed**. Mandal: dış-grup payı ilk çeyrekten son
çeyreğe yarıdan fazla düşüyorsa (≥ 3/5 seed) "eşeyli üreme de eritiyor" yazılır.

## Ölçüt E — eş seçimi evrimleşiyor mu (yalnızca Ö geçerse)

Kol `essecim`: en yakın 4 aday arasından genomdaki `mate_kin`, `mate_energy`,
`mate_dist` ağırlıklarıyla seçim (0'dan başlar = en yakın). Kontrol `esrastgele`.
"İyi eş" diye bir kural yoktur. Sürüklenme referansı hazır: partner seçimi kapalı
olduğu için `pick_*` (5 parametre) okunmaz ama aynı sınır ve mutasyonla sürüklenir.

Bir ağırlık için "seçildi" ancak son çeyrek popülasyon ortalaması 5 seed üzerinde
tek örnek |t| > **3.96** (üç ağırlık için Bonferroni, sd = 4) **ve** beş nötr
`pick_*`'ın hepsinin |t|'sinden büyükse denir.

## Ölçüt İ — işbirliği (yalnızca Z geçerse)

Kol `eseyli_karistir`: algılanan işaret her adım karıştırılır; kalıtım ve
yoğunluk gideri gerçek işarete bakmaya devam eder (kontrol ekolojiyi değil
BİLGİYİ siler). Kurulum = `kin_bias_adj` Welch t > +2 **ve** `cooperation_rate`
taban bandının (%2.4) üstünde, **ikisi birden ≥ 4/5 seed**.

**Beklentim negatif:** `b/c ≤ 1` hâlâ yapısal, eşeyli üreme `r`'yi yükseltmez,
düşürür. Pozitif çıkarsa önce enerji defterine bakılır. Saldırı ayrımcılığı aynı
kontrole karşı raporlanır (ölçüt değil).

## Değişmeyenler

Rol kodlanmaz; paylaşım, saldırı ve eş seçimi ödüllendirilmez; enerji korunur;
kişi başı mutlak birim; örneklem büyüklüğü iki kolda da yazılır. Eşikler sonuç
görüldükten sonra değiştirilmez. Koloni çökerse öyle raporlanır.
