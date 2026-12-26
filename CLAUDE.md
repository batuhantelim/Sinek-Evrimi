# CLAUDE.md — Evrimleşen Sinek Kolonisi

> **Faz 1–7 konsolide bulgu raporu (dondurulmuş kayıt):
> [docs/RAPOR.md](docs/RAPOR.md)** — ne kanıtlandı, hangi artefaktlar yakalandı,
> neler açık kaldı. Yeni bir faza başlamadan önce oradan okuyun.

Ajan tabanlı bir yapay yaşam (ALife) simülasyonu. Amaç: çok sayıda basit "sinek"
ajanını bir ortama koyup **çeşitlilik + seçilim + mutasyon** üzerinden nesiller
boyunca davranışın kendiliğinden ortaya çıkmasını (emergence) gözlemlemek.

İlham: Sugarscape (*Growing Artificial Societies*), Axelrod'un işbirliğinin evrimi
deneyleri, Avida/Tierra.

---

## 1. Projenin mantığı

Kod, davranışı **tarif etmez**; davranışın çıkabileceği bir **tezgah** kurar.
Üç şey ayrı tutulur:

| Katman | Soru | Dosya |
|---|---|---|
| **Beden** | Ne hissedebilirim, ne yapabilirim? | `sinek/agent.py` |
| **Beyin** | Hissettiğimden ne karar çıkar? | `sinek/brains/` |
| **Kural** | Bu kararın bedeli/ödülü ne? | `config.yaml` → `evolution.fitness`, `rules` |

Bu ayrım kritik: bir sineğin "işbirlikçi" mi "saldırgan" mı olduğu kodda yazmaz.
Kurallar (fitness ağırlıkları, kıtlık, paylaşım ödülü) seçilim baskısı yaratır,
davranış oradan **türer**.

### Fazlar

| Faz | İçerik | Durum |
|---|---|---|
| **Faz 1** | Tek tip (klon) ajan + ortam + hareket + yemek + üreme/ölüm | ✅ tamam |
| **Faz 2** | Mutasyon + seçilim + evrimleşebilir recurrent sinir ağı | ✅ **tamam** |
| **Faz 3 — adım 1** | Soyisim + akrabalık sensörü + paylaşma + kontrol grupları | ✅ **tamam** |
| **Faz 3 — adım 1.5** | Hamilton kuralı `r·b/c` taraması; yapısal engelin bulunması | ✅ **tamam** |
| **Faz 3 — adım 2** | `attack` + dört hücreli in/out analizi | ✅ **tamam** |
| **Faz 3 — sağlamlık** | 5 seed'de tekrar; yön sağlam, büyüklük oynak | ✅ **tamam** |
| **Faz 3 — eksen A** | Dış-grup bolluğu düşmanlığı tetiklemiyor; adım 2 daraltıldı | ✅ **tamam** |
| **Faz 3 — eksen B** | Kıtlık saldırıyı hiç artırmadı; H2 de reddedildi | ✅ **tamam** |
| **Faz 4 — adım 1** | Doğal avcı (grup-kör); düşmanlık da sürü işbirliği de çıkmadı | ✅ **tamam** |
| **Faz 4 — tanı** | Rejim çatalı: gerçek ama havzalar eşit değil; ölçülebilir taban bulundu | ✅ **tamam** |
| **Faz 4.5** | Ekoloji borcu: paylaşım enerji yaratıyordu; zincir onarıldı, Faz 3 sonucu tekrarlanmadı | ✅ **tamam** |
| **Faz 4.6** | Korunumlu zeminde `r·b > c` araması: 15 koşulun hiçbiri eşiği geçmedi | ✅ **tamam** |
| **Faz 5** | Karşılıklılık: üç önkoşul sağlandı, yine de evrimleşmedi (0/5) | ✅ **tamam** |
| **Faz 6** | Partner seçimi: dışlama evrimleşti, işbirliği tabandan çıkmadı | ✅ **tamam** |
| **Faz 7** | Çeşitlilik denetimi: taze başlangıç ÇÖZMÜYOR; Faz 5 geçerli zeminde tekrarlandı | ✅ **tamam** |
| **Faz 8** | Yoğunluğa bağlı seçilim süpürgeyi durdurdu (4/5); ölçülebilir zemin kuruldu | ✅ **tamam** |
| **Faz 9 — bileşen 1** | Melez soyisim: ayrımcılık yok (3/3), ama mekanik ölçüm zeminini yiyor | ✅ **tamam** |
| **Faz 9 — revize** | Sürekli akrabalık: zemini kısmen onardı (3/5), ölçüt geçilmedi | ✅ **tamam** |
| **Faz 9 — bileşen 2–3** | Soy-arası matris + işbirliği kontrolü — zemin onarılmadan başlamaz | ⏸ |
| **Faz 10 — ön-iş** | Saldırı motoru bellekten okunuyormuş; asimetri yeniden sınandı ve nedensel sondayla doğrulandı (5/5) | ✅ **tamam** |
| **Faz 10** | Eşeyli üreme: zemini onarmadı (0/5), 1 seed'de koloni tükendi | ✅ **tamam** |
| **Faz 4 — adım 2** | Melez soyisim, soy-arası ilişki matrisi, gruplar arası rekabet | ⏳ |

`config.yaml` **her zaman en güncel fazın** varsayılanını taşır. Şu an:
Faz 6 mekaniği açık (partner seçimi + hafıza); Faz 7 ve Faz 8'in anahtarları
**nötr** değerde (`evolution.immigration_rate: 0.0`, `run.load_genomes: null`,
`rules.crowding.enabled: false`). Faz 10'unki de (`rules.mating.enabled: false`).
⚠ `brain.attack_readout: bounded` varsayılan **düzeltmedir**; Faz 3b–9 dosyaları
eski `raw` okumayı pinler (§3.16).
İki bilinçli istisna: `rules.kinship.radius` 2.5'te bırakıldı (§3.11) ve
"taze" varsayılanı pratikte doğru zemin değil (§3.12).
Faz 9 revizesinden sonra `rules.kinship.kin_mode: ratio` varsayılan — saf
soylarda eski ikili değerle **özdeş** olduğu için Faz 1–8'i değiştirmez
(§3.15); melez açık koşan eski deney dosyası (`faz9_melez.yaml`) kendi
`binary` rejimini pinler.
Önceki fazlar `experiments/` altındaki hazır konfigürasyonlarla tek komutta
yeniden üretilir.

---

## 2. Mimari

```
run.py                  CLI girişi: config yükle, koş, logla, özetle
config.yaml             TÜM parametreler. Kod değiştirmeden deney yapılır.
experiments/*.yaml      Hazır deney/kontrol konfigürasyonları (kısmi override)
sinek/
  config.py             YAML yükleme, derin birleştirme, --set ile ezme
  world.py              2B dünya: yemek/tehlike/iklim alanları, algı alanları
  fields.py             blur + gradyan yardımcıları (algının hızlı çekirdeği)
  agent.py              Beden: sensör vektörü ↔ motor vektörü sözleşmesi, fitness
  brains/
    base.py             Brain arayüzü + kayıt defteri (registry)
    reflex.py           Faz 1 beyni: genomdan gelen ağırlıklı refleks devresi
    rnn.py              Faz 2 beyni: küçük evrimleşebilir recurrent ağ
  genome.py             Genom (params + weights + soyisim) + gaussian mutasyon
  physics.py            Sıcak yol için dondurulmuş fizik sabitleri
  spatial.py            Uzamsal hash (Faz 3 ikili etkileşimleri için)
  lineage.py            Faz 9: soy etiketi cebiri; Faz 10: işaret (IBD) akrabalığı
  names.py              Soy adları (numara → okunur ad); yalnızca görüntüleme
  predator.py           Faz 4: ortak, dışsal, GRUP-KÖR avcı sürüsü
  persistence.py        Popülasyonu npz olarak kaydet/yükle
  simulation.py         Adım döngüsü + nesil döngüsü + seçilim
  metrics.py            Metrik toplama + CSV (adım ve nesil bazlı)
  render.py             Durum → RGB kare (tek çizici, iki çıkış)
  sinks.py              Kare çıkışı: headless PNG / canlı pygame
  pngwrite.py           Saf Python PNG yazıcı (Pillow gerekmez)
  font3x5.py            HUD yazısı için minik bitmap font
tools/plot_metrics.py   metrics.csv / generations.csv → PNG grafik
tools/benchmark_genomes.py  Evrimleşmiş koloni vs acemi koloni, aynı dünyada
tools/kin_probe.py      Akrabalık sensörü sondası: beyin akrabalığı okuyor mu?
tools/sweep_hamilton.py Hamilton kuralı rejim taraması (her rejim + kontrolü)
tools/parochial_report.py  Dört hücreli in/out matrisi + birlikte hareket
tools/seed_sweep.py     Adım 2'yi çok seed'de tekrarlar (tekrarlanabilirlik tablosu)
tools/env_sweep.py      Çevresel tarama (eksen A: dış-grup bolluğu, eksen B: kıtlık)
tools/predator_sweep.py Faz 4 avcı 2×2 taraması + D/Ç sınıflandırması
tools/basin_map.py      Rejim havzası haritalama (eşik veriden türetilir)
tools/surplus_probe.py  Paylaşım verici enerji katmanına göre: fazlalık mı, maliyet mi?
tools/selection_probe.py  Enerji → üreme → seçilim zinciri sağlıklı mı (tamamlanmış yaşamlar)
tools/hamilton_probe.py   Hamilton'un b ve c'sini YAVRU cinsinden ölçer (varsaymaz)
tools/encounter_probe.py  Tekrarlı karşılaşma: EPİZOT mu, uzun bitişiklik mi?
tools/partner_report.py   Faz 6 üç kol: önkoşul + asıl ölçüt + politika ölçütü ayrı
tools/exclusion_probe.py  Dışlama: YAPISAL mı BİREYSEL mi; seçilmeyenlerin profili
tools/diversity_report.py Faz 7/8: çeşitlilik ölçütü + çeşitliliğin bedeli (`--faz8-taban`)
tools/hybrid_report.py    Faz 9: melez dışlanıyor mu / köprü mü (üç hücre, kontrole karşı)
tools/kin_ratio_probe.py  Faz 9 revize: sürekli akrabalık formülünü ÖLÇEREK seçer
tools/continuous_kin_report.py  Faz 9 revize: sürekli akrabalıkta zemin ölçülebilir mi
tools/agent_trace.py      BİREYSEL İZ + denetim: açıklanamayan enerji, taşan motor, tavanı aşan vuruş
tools/insitu_probe.py     Yerinde nedensel sonda: gerçek bağlamda yalnız akrabalık kanalı çevrilir
tools/mating_report.py    Faz 10: saldırı yeniden sınaması (S) + eşeyli üreme (Ö Z Y E İ)
tests/                  unittest — determinizm + faz testleri + araç/yöntem testleri
```

### Sensör/motor sözleşmesi

Beden ile beyin arasındaki **tek** bağ iki vektördür:

```
sensors (21 float) ──► Brain.act() ──► motors (5 float)
```

```python
SENSOR_NAMES = [bias, energy, age, food_here, food_fwd, food_left,
                food_strength, hazard_fwd, hazard_left, hazard_near,
                mate_fwd, mate_left, crowd,
                kin, near_agent, neighbor_need,     # Faz 3
                pred_fwd, pred_left, pred_near,     # Faz 4
                partner_known, partner_ledger]      # Faz 5
MOTOR_NAMES  = [turn, thrust, eat, share, attack]   # Faz 3
```

Faz 6'da bu "komşu" artık mekânın dayattığı en yakın komşu değil: menzildeki
en yakın `k` aday bulunur ve hedef genomdaki `pick_*` ağırlıklarıyla **seçilir**
(`rules.partner`). Ağırlıklar 0 iken davranış seçimsiz kolla özdeştir.

`share` ve `attack` aynı komşuyu hedefler ve **birbirini dışlar**: hangisi
kendi eşiğini daha çok aşıyorsa o gerçekleşir. Böylece "verecek miyim /
alacak mıyım" tek bir karar olarak evrimleşir.

`kin` ve `near_agent` **ayrı** kanallardır. Tek kanalda `{-1, 0, +1}` ile
"akraba mı" ile "menzilde biri var mı" ayrılamaz; o kanala düşen ağırlık
yorumlanamaz hale gelir. Bu ayrımı ilk sürümde yapmamıştım ve sonda
(`tools/kin_probe.py`) ölçümü kirletiyordu.

Sözleşme büyüdüğünde eski genomlar kaybolmaz: `persistence.migrate_weights`
yeni sensör sütunlarını ve motor satırlarını **sıfırla** ekler — ağ yeni girdiyi
başta görmez, davranış birebir korunur, mutasyon zamanla bağlantıyı açar.

Yön sensörleri **egosentrik**: `_fwd` = sineğin baktığı yön bileşeni,
`_left` = sol bileşeni. Beyin mutlak koordinat bilmeden çalışır — evrimleşebilir
bir ağ için şart.

### Beyin backend'leri

| `brain.type` | Ne yapar | Genom kullanımı |
|---|---|---|
| `reflex` | Sabit devre, ağırlıklı sensör toplamı | `genome.params` |
| `rnn` | Sızıntılı recurrent ağ, ~10–40 nöron | `genome.weights` (+ `params.wander`) |

```
rnn:  h_t = tanh(W_ih @ s + W_hh @ h_{t-1} + b_h)
      h_t = (1-leak)*h_{t-1} + leak*h_t
      o   = W_ho @ h_t + b_o
```

`W_hh` sineğin **kısa süreli belleği**: "az önce koku daha güçlü müydü?"
bilgisini ancak recurrent bağlantı taşıyabilir. Refleks beynin yapısal olarak
yapamadığı şey budur. `brain.hidden: 12` → 364 ağırlık.

Ağırlık dilimleri genomun üzerine **görünüm (view)** açar; kopya maliyeti yoktur.
Mutasyon her zaman yeni bir dizi bağlar ve beyin çocuk genomundan **sonra**
kurulur, dolayısıyla bayat görünüm oluşmaz.

### Yeni beyin takmak (ör. FlyWire connectome)

```python
from sinek.brains.base import Brain, register

@register("connectome")
class Connectome(Brain):
    @staticmethod
    def genome_size(cfg) -> int:      # genomdan kaç ağırlık istiyorum
        return ...
    def act(self, sensors, rng): ...
    def reset(self): ...              # recurrent durumu sıfırla
```

Sonra `config.yaml` → `brain.type: connectome`. Genom boyutu
`genome_size_for(cfg)` üzerinden kendiliğinden doğru olur; simülasyonun geri
kalanına dokunmak gerekmez.

### Algı neden "alan tabanlı"?

Her sineğin çevresini tek tek taraması yerine dünya, adım başına **bir kez**
bulanıklaştırılmış bir "koku alanı" ve onun gradyanını hesaplar; sinek kendi
hücresindeki değeri O(1) okur (`world.update_food_perception()`).
~20× daha hızlı ve gerçek kemotaksise daha yakın. Tehlike alanları sabit
olduğu için kurulumda bir kez hesaplanır.

### Determinizm

- Tüm rastgelelik **tek** `np.random.default_rng(seed)` üzerinden.
- Ajanlar her adımda sabit sırada (liste sırası = id sırası) işlenir.
- Seçilim `np.argsort(..., kind="stable")` ve `rng.integers` kullanır.
- `sim.state_hash()` konumları **ve genomları** özetler; mutasyon akışı bozulursa
  test yakalar.

```bash
python run.py --check-determinism      # iki koşum, hash'ler eşit olmalı
```

---

## 3. Faz 2: evrim mekaniği

### İki seçilim modu (`evolution.mode`)

| Mod | Nasıl çalışır | Ne zaman |
|---|---|---|
| `steady_state` | Faz 1 ekolojisi. Üreme sürekli/aseksüel; enerji eşiğini aşan bölünür. Seçilim **örtük**: çok yiyen çok bölünür. Boom–bust salınımı korunur. | Ekolojiyi ve popülasyon dinamiğini görmek |
| `generational` | Klasik GA. Sabit uzunlukta nesiller; nesil sonunda **tüm havuz** (yaşayanlar + o nesilde ölenler) fitness'a göre sıralanır, elitizm + turnuva seçilimi ile yeni nesil kurulur, dünya sıfırlanır. | "Ortalama başarı nesiller boyunca artıyor mu" sorusunu temiz ölçmek |

Nesilli modda üreme **otomatik kapatılır** (`_repro_enabled`): iki seçilim
mekanizması aynı anda çalışırsa hangisinin ne yaptığı ölçülemez.

Seçilim havuzuna **ölenler de dahildir**. Dışarıda bırakılırsa "erken ölen hiç
yarışmamış" sayılır ve seçilim ciddi biçimde çarpıtılır.

### Sıcak yol: `Physics`

`Agent.sense` ve `apply_motors` ajan × adım başına çağrılır. Config ağacını
orada dolaşmak (`cfg.agents.motors.max_turn`) adım başına milyonlarca
`Cfg.__getattr__` üretiyordu — profilde sürenin ~%40'ı. `sinek/physics.py`
config'i kurulumda bir kez düz alanlara açar; skaler `np.clip` de `min/max`
ile değiştirildi. Sonuç: 52 → 23 ms/adım. **Bu fonksiyonlara `cfg` değil
`sim.physics` geçilir.**

### Fitness = deneyin asıl düğmesi

```yaml
evolution:
  fitness:
    age: 1.0          # hayatta kalınan adım
    children: 4.0     # bırakılan yavru (generational modda hep 0)
    food_eaten: 8.0   # toplanan yemek birimi
    energy: 0.5       # ölçüm anındaki enerji
    distance: 0.0     # katedilen mesafe
```

Neyin "başarı" sayıldığını kod değil kullanıcı tanımlar. **Dikkat:** sadece
`age` ödüllendirilirse evrim *hareketsizliği* seçer — durmak (0.6 enerji/adım)
hareket etmekten (1.3 enerji/adım) ucuzdur, yani "hiçbir şey yapmayan sinek"
en uzun yaşar. `food_eaten` ağırlığı bu tuzağı kapatır.

### Başlangıç çeşitliliği (`evolution.founder_spread`)

- `0.0` → herkes kurucu genomun klonu (Faz 1 davranışı)
- `1.0` → parametreler dağılır, sinir ağları tamamen bağımsız rastgele

Aradaki değerler doğrusal geçiş yapar
(`w = (1-spread)*kurucu + spread*rastgele`).

### Mutasyon

Parametreler ve ağırlıklar **ayrı oranlarla** mutasyona uğrar
(`mutation_rate` vs `weight_mutation_rate`). Ağırlıklar 364 adet olduğu için
aynı oran kullanılırsa her doğum ağı darmadağın eder.

---

## 3.5 Faz 3: akrabalık ve işbirliği

### Üç kural (ihlali deneyi geçersiz kılar)

1. **Rol/kast kodlanmaz.** Koşullar kurulur, iş bölümü çıkarsa çıkar.
   `tests/test_phase3.py::test_no_caste_is_hardcoded` kaynakta
   "queen/worker/caste" geçmediğini denetler.
2. **Paylaşım ödüllendirilmez.** `evolution.fitness` içinde paylaşım terimi
   **yoktur**; `Agent.fitness` `given`/`received`/`shares_made` alanlarına
   bakmaz. Test bunu hem config'te hem kodda doğrular. Verenin **net** kaybı
   vardır (aktarılan enerji + `overhead`). Kâr yalnızca dolaylı olabilir.
3. **İşbirliği in-group / out-group ayrı ölçülür.** İttifak kural olarak
   atanmaz; sadece oranlar raporlanır.

### Mekanik

- **Soyisim** (`Genome.surname`): her kurucuya benzersiz, yavru miras alır.
  Sadece soyağacı etiketi — *aynı soyisim genetik özdeşlik değildir*, mutasyon
  zamanla ayırır.
- **`share` motoru**: eşiği aşarsa **en yakın** komşuya enerji aktarır.
  Alıcı hep en yakın komşu olduğu için karar "kime" değil "verecek miyim"dir;
  akrabalık sensörü de aynı komşuyu bildirir, böylece ayrımcılık doğrudan
  ölçülebilir: `P(paylaş | en yakın akraba)` vs `P(paylaş | en yakın yabancı)`.
- Alıcı `energy.max`'ı aşamaz, aşan kısım **boşa gider** — azalan verim,
  altruizmin evrimleşebilmesi için gereken temel.
- Transferler id sırasında ardışık uygulanır (deterministik).

### Kontrol grupları (`rules.kinship.control`)

| Değer | Ne bozar |
|---|---|
| `none` | — (asıl koşum) |
| `random_surname_at_birth` | Etiket **kalıtsal değil**: yavru, yaşayan popülasyondan rastgele bir soyisim alır. Grup büyüklüğü dağılımı korunur, akrabalık bilgisi gider |
| `shuffle_surnames` | Her adım yaşayanlar arasında permütasyon — etiket tanımı gereği bilgisiz. En sert kontrol |
| `scatter_offspring` | Yavru haritaya rastgele doğar: akrabalık bilgisi durur, uzamsal fırsat gider |

`random_surname_at_birth` ilk sürümde `randint(0, N)` çekiyordu; bu neredeyse
herkesi yabancı yapıp `opp_kin` örneğini yok ediyordu ve kontrolün in-group
oranı ölçülemeyecek kadar gürültülü çıkıyordu. Artık **yaşayan popülasyondan**
çekiliyor.

### Soy çeşitliliği ve `split_rate`

Soylar yalnızca tükenebilir (yeni kurucu yoktur), boom–bust darboğazları da
sert: 160×100 dünyada 200 kurucu 6000 adımda **3 etkin soya** düşüyordu.
Herkes akraba olunca in/out ayrımı anlamını yitirir. İki önlem:

- **Daha geniş dünya** (240×150, 24 yama): soylara yerel sığınak bırakır,
  aynı adımda ~13 etkin soy. Faz 1/2'den farklı olmasının sebebi budur.
- **`rules.kinship.split_rate`**: yavrunun soyismi küçük bir olasılıkla yeni
  olur. Yeni bölünen soy, bölündüğü anda ebeveyniyle genetik olarak aynıdır —
  yani etiket akrabalığı **eksik** bildirir. Bu, hipotez lehine değil
  **aleyhine** çalışır; pozitif bulguyu şişiremez, ancak zayıflatır.

Her koşumda `lineage_effective` ve `opp_kin` izlenmelidir: örneklem küçülürse
oran gürültüdür.

### ⚠ Hamilton kuralı bu tasarımda yapısal olarak sağlanamıyordu

Paylaşım muhasebesi: `c = amount + overhead`, `b = min(amount, boşluk) ≤ amount`.
Yani **`b/c ≤ 1` yapısaldır**; `r ≤ 1` de tanım gereği. Hamilton `r·b/c > 1`
ister — doğrusal aktarımla **imkânsız**. 9 rejimlik tarama bunu doğruladı:
ölçülen en yüksek `r·b/c = 0.52` (bkz. [docs/faz3/adim15_hamilton.md](docs/faz3/adim15_hamilton.md)).

Tek kaçış, enerjinin fitness'a dönüşümünün doğrusal olmadığı yer: ölmek üzere
olan bir alıcı. İki ekleme bunu erişilebilir kıldı:

- **`neighbor_need` sensörü** — beyin komşusunun açlığını göremiyordu, o anı
  hedefleyemiyordu. Bilgi kanalı, ödül değil.
- **`rules.share.need_bonus`** — aynı kalorinin aç bir alıcıya daha değerli
  olması (alıcının dönüşüm verimi). `0.0` = doğrusal (adım 1 davranışı).

Sonuç: `b/c` 0.73 → 1.16, paylaşım oranı %2.09 → %6.02, kontrolden ayrıştı
(t = +2.48).

### ⚠⚠ DÜZELTME (Faz 4.5): bu "kaçış" enerji üretimiydi

`need_bonus` **alıcıya vericinin kaybettiğinden 4 kata kadar fazla gerçek
enerji** veriyordu: `taken = min(amount·(1+need_bonus·need), boşluk)` ve veren
yalnızca `amount + overhead` ödüyordu. Yani paylaşım **korunumlu değildi** ve
her transfer koloniye net enerji **ekliyordu**. Ölçüldü: %90 işbirliği olan bir
koşumda üretilen enerji yenen yemeğe eşit, %97'de 3.2 katı
([docs/faz45/](docs/faz45/ekoloji_borcu.md)).

Artık `rules.share.need_mode` var:

| mod | davranış |
|---|---|
| **`fitness`** (varsayılan) | **KORUNUMLU**: alıcı en fazla aktarılanı alır; çarpan yalnızca muhasebedeki `b`'ye girer. Dinamiği hiç değiştirmez — yani `b/c ≤ 1` tavanı geri gelir |
| `energy` | eski davranış. Faz 3 adım 1.5 – Faz 4 tanısı arası her şey bu modda üretildi; deney dosyalarına açıkça pinlendi |

`energy_created` sayacı korunumlu modda tam 0'dır
(`test_sharing_conserves_energy_by_default`). **Yeni bir sosyal kural eklerken
önce enerji defterinin tuttuğunu doğrulayın**; `r·b/c`'nin 1'i geçip geçmediği
ancak ondan sonra anlamlı bir sorudur.

### Saldırı (`rules.attack`)

Paylaşımla aynı iskelet: en yakın komşuyu hedefler, eşik aşılırsa gerçekleşir,
in/out ayrı ölçülür, enerji katmanlı düzeltme `stratified_kin_bias(action="atk")`
ile aynı fonksiyondan gelir.

**Maliyet sabit, kazanç hedefin enerjisiyle sınırlı** — fakire saldırmak net
zarardır. Bu, "herkes herkese saldırır" dejenere çözümünü engeller.
Saldırı da **ödüllendirilmez**: `attacks_made`, `damage_dealt`, `stolen`
yalnızca ölçüm içindir (`test_fitness_has_no_attack_term`).

### ⚠ `kin_bias` tek başına kanıt değildir

Akrabalar uzamsal kümelenir → kümeler zengin yamalardadır → oradaki sinekler
toktur → **paylaşacak bütçesi olan tok sinektir**. Yani "akrabaya daha çok
paylaşıldı" sonucu hiçbir ayrımcılık olmadan da çıkar.

Ölçüldü: akrabalık sensörünü **okuyamayan** refleks beyinle (ayrımcılık
matematiksel olarak imkânsız) ham `kin_bias` **+3.80 puan** çıkıyor.

İki düzeltme:

1. **`kin_bias_adj`** — verici enerjisine göre 5 katmana ayırıp
   Mantel–Haenszel ağırlığıyla birleştirir. Aynı yapay kurulumda +3.80 → +0.36.
2. **`tools/kin_probe.py`** — ajanları hiç çalıştırmaz. Aynı sensör vektörünü
   beyne iki kez verir, **sadece** akrabalık kanalını değiştirir ve paylaşım
   motorundaki farkı ölçer. Uzamsal etki, enerji, yoğunluk sabit; kalan fark
   saf ayrımcılıktır.

**Her ikisi de mutlak değil, eşleşmiş bir kontrol koşumuna karşı okunur.**

---

## 3.6 Faz 4 adım 1: doğal avcı

### Avcı grup-kör olmak ZORUNDA

`PredatorPack._nearest` hedefini **yalnızca mesafeye** göre seçer; soyisme,
enerjiye, yaşa bakmaz. Belirli bir soyu hedefleseydi grup düşmanlığını elle
kurmuş, yani Faz 3'ün 1. kuralını (rol/kast kodlanmaz) ihlal etmiş olurduk.
`tests/test_phase4.py::test_predator_target_is_group_blind` soyisimleri
karıştırıp hedefin değişmediğini doğrular.

### Sürüleşme kodlanmaz, kârlı hale getirilir

Avcı başına adımda **tek vuruş** + bekleme süresi (`cooldown`). N kişilik bir
kümede vurulan olma olasılığınız 1/N'e düşer — seyreltme (dilution / selfish
herd). "Avcı gelince gruplaş" diye bir kural yoktur; gruplaşma yalnızca
kârlı hale gelir, seçilim bulursa bulur.

Avcı ajanlar **hareket ettikten sonra** vurur (`simulation.step` 3.6): kaçmanın
bir anlamı olsun diye.

### ⚠ Kalibrasyonu deneyin TAM UFKUNDA yapın

Avcı gücü önce 1500 adımda kalibre edildi (20 avcı → ölümlerin %23'ü, koloni
tavanda sağlıklı). 12000 adımda aynı ayar **karıştırma kontrolünü tüketti**
(9873. adımda 700 → 0) ve dış-grup fırsat payını %2.7'ye düşürdü. Kısa
kalibrasyon eksik değil, **yanıltıcıydı**.

Yeniden kalibrasyon, sonuç görülmeden ilan edilmiş üç ölçütle yapıldı — ikisi
doğrudan **ölçülebilirliği** korur:

1. hem asıl kol hem karıştırma kontrolü tam süreyi yaşar,
2. son çeyrekte dış-grup fırsat payı ≥ %10,
3. ölümlerin ≥ %10'u avcıya bağlanır.

Bunları birden sağlayan en güçlü baskı seçilir (seed 42'de 12 avcı).

### 2×2 tasarım

| | gerçek etiket | karıştırma kontrolü |
|---|---|---|
| **avcı var** | `faz4_avci` | `faz4_avci_kontrol` |
| **avcı yok** | `faz4_avcisiz` | `faz4_avcisiz_kontrol` |

Her kolun ayrımcılığı **kendi** kontrolüne karşı okunur; iki `t` ancak ondan
sonra kıyaslanır. `tools/predator_sweep.py` bunu yapar ve iki ölçüm hatasını
yüksek sesle bayraklar: kontrol erken bittiyse ("OKUNMAZ") ve dış-grup payı
%10'un altındaysa ("GÜRÜLTÜ").

---

## 3.7 Faz 4 tanı: rejim çatalı ve ölçülebilir taban

Tam rapor: **[docs/faz4tani/tani_bistabilite.md](docs/faz4tani/tani_bistabilite.md)**

### İki durum gerçekten de kararlı — ama havzalar eşit değil

12 seed, yalnızca seed değişerek: işbirliği %4.4–%91.9, ama **11'i %42'nin
üstünde**. Yoğun paylaşım durumu baskın çekim havzası, seyrek toplayıcı durum
nadir. Buna karşılık 2×2 genom takası iki durumun da **kendi kendini
sürdürdüğünü** gösteriyor (seed 42 + 777'nin genomları → %97.3; seed 777 +
42'nin genomları → %17.3). Yani çatal gerçek, havzalar eşit değil.

Havzayı **seed belirlemiyor, popülasyonun kendisi belirliyor**. Erken dinamik
de belirlemiyor: 7. döneme (4000. adım) kadar erken işbirliği ile son çeyrek
arasındaki korelasyon r ≤ +0.42; ayrışma 4000–8000 arasında oluyor.

### Paylaşım toplamayı EZMİYOR

Kişi başı toplama 12 seed'de yalnızca 1.5× aralıkta (VK %13) oynarken paylaşım
41× oynuyor. Korelasyon −0.827 ama etki büyüklüğü yok. "Yumak" foraging'in
yerine geçmiyor, üstüne biniyor.

### Ara rejim yok: sistem ya ölü ya kaçak

`need_bonus` ekseninde geçiş 1.0 ile 2.0 arasında:

| `need_bonus` | işbirliği medyan | seed'ler arası yayılım |
|---|---|---|
| 0.0 | %1.3 | 1.3 puan |
| 1.0 | %2.1 | **0.8 puan** |
| 2.0 | %15.1 | **89.6 puan** ← kritik nokta |
| 3.0 (taban) | %59.4 | 85.5 puan |

Eşikte varyans patlıyor. `overhead` daha zayıf bir kaldıraç; karışma
(`max_speed`) medyanı bandın içine çekiyor ama dış-grup fırsat payını %9.1'e
düşürerek ölçülebilirliği bozuyor. **Bu üç kaldıraçta "her iki davranışın da
yaşadığı" bir ayar yok.**

### ⚠ Popülasyonu sınırlayan şey çevre değil, `agents.max_count`

Popülasyon her koşumun **%99.4'ünde tavanda** (N=700), ~72. adımdan itibaren.
Tavan 3000'e çıkarılınca koloni 3000'i de dolduruyor; yemek yenilenmesi 16.7×
kısılınca popülasyon yine 700. `max_count` config'e "bellek/hız emniyeti" diye
konmuştu; fiilen **Faz 3 ve Faz 4'ün her deneyinde taşıma kapasitesi o olmuş**.

Sonucu: üreme bir slot kuyruğu (~1 doğum/adım, 700 aday), dolayısıyla enerji
fitness'a ancak zayıf dönüşüyor. Bu yüzden **enerji biriminde ölçülen `b/c`
seçilim ölçütü değildir**: `r·b/c` 12 koşumun hepsinde 1'in altında (0.37–0.91)
olmasına rağmen işbirliği %92'ye çıkabiliyor. Eksen B'nin "kıtlık" koşulları da
popülasyonu hiç değiştirmemişti — bireyleri fakirleştirdiler, koloniyi değil.

### Taban: parametre değil, başlangıç durumu

İki durum da kararlı olduğuna göre çözüm doğru durumda **başlamak**.
`experiments/faz4_taban.yaml` + `docs/faz4tani/population_taban.npz`: rejim
Faz 3 adım 2 ile birebir aynı (`test_new_base_changes_only_the_starting_population`),
yalnızca tohum farklı. 5 seed'de işbirliği %10.0–22.7 (yayılım 12.7 puan),
dış-grup fırsat payı %51, etkin soy 7.2, tükenme yok — koşumlardan önce ilan
edilmiş beş ölçütün hepsi geçildi. İşbirliğinin **yukarı doğru yeri var**, yani
bir müdahalenin etkisi tavanda kaybolmaz.

Bir müdahale eklendiğinde ölçüt **yeniden** denetlenmelidir.

---

## 3.8 Faz 4.5: ekoloji borcu ve seçilim zincirinin onarımı

Tam rapor: **[docs/faz45/ekoloji_borcu.md](docs/faz45/ekoloji_borcu.md)**

### Paylaşım korunumlu değildi (§3.5'teki düzeltme)

`need_bonus` alıcıya gerçek fazladan enerji veriyordu. Pompanın büyüklüğü
işbirliğiyle birlikte büyüyor: %4 işbirliğinde üretilen enerji yenen yemeğin
%7'si, %90'da %96'sı, %97'de %321'i. Tanının "kaçak havza"sının (yumak)
mekanizması budur; sınırsız bir iç enerji kaynağı varken çevre bağlayıcı
olamaz.

### Bölüm 1 — çevre artık sınırlıyor

İki yapısal değişiklik: korunumlu paylaşım (`need_mode: fitness`) ve
`max_count: 5000` (bağlayıcı değil). **Yemek arzı değişmedi.**

| | eski | yeni |
|---|---|---|
| tavanda geçen adım | %99.4 | **%0.0** |
| adım başına yanan üreme hakkı | ~456 | **0** |
| denge popülasyonu | 700 (tavan) | **~750 (çevre)** |

N yemek arzına doğru orantılı yanıt veriyor (×0.25 → 215, ×0.40 → 337,
×0.60 → 450, ×1.00 → 750): çevresel sınırlamanın doz-yanıt kanıtı. 5/5 seed
ölçütü geçti.

### Bölüm 2 — zincir gerçekten kırıkmış

`tools/selection_probe.py` tamamlanmış yaşamları toplar. **Yaş kontrol
edilmeden okunamaz**: yaşlı ajan hem çok yer hem çok ürer.

| ölçüm | eski | yeni |
|---|---|---|
| yemek → yavru (ham) | +0.317 | +0.692 |
| **yemek → yavru (yaş kontrollü)** | **+0.047** | **+0.738** |
| hiç üremeyen yetişkin | %67.1 | %43.8 |
| **VERMEK → yavru (yaş + YEMEK kontrollü)** | **+0.114** | **−0.080** |
| ALMAK → yavru (yaş + yemek kontrollü) | +0.437 | +0.319 |

Eski kurulumda çok toplamak üremeye neredeyse hiç dönüşmüyordu ve **vermek
kârlıydı** — "paylaşım ödüllendirilmez" kuralı kodda değil ama sonuçta ihlal
oluyordu. Paylaşım sorularında servet de kontrol edilmeli: yalnız yaş
kontrolüyle iki kurulumda da "vermek kârlı" görünür.

### Bölüm 3 — Faz 3'ün ana bulgusu tekrarlanmadı

Aynı rejim, temiz ekoloji, 5 seed, her biri kendi karıştırma kontrolüyle:

| | eski zemin | temiz ekoloji |
|---|---|---|
| kontrolden ayrıştı | **5/5** | **0/5** |
| `kin_bias_adj` asıl | +28.02 ± 10.05 | +1.27 ± 0.55 |
| `kin_bias_adj` kontrol | +0.39 ± 0.15 | +1.94 ± 0.46 |
| Welch t | +10.75 ± 5.33 | −4.58 ± 4.92 |

Paylaşım oranı %1.1–2.4'e iniyor — Faz 3 adım 1'in (need_bonus = 0) sonucuyla
aynı yer. Ham iç/dış oranı 4 seed'de hâlâ 1'in üstünde (%2.40 / %0.56 = 4.3×)
ama enerji katmanlı ve **kontrole karşı** okunan ölçü hayır diyor — `kin_bias`'in
tek başına neden kanıt olmadığının bir örneği daha.

Yan bulgu: saldırı bu zeminde yabancıya yöneliyor (`atk_t` 4/5 seed'de −2'nin
altında). Temiz ekolojide **düşmanlık ayrım gözetiyor, fedakârlık gözetmiyor**.

---

## 3.9 Faz 4.6: korunumlu zeminde `r·b > c` aranması

Tam rapor: **[docs/faz46/hamilton_arayisi.md](docs/faz46/hamilton_arayisi.md)**

### İki ölçüm tuzağı kapatıldı

1. **`r` etiketten okunamaz.** `kin_assortment` soyisim eşitliğini ölçer; aynı
   soyisim mutasyonla ayrışır, `split_rate` ile ayrılan soylar ayrılma anında
   genetik olarak aynıdır. Yeni metrik `genetic_r`: aktör ile en yakın
   komşusunun **genom** benzerliği (regresyon tanımı, rastgele eşleşmede 0,
   klonlarda 1).
2. **`b/c` varsayılamaz.** `need_bonus` çarpanını muhasebeye koyup "`b/c` = 2.3"
   demek kendi varsayımını ölçmektir. `bc_ratio` (enerji, ≤ 1) ile
   `bc_ratio_fit` (çarpanlı **tahmin**) ayrıldı; asıl ölçüm
   `tools/hamilton_probe.py` ile **yavru cinsinden** yapılır:
   `yavru ~ yaş + yemek + VERİLEN + ALINAN`. Ölçüm varsayımı çürüttü:
   tahmin 2.0–2.9, **ölçülen 0.64–1.48**.

### Sonuç: eşik aşılamıyor, ve nedeni yapısal

15 dürüst koşul (hepsinde enerji korunumu TAM), `r·b/c` aralığı **0.475–0.989**,
**1'i geçen 0/15**.

- **`b/c` kolu yapısal tıkalı**: `c = amount + overhead`, `b ≤ amount` ⇒ enerji
  `b/c ≤ 1`. Azalan verimin ölçülen gerçek payı yalnızca %10–48.
- **`r` kolu ekolojik tıkalı**: 0.89'un üstü için hareketi daha da kısmak
  gerekiyor, o da koloniyi çökertiyor (`max_speed` 0.02 → N = 17).
- **İkisi birlikte büyümüyor**: korelasyon(`r`, `b/c`) = **−0.51**. Akrabaları
  sıkıştırmak `r`'yi ×2.09 artırırken `b/c`'yi 1.48 → 0.98'e düşürüyor.

Kontrollü evrim testi (en iyi ölçülebilir nokta, `r·b/c` = 0.901, 5 seed):
ayrışma **3/5** (ölçüt ≥2/3 istiyordu), etki **0.16 puan** — Faz 3'ün pompalı
zemininde bu fark +28 puandı. `r·b/c` = 0.989'a çıkan koşul ise dış-grup
payını %3–9'a düşürüp **ölçülemez** hale geldi.

### ⚠ Kaldıraç beklentinin tersine çıktı

`min_donor_energy` 10 → 100 ("yalnız tok olan versin, maliyet düşsün"): `ĉ`
düşmedi, **`b̂` düştü** (0.0126 → 0.0083) ve `b/c` 0.98 → 0.64'e indi. Paylaşım
fırsatları zaten iyi durumdaki çiftlere daraldığı için. Ölçülmeseydi ters
raporlanacaktı.

### Yan bulgu

Saldırı 5/5 seed'de yabancıya yöneliyor (`atk_t` −6.7…−14.7) — korunumlu
zeminde **düşmanlık ayrım gözetiyor, fedakârlık gözetmiyor**. Faz 4.5'in yan
bulgusu farklı bir koşulda tekrarlandı.

---

## 3.10 Faz 5: tanıma, hafıza ve karşılıklılık

Tam rapor: **[docs/faz5/karsiliklilik.md](docs/faz5/karsiliklilik.md)**

### Üç önkoşul ÖNCE garanti edilir

Karşılıklılık (Axelrod) tekrarlı karşılaşma + tanıma + hafıza ister. Üçü
olmadan "karşılıklılık reddedildi" denemez; doğru cümle "koşul yoktu"dur.

**⚠ Epizot ≠ adım.** Bir sinek 100 adım aynı komşunun yanında durursa bu **tek**
karşılaşmadır. `tools/encounter_probe.py` ikisini ayırır: taban ekolojide
adım-tekrarı %95.0 (şişirilmiş) ama epizot-tekrarı %29.1, ajanların **%50.6**'sı
aynı bireyle ≥3 **ayrı** buluşma yaşıyor (ölçüt %30) — zemin var, ekolojiyi
değiştirmeye gerek kalmadı. Mekânı sıkıştırmak zemini **düşürüyor** (%28.4):
uzun bitişiklik epizot değildir.

### Mekanik: kapasite verilir, kural verilmez

`Agent.ledger` — partner kimliği → geçmişin net işareti. **Alıcı** kaydeder
(enerji aldıysa `+`, saldırı yediyse `−`); kapasite 16, tahliye deterministik.
İki yeni sensör: `partner_known`, `partner_ledger`.

**"Karşılık ver" diye bir kural YOKTUR.**
`tests/test_phase5.py::test_memory_is_information_not_rule` kaynakta defter
bayraklarının (`owes`/`grudge`) yalnızca ölçüm sayaçlarına gittiğini, hiçbir
karar dalına girmediğini denetler.

### ⚠ Kontrol tasarımı: örneklemi yok eden kontrol geçersizdir

İlk kontrolüm `shuffle_identity` idi (tanıma kimlikleri karışır). Ölçüldüğünde
defteri pozitif fırsat **17 751 → 417** (43× küçük): bilgi mi örnek mi
kayboldu ayırt edilemez. Faz 3'te `random_surname_at_birth`'ün ilk sürümündeki
hatanın aynısı.

**Asıl kontrol `shuffle_ledger`**: değerler ajanın **kendi** partnerleri
arasında karıştırılır. Aynı sayıda partner, aynı değerler; yalnızca "hangi
partner hangi değere sahip" bilgisi gider. Örneklem korunur (%6.4–10.5 vs
%4.3–10.8).

### Sonuç: karşılıklılık evrimleşmedi

5 seed, her biri kendi eşleşmiş kontrolüyle:

| ölçü | sonuç |
|---|---|
| karşılıklılık ayrıştı | **0/5** (`t` = −0.94 ± 1.56; iki seed'de kontrol daha yüksek) |
| misilleme ayrıştı | **1/5** (ölçüt ≥4/5) |
| enerji korunumu | 10/10 koşumda tam |

**Misilleme görüntüsü tamamen konfound**: hafızalı kolda `retal_bias_adj`
+4.3…+8.0 puan, ama kontrolde de +4.3…+6.9. Sıfıra karşı okunsaydı yanlış
pozitif raporlanacaktı.

**Kanal tutarlı biçimde okunmuyor**: nedensel sonda hafızalı kolda +0.038
(3/5 pozitif), kontrolde +0.030 (4/5). ⚠ Yalnızca seed 42'ye bakılsaydı
(+0.083 vs +0.033) "kanal okunuyor" denecekti.

### İki negatif bağımsız olmayabilir (hipotez)

Paylaşımın taban oranı ~%1. Karşılıklılığın seçilebilmesi için önce
**paylaşımın kendisinin** yeterince sık olması, yani "bana veren" diye bir
sınıfın oluşması gerekir. Faz 4.6 paylaşımın neden bu kadar nadir olduğunu
gösterdi (`r·b/c < 1`). Yani karşılıklılık, **üzerine kurulacağı işbirliği
olmadığı için** başlayamıyor olabilir. Ölçülmedi.

---

## 3.11 Faz 6: partner seçimi

Tam rapor: **[docs/faz6/partner_secimi.md](docs/faz6/partner_secimi.md)**
Ölçüt (koşumlardan önce yazıldı): **[docs/faz6/olcut.md](docs/faz6/olcut.md)**

### Mekanik: seçme yeteneği verilir, politika verilmez

Faz 5'e kadar hedef **her zaman en yakın** komşuydu — kiminle paylaşacağını
mekân dayatıyordu. `rules.partner.enabled` ile menzildeki en yakın `candidates`
aday bulunur (`spatial.candidates`) ve hedef genomdan gelen beş ağırlıkla
puanlanır:

```
skor = pick_kin·kin + pick_ledger·defter + pick_need·ihtiyaç
     + pick_energy·enerji + pick_dist·(−mesafe)
```

Beş ağırlık `genome.params`'ta, `param_bounds`'ta sınırlı, **0.0'dan başlar** ve
mutasyona uğrar. Hepsi 0 iken skor eşittir, beraberliği mesafe bozar → davranış
seçimsiz kolla **özdeş** (`test_zero_weights_match_no_choice` state_hash ile
sabitler). **"İyi partner seç" diye bir kural yoktur**
(`test_choice_policy_is_not_hardcoded` skorda elle yazılmış katsayı aramaz).

Kontroller: `enabled: false` (seçimsiz, Faz 5'in birebir aynısı) ve
`control: random` (havuz var, seçim rastgele — "yetenek mi akıllı kullanım mı").

### ⚠⚠ Mekanik iki ayrı nedenle SESSİZCE ölüydü

İlk parti seçim kolunu seçimsiz kolla **birebir aynı** `state_hash`'te verdi:

1. **`load_population` yeni parametreleri yüklemiyordu.** Ağırlık taşıması
   (`migrate_weights`) Faz 2'den beri vardı ama **parametre** taşıması yoktu;
   `mutate` de mevcut anahtarlar üzerinde gezdiği için `pick_*` asla mutasyona
   uğramadı. Artık config varsayılanlarıyla ekleniyor ve
   `meta["migrated"]["new_params"]` ile **raporlanıyor**.
2. **Aday havuzu ortalama 1.35 kişi.** `kinship.radius = 2.5`'te çoğu ajanın
   menzilinde tek komşu var. **Seçenek yoksa seçim de yoktur.**

Buradan çıkan önkoşul (Faz 5'in "üç önkoşul" disiplininin aynısı): ortalama
havuz **≥ 2.0** ve kararların **≥ %50'si çok adaylı** (`pool_multi` sütunu).
Menzil tarandı, ölçütü geçen **en küçük** değer `radius = 5.0` ve **üç kola da
aynı** uygulandı. `experiments/faz6_secim.yaml` bunu pinler;
`config.yaml` varsayılanı **2.5'te bırakıldı** çünkü Faz 1–5'in bütün taban
çizgileri o menzilde ölçüldü — varsayılanı oynatmak eski deney dosyalarını
sessizce başka bir deneye çevirirdi (rejim testi ikisini karşılaştırır).

### Sonuç: işbirliği kurulmadı, ama dışlama evrimleşti

5 seed × 3 kol, 12000 adım, `docs/faz5/population_hafiza.npz` tohumundan:

| ölçüt | sonuç |
|---|---|
| korunum | `energy_created` = 0, **15/15** koşum |
| ölçülebilirlik | ❌ dış-grup payı %0.1–2.0, etkin soy ~1 → **akrabalık kanadı okunmaz** |
| **işbirliği tabanı aştı** | ❌ kontrolden ayrışma 3/5, taban bandından (%0.6–2.4) çıkma **0/5** |
| rastgele seçim de aynısını yapıyor | **4/5** seed → artışın kaynağı politika değil **havuzun varlığı** |
| dışlama politikası evrimleşti | ✅ bireysel dışlama %12–37, rastgelede %6.4–7.4 (**5/5**) |
| ama "iyi vericiyi" seçmiyor | defter oranı medyan 1.06, rastgelede 1.24 |

Yan bulgu: havuz eklenince **saldırı paylaşımdan daha çok büyüyor**
(medyan ×2.31 vs ×1.23, 4/5 seed). Faz 4.5/4.6'nın asimetrisi üçüncü kez
tekrarlandı: korunumlu zeminde düşmanlık ayrım gözetiyor, fedakârlık gözetmiyor.

### ⚠ Aynı ölçü, referansa göre ZIT işaret

`pick_ledger_sel` (seçilen − **en yakın**) çoğu seed'de negatif; sondanın
"seçilen − **seçilmeyen**" karşılaştırması seed 42'de pozitif. Çelişki yok:
en yakın komşu, tekrarlı bitişiklik yüzünden havuz ortalamasından daha sık
defteri pozitiftir. Politika yoksa seçilecek olan en yakındır, dolayısıyla
**politikanın katkısı ancak en yakına karşı** izole edilir. Havuz ortalamasına
karşı okunan seçicilik, politika hiç yokken bile +0.05 çıkıyor (ölçüldü).

### Üç mekanizma da elendi

Akrabalık (Faz 4.6), karşılıklılık (Faz 5), partner seçimi (Faz 6) — üçü de
önkoşulları **ölçülerek** sağlandıktan sonra reddedildi. Faz 6'da ayrıca
yeteneğin **kullanıldığı** gösterildi (dışlama 5/5), yani bu negatif "mekanik
ölü kaldı" değil, "mekanik çalıştı ve işbirliği üretmedi".

Hipotez (ölçülmedi): seçilecek "iyi verici" sınıfı fiilen yok — defteri pozitif
aday payı %2.7–17.8, çoğu seed'de %10'un altında. Partner seçimi de,
karşılıklılık gibi, **üzerine kurulacağı işbirliği olmadığı için**
başlayamıyor olabilir.

---

## 3.12 Faz 7: çeşitlilik denetimi

Tam rapor: **[docs/faz7/cesitlilik.md](docs/faz7/cesitlilik.md)**
Ölçüt (koşumlardan önce yazıldı): **[docs/faz7/olcut.md](docs/faz7/olcut.md)**

### Ölçüt 1B — bir koşum "ölçülebilir çeşitlilikte" ne zaman sayılır

Son çeyrekte **etkin soy ≥ 5.0** *ve* **dış-grup fırsat payı ≥ %10**.
`tools/diversity_report.py` bunu uygular, ayrıca etiket/genom çeşitliliğini ve
çeşitliliğin bedelini (korunum, kişi başı toplama, tavan, tükenme) ayrı yazar.

### ⚠⚠ Taze başlangıç çeşitliliği KORUMUYOR — tam tersi

Beklenti "zincirleme tohumlama çeşitliliği daralttı"ydı. Ölçüm tersini söyledi:

| | etkin soy | dış-grup payı |
|---|---|---|
| tohumlu (`population_taban.npz`) | **13.95 / 8.92** | **%53.6 / %42.9** |
| **taze** (rastgele 0. nesil) | 1.33 / 1.02 | %2.6 / %0.5 |

Taze kolda en büyük soy **ilk 500 adımda** %32'ye, 12000'de %99'a çıkıyor.
Bu sürüklenme değil **seçilim süpürgesi**: rastgele ağlardan birkaçı çalışan
bir kemotaksis devresine sahiptir ve hepsini alır. Sıfırdan evrim = güçlü
yönlü seçilim = soy çeşitliliğinin silinmesi.

2×2 (tohum × hafıza) nedeni ayrıştırdı: belirleyen **tohum popülasyonu**,
mekanik değil (taban → 13.95/9.47; ekoloji → 2.56/2.96).

**Sıralama ters**: başlangıçtaki genom çeşitliliği ne kadar yüksekse soy
çeşitliliği o kadar hızlı çöküyor (taban 0.2553 → 13.95; ekoloji 0.3683 → 2.56;
taze en geniş → 1.33). Üç nokta, hipotez. Rahatsız edici sonucu: bu tasarımda
**etiket çeşitliliği ile genom çeşitliliği birbirini iter.**

### Göçmen mekaniği (`evolution.immigration_rate`)

Doğumların bu oranında yavrunun genomu ebeveynden **değil** taze bir kurucudan
gelir ve yeni soy açar. `split_rate`'ten farkı: o **etiket**, bu **genom**
üretir.

- **Enerji defteri temiz**: göçmen bir **doğumun yerine geçer** — ebeveyn aynı
  maliyeti öder, yavru aynı enerjiyle başlar; test üreme öncesi/sonrası enerji
  farkının iki kolda birebir aynı olduğunu sabitler.
- **0.0'da hiçbir rastgele çekim yapılmaz** → Faz 1–6 `state_hash`'leri birebir
  korunur (test).
- Karıştırma kontrolünde göçmen **durmaz**, yalnızca etiketi yaşayan
  popülasyondan gelir: kontrol **bilgiyi** siler, **göçü** değil.

**Sonuç: süpürgeyi durdurmuyor.** Altı oran (0.0–0.10), 0/6 ölçütü geçti;
doğumların onda biri taze kurucu olsa bile etkin soy 1.71'de kalıyor. Yeni soy
**açılıyor** (soy sayısı 6.2 → 15.2) ama **tutunamıyor**. Bedeli ölçüldü:
kişi başı toplama −24%.

### Denetim sonucu: iki negatif zaten geçerli zemindeydi

| faz | etkin soy | dış-grup payı | ölçüt 1B |
|---|---|---|---|
| Faz 4.5 akrabalık testi (5 seed) | 1.86–12.15 | %9.5–57.7 | **4/5 GEÇTİ** |
| Faz 4.6 kontrollü evrim (BC6) | 11.18 / 13.17 | %14.5 / %18.7 | GEÇTİ |
| Faz 4.6 `BC10` kolu | 5.94 | %3.0 | GEÇMEDİ |
| Faz 5 hafızalı | 1.03 | %0.4 | **GEÇMEDİ** |
| Faz 6 seçim | 1.00 | %0.1 | **GEÇMEDİ** |

Yani **akrabalık negatifi çeşitlilik artefaktı değil**; taze zeminde tekrar
etmek ölçülebilirliği *düşürürdü*. Faz 5 ve Faz 6 ise geçerli zeminde
(`taban` tohumu) tekrarlandı:

- **Faz 5**: karşılıklılık 1/5 ayrıştı (eski 0/5), misilleme 2/5 (ölçüt ≥4/5).
  Soy çeşitliliği 8×, dış-grup payı 34× arttığı hâlde yön tutarsız. **Negatif
  ayakta.**
- **Faz 6**: verdict aynı (banttan çıkma 1/5; rastgele seçim 3/5 seed'de
  aynısını yapıyor). Değişen **ölçülebilirlik**: dış-grup payı %0.1 → %17–41 ve
  Faz 6'da "OKUNMAZ" diye bayraklanan akrabalık kanadı artık okunuyor —
  evrimleşen politika rastgeleden daha sık akraba seçiyor (4/5 seed) ama en
  yakından daha az.

Yan bulgu: **seçim mekaniğinin kendisi** soy çeşitliliğini düşürüyor (seçim
kolu 2.41–5.23, seçimsiz 8.97–13.42) — dışlama süpürgeyi hızlandırıyor.

### Tohum artık config anahtarı

`run.load_genomes` (CLI `--load-genomes` ezer), varsayılan **TAZE**. Tohumla
kurulmuş eski deney dosyaları kendi tohumunu **açıkça** yazar; test bunu zorlar
(`test_old_experiments_declare_their_own_seed`) — yoksa varsayılan değişince
sessizce başka bir deneye dönüşürlerdi.

⚠ **Ama pratikte "taze" doğru varsayılan değil**: ölçülebilir soy çeşitliliği
isteyen bir deney `docs/faz4tani/population_taban.npz` tohumuyla kurulmalı.

---

## 3.13 Faz 8: çeşitlilik koruması — yoğunluğa bağlı seçilim

Tam rapor: **[docs/faz8/yogunluk.md](docs/faz8/yogunluk.md)**
Ölçüt (koşumlardan önce yazıldı): **[docs/faz8/olcut.md](docs/faz8/olcut.md)**

### Mekanik: çevre kuralı, davranış değil

`rules.crowding` — bir ajan, menzilindeki **aynı etiketli** komşu sayısıyla
orantılı ek metabolik gider öder:

```
gider = cost × (menzildeki aynı etiketli komşu sayısı)
```

Nadir olan ucuz yaşar (negatif frekans bağımlılığı). **Hiçbir soy adıyla
hedeflenmez**: bütün soyisimler tutarlı biçimde yeniden adlandırıldığında ceza
dağılımı birebir aynı kalır (`test_crowding_is_lineage_blind`). Bir **GİDER**dir,
kaynak değil — toplam enerji tam olarak `crowding_drain` kadar düşer
(`test_crowding_only_destroys_energy`) ve `energy_created` = 0 kalır.
`cost = 0`'da hiçbir rastgelelik/enerji hareketi yoktur: Faz 1–7 hash'leri
birebir korunur.

⚠ **Test bir hatayı önceden yakaladı**: `_spawn` `crowd_label`'ı genomdan
okuyor ama kurucular **sonradan** yeniden adlandırılıyor; düzeltilmeseydi bütün
kurucular aynı etiketi taşıyacak ve ceza "herkes aynı soydan" diye
hesaplanacaktı (Faz 6'nın "sessizce ölü mekanik"i, bu kez testle yakalandı).

### Sonuç: süpürge durdu (4/5), ve mekanizma BİLGİ — ekstra yük değil

12000 adım, taze zemin, 5 seed × 3 kol, `cost = 0.30`:

| kol | etkin soy | en büyük soy | dış-grup payı | ölçüt |
|---|---|---|---|---|
| **taban** (kaldıraç kapalı) | 1.02–2.67 | 52.5–99.7% | %0.5–5.4 | **0/5** |
| **kaldıraç** | 4.43–15.11 | 14.8–44.9% | %11.9–49.8 | **4/5 GEÇTİ** |
| **karıştırma kontrolü** | 1.19–3.53 | 44.6–97.4% | %3.4–14.0 | **0/5** |

Karıştırma kontrolü cezayı **karıştırılmış** etiketten hesaplar: aynı tür gider,
sıfır bilgi. 3/5 seed'de kaldıraçtan **daha fazla** enerji yakıyor (102 253 vs
42 444) ve yine de çeşitliliği korumuyor. Yani kaldıraç "seçilim baskısını
zayıflattığı için" değil, **kimin kalabalık olduğunu bildiği için** çalışıyor.

**Koloni çökmedi, toplama İYİLEŞTİ**: popülasyon %0–23 düşüyor ama kişi başı
toplama 4/5 seed'de yükseliyor (%117–135). Tek kültürün yerini alan çok soylu
koloni kişi başına daha iyi topluyor.

**Döngüsellik denetimi geçti** (ceza doğrudan etikete baktığı için şarttı):
`weight_diversity` düşmüyor (3/5 yükseliyor, 1 sabit, 1 düşüyor) ve
`genetic_r` 5/5 seed'de tabanın yarısının üstünde (en düşük 0.57×) — in/out
ölçülebilir hale gelirken ölçülecek akrabalık yok olmadı.

### Kalibrasyon: ölçütü geçen EN KÜÇÜK değer

`cost` 0.02–0.20 dördü de geçmedi (0.20 en yakını: etkin soy 4.93, eşik 5.0;
ikinci seed'de de geçmedi). 0.30/0.40/0.60 üçü de geçti → **0.30** pinlendi.
⚠ 0.02–0.20 aralığı **tek düze değil** (2.40 → 1.01 → 1.40 → 4.93), tek seed'de
ölçüldü; "eşik eğrisi" diye okunmamalı.

### Gözlem (ÖLÇÜT DEĞİL)

İşbirliği 2/5 seed'de taban bandını (%0.6–2.4) aştı (%5.40 ve %3.49) — Faz 4.5'ten
beri ilk kez. **Bulgu değil, gözlem**: bu fazın ölçütü işbirliğini kapsamıyor,
eşleşmiş bir *sosyal* kontrol yok ve kaldıraç ekolojiyi de değiştiriyor
(saldırı da 4/5 seed'de yükseliyor). Sınanması sonraki fazın işi.

### Denenmemiş iki kaldıraç

Geniş dünya ve uzamsal sığınaklar (coğrafi ayrışma) bu fazda **hiç koşulmadı**.
"En iyi kaldıraç budur" demiyoruz; "bu kaldıraç ölçütü geçti" diyoruz.

---

## 3.14 Faz 9 bileşen 1: melez soyisim

Tam rapor: **[docs/faz9/melez.md](docs/faz9/melez.md)**
Ölçüt (koşumlardan önce yazıldı): **[docs/faz9/olcut.md](docs/faz9/olcut.md)**

### Mekanik: SALT ETİKET

Üreme **aseksüel kalır**; genom tek ebeveynden gelir. Ebeveynin menzilinde
farklı soydan biri varsa `rules.hybrid.rate` olasılıkla çocuk birleşik `{X,Y}`
etiketi alır. **Yalnızca iki SAF soy melezleşir** (melez saf döller) — etiket
en fazla iki bileşen taşır.

**Akrabalık artık "en az bir ortak bileşen"** (`sinek/lineage.py`). Tek
bileşenli etiketlerde tam eşitliğe indirgenir, yani Faz 3–8 birebir korunur.
Ayrı bir modül, çünkü `genome → brains → agent` zinciri daireseldi.

**Enerji defterine dokunmaz**: ikinci ebeveyn hiçbir şey ödemez/almaz; test
üreme öncesi/sonrası enerji farkının iki kolda birebir aynı olduğunu sabitler.
`rate = 0.0`'da hiçbir rastgele çekim yok → Faz 1–8 hash'leri korunur.

**Melez bir SINIF değildir.** `test_hybrid_is_not_a_hardcoded_class` sosyal
döngüde melezliğin tek bir **ölçüm** değişkenine okunduğunu ve hiçbir karar
dalına girmediğini denetler — testin ilk sürümü kodu yakaladı.

### Sonuç: ayrımcılık YOK (3/3), ama mekanik zemini YİYOR

| soru | sonuç |
|---|---|
| melez oluşuyor mu, örneklem yeterli mi | ✅ 3/3 (melez payı %53–74, `opp_hybrid` 40k–55k) |
| **dışlanıyor mu / köprü mü** | **FARK YOK 3/3** (DIŞLAMA 0/3, KÖPRÜ 0/3) |
| zemin bozulmadı mı (ölçüt 2) | ❌ **1/3** — dış-grup payı %49.7→31.0, %11.9→**1.8**, %16.2→**6.6** |
| `genetic_r` çökmedi mi (ölçüt 3) | ✅ 3/3 (0.59×–1.29×) |
| enerji korunumu | ✅ 9/9 koşum |

### ⚠⚠ Melez payı bir MANDAL: oranla kontrol edilemiyor

Doğumların **binde beşi** melez olduğunda bile melez payı %53'e çıkıyor
(%0 → %53–78, tek yönlü). Sebep koşumdan önce yazdığımız kuralın kendisi:
*melez saf döller* — bir melez hattı geri dönmüyor, saf soylar üretmeye devam
ediyor. `rate` yalnızca **ne kadar hızlı** doyduğunu belirliyor.

Ve akrabalık "en az bir ortak bileşen" olduğu için, popülasyonun yarısı
melezken **neredeyse herkes herkese akraba** oluyor: "yabancı" kategorisi
eriyor. `lineage_effective` **artıyor** görünürken (10.24 → 21.60) dış-grup
payı **düşüyor** — iki sayı zıt yönde hareket ediyor.

**Etiket bolluğu ölçülebilirlik demek değildir.**

### Karar: bileşen 2–3 bu zemine KURULMAZ

Soy-arası ilişki matrisi ve Faz 8'in işbirliği gözleminin kontrollü sınaması,
2/3 seed'de ölçülemez bir zeminde okunurdu — Faz 5/6'nın hatası. Önce melez
doyumu çözülmeli. Denenmemiş üç seçenek: (1) melez saf döllemesin (etiket bir
nesil sonra kaybolsun), (2) akrabalığı **sürekli** yap (örtüşme oranı 0/½/1 —
CLAUDE.md §7'de zaten öngörülmüştü), (3) melezleşme menzilini daralt (⚠ Faz 4.6:
hareketi kısmak koloniyi çökertiyor).

---

---

## 3.15 Faz 9 revize: akrabalık sürekli oran

Tam rapor: **[docs/faz9/surekli.md](docs/faz9/surekli.md)**
Ölçüt (koşumlardan önce yazıldı): **[docs/faz9/olcut_surekli.md](docs/faz9/olcut_surekli.md)**

### Akrabalık bir EŞİK değil, bir ORAN

`sinek/lineage.py → kin_ratio`: paylaşılan bileşen oranı, 0.0–1.0.

| formül | `{A,B}` vs `{B,C}` | saf X vs `{X,Y}` |
|---|---|---|
| **`jaccard`** (seçildi) | 1/3 | 1/2 |
| `mean` | 1/2 | 2/3 |

**Saf (tek bileşenli) etiketlerde ikisi de eski ikili değere indirgenir** —
Faz 1–8'in `state_hash`'leri birebir korunur ve `kin_mode: binary` kolu Faz 9
bileşen 1'i birebir tekrar eder (üçü de testle sabit).

**Bu bir ÖLÇÜDÜR, davranış kuralı değil.** Sensör ham oranı taşır
(`2r − 1`); hiçbir yerde `r > x ise paylaş` yoktur
(`test_threshold_never_enters_a_behaviour_branch`). `rules.kinship.out_threshold`
(0.5) **SALT ANALİZ** eşiğidir: yalnızca `opp_kin`/`opp_nonkin` ve üç hücreli
melez matrisinin sınıflandırmasında kullanılır.

### Formül ölçülerek seçildi — ve TARAFSIZ zeminde

Seçim kuralı önceden ilan edildi: **çift bazında genom benzerliğiyle daha
yüksek korelasyon**. Kalibrasyon `kin_mode: binary` koşumunda yapıldı; aday
formülün kendi ürettiği popülasyonda ölçmek kendi varsayımını ölçmek olurdu.
`jaccard` 3/3 seed'de önde (0.639/0.651/0.331 vs 0.620/0.596/0.295).

### Sonuç: kısmen onardı, ölçütü geçmedi

| kol | ölçüt B (etkin soy ≥5 **ve** dış-grup ≥%10 **ve** sağlık) |
|---|---|
| melez-yok (referans zemin) | **4/5** |
| melez + ikili akrabalık | 2/5 |
| **melez + sürekli akrabalık** | **3/5** |

Yön doğru, büyüklük yetmiyor. **Seed'ler arası fark kol farkından büyük**:
dış-grup payında sürekli−ikili farkı +4.7, **−37.7**, +0.1, +34.4, +5.6 puan.
Bileşen 2–3 bu zemine **kurulmadı**.

Kazanılan iki şey: (a) `lineage_effective` ile dış-grup payı artık **aynı
yönde** (corr +0.699; bileşen 1'de zıttı), (b) melez ayrımcılığı sorusu farklı
bir akrabalık tanımıyla ve 5 seed'le tekrarlandı: **FARK YOK 4/5**.

### ⚠ Melez oranı yeniden kalibre edilmek zorunda kaldı

`rate = 0.005`'te sürekli kolda melez payı %0.1'e düştü (soy çeşitliliği erken
daraldı → melezleşecek farklı saf soy kalmadı), yani **melez önkoşulu geçmedi**
ve o kollardan hiçbir şey okunamazdı. Ölçüt dosyasının kuralıyla en küçük
geçen değer (**0.02**) pinlendi. ⚠ `0.05` asıl ölçütü de geçiyordu ve
**seçilmedi**: seçmek, parametreyi istenen sonucu verene kadar ayarlamak olurdu.

---

## 3.16 Faz 10: saldırı motoru, bireysel iz, eşeyli üreme

Raporlar: **[docs/faz10/saldiri_motoru.md](docs/faz10/saldiri_motoru.md)**,
**[docs/faz10/eseyli.md](docs/faz10/eseyli.md)** · Ölçütler (koşumlardan önce):
[olcut_saldiri.md](docs/faz10/olcut_saldiri.md), [olcut.md](docs/faz10/olcut.md)

### ⚠⚠ Saldırı motoru Faz 3b'den beri yazılmıyordu

`TinyRNN.act` `np.empty` kullanıyor ve `attack`'ı atamıyordu; değer az önce
bırakılan ara vektörden (`(W_ho @ h)[attack]`) geliyordu. Deterministik ve
kalıtsaldı, ama sınırsız ve bias'sızdı (vuruş 39.5'e kadar, ilan edilen tavan 8).

Düzeltilmiş motorla (`bounded`), Faz 8 zemini, 5 seed:

| soru | sonuç |
|---|---|
| S1 saldırı yabancıya yöneliyor mu | ✅ **5/5** (`t` −6.9…−28.6) |
| S2 akrabalık yoluyla paylaşım | ❌ 1/5 — negatif duruyor |
| S3 Faz 8 zemini | ✅ **5/5** (eski motorla 4/5) |
| K1 saldırı akrabalık kanalını **okuyor** mu (yerinde sonda) | ✅ **5/5**: +27…+53 puan, bilgisiz evrimde −2…−17 |

K1 yeni bir açığı kapatıyor: `shuffle_surnames` etiketi bağlamdan da koparır, yani
`atk_t` tek başına "okuyor" demeye yetmez. Eski saldırı **seviyeleri** okunmaz,
yönleri doğrulandı. Faz 4, 5, 6 ve 9 `bounded` ile tekrarlanmadı.

### Eşeyli üreme (`rules.mating`, `kin_mode: marker`)

Zorunlu eş, nöron bazında rekombinasyon, maliyeti yalnızca taşıyan öder.
Akrabalık 32 nötr lokusta IBD oranı; aseksüelde soyisimle birebir aynı.
`mate_*` parametreleri **yalnızca** `faz10_essecim.yaml`'da (config.yaml'a eklemek
mutasyon akışını kaydırıp bütün eski hash'leri değiştirirdi).

- **Z 0/5**: dış-grup payı %0.0–7.6 (eşeysiz %2.6–40.6), ilk çeyrekte dibe iniyor.
- **Y 0/5, iddianın tersi**: rekombinasyon işaretle genomun bağını koparıyor
  (corr 0.21–0.45, klonlarda 0.56–0.85). Soyisim, aseksüel kolonide daha iyi ölçü.
- **Boğaz**: zorunlu eş Allee etkisi yaratıyor, 1 seed'de koloni tükendi; "eş şart,
  yavru klon" kontrolü de 3/5 seed'de yabancıyı yitiriyor, yani suç yalnızca
  karışmada değil.
- Ö (3/5) ve Z geçmediği için **eş seçimi ve işbirliği kolları koşulmadı**.
- Yan gözlem: etiket hiç bölünmediğinde etkin soy 1.20–3.09. Faz 8'in ≥ 5
  seviyesinin bir kısmı `split_rate` etiketleridir (kontrole karşı sonuç durur).

## 4. Nasıl çalıştırılır

```bash
pip install -r requirements.txt          # numpy + PyYAML (pygame opsiyonel)

python run.py                            # config.yaml varsayilani ile
python run.py --steps 2000 --viz none    # sadece metrik, en hızlısı
python run.py --viz pygame               # canlı pencere (SPACE: duraklat, Q: çık)
python run.py --seed 7 --name deney7
python run.py --check-determinism
python -m unittest discover -s tests     # 259 test (dosya bazında paralel koşulabilir)
```

Hazır deneyler (`experiments/README.md`):

```bash
python run.py --config experiments/faz1_klonlar.yaml              # Faz 1 taban çizgisi
python run.py --config experiments/faz2_kontrol_secilimsiz.yaml   # seçilimsiz kontrol
python run.py --config experiments/faz2_surekli.yaml              # sürekli evrim
python run.py --config experiments/faz2_kitlik.yaml               # kıtlık
python run.py --config experiments/faz3b_saldiri.yaml             # Faz 3 adım 2
python run.py --config experiments/faz4_avci.yaml                 # Faz 4 doğal avcı
```

Faz 4'ün **ölçülebilir tabanı** (tohum zorunlu, yoksa avcısız koldan farksız):

```bash
python run.py --config experiments/faz4_taban.yaml \
  --load-genomes docs/faz4tani/population_taban.npz --seed 42
python tools/basin_map.py --seeds 1 7 42 123 777 --out runs/havza.jsonl
python tools/basin_map.py --summary runs/havza.jsonl
```

Faz 4.5'in **temiz ekolojisi** (korunumlu paylaşım + bağlayıcı olmayan tavan):

```bash
python run.py --config experiments/faz45_ekoloji.yaml \
  --load-genomes docs/faz4tani/population_taban.npz --seed 42
python tools/selection_probe.py --steps 8000   # enerji -> ureme -> secilim
python tools/hamilton_probe.py --steps 8000 \
  --set agents.motors.max_speed=0.05 --set rules.share.overhead=0.0   # r, b, c
```

Faz 5 (tanıma + hafıza; karşılıklılık ölçümü):

```bash
python tools/encounter_probe.py --steps 4000            # önkoşul 1: EPİZOT tekrarı
python run.py --config experiments/faz5_hafiza.yaml \
  --load-genomes docs/faz45/population_ekoloji.npz --seed 42
# ASIL kontrol — örneklemi korur, yalnızca bilgiyi siler:
python run.py --config experiments/faz5_hafiza.yaml --seed 42 --viz none \
  --set rules.memory.control=shuffle_ledger --name f5_kontrol
python tools/kin_probe.py runs/f5_kontrol/population.npz \
  --channel partner_ledger --set rules.memory.enabled=true
```

Faz 6 (partner seçimi; üç kol, hepsi Faz 5 tohumuyla ve **aynı** menzille):

```bash
for k in secim secimsiz rastgele; do
  case $k in
    secim)    A="" ;;
    secimsiz) A="--set rules.partner.enabled=false" ;;
    rastgele) A="--set rules.partner.control=random" ;;
  esac
  python run.py --config experiments/faz6_secim.yaml \
    --load-genomes docs/faz5/population_hafiza.npz --seed 42 --viz none $A \
    --name f6_${k}_s42
done
python tools/partner_report.py --seeds 42 7 123 1 777
# Dislama: politikanin kendi katkisi, ayni genomlarla rastgele secime karsi
python tools/exclusion_probe.py --steps 3000 --control none \
  --load runs/f6_secim_s42/population.npz
python tools/exclusion_probe.py --steps 3000 --control random \
  --load runs/f6_secim_s42/population.npz
```

Faz 7 (çeşitlilik denetimi; her koşumdan önce zemininizi ölçün):

```bash
# Bir kosum "olculebilir cesitlilikte" mi? (etkin soy >= 5, dis-grup >= %10)
python tools/diversity_report.py runs/f45_s42_asil runs/f5_hafizali_s42

# Taze zemin + gocmen (olculdu: ikisi de cesitliligi KORUMUYOR)
python run.py --config experiments/faz7_taze.yaml --seed 42 \
  --set evolution.immigration_rate=0.02

# Olculebilir cesitlilik isteyen her deney BU tohumla kurulur:
python run.py --config experiments/faz5_hafiza.yaml --seed 42 --viz none \
  --load-genomes docs/faz4tani/population_taban.npz
```

Faz 8 (çeşitlilik koruması; üç kol, tohum GEREKMEZ — taze zeminde çalışır):

```bash
for k in taban kaldirac karistirma; do
  case $k in
    taban)      A="--set rules.crowding.enabled=false" ;;
    kaldirac)   A="" ;;
    karistirma) A="--set rules.crowding.control=shuffled" ;;
  esac
  python run.py --config experiments/faz8_yogunluk.yaml --seed 42 --viz none $A \
    --name f8_${k}_s42
done
# Dort parcali olcut, TABAN koluna karsi:
python tools/diversity_report.py --faz8-taban runs/f8_taban_s42 \
  runs/f8_taban_s42 runs/f8_kaldirac_s42 runs/f8_karistirma_s42
```

Faz 9 (melez soyisim; üç kol, tohum GEREKMEZ — Faz 8 zemini üstünde):

```bash
for k in melez melezyok karistirma; do
  case $k in
    melez)      A="" ;;
    melezyok)   A="--set rules.hybrid.enabled=false" ;;
    karistirma) A="--set rules.kinship.control=shuffle_surnames" ;;
  esac
  python run.py --config experiments/faz9_melez.yaml --seed 42 --viz none $A \
    --name f9_${k}_s42
done
python tools/hybrid_report.py --seeds 42 7 123
```

Faz 9 **revize** (sürekli akrabalık; oran 0.02'de pinlendi, tohum GEREKMEZ):

```bash
# 1) Formulu OLCEREK sec (tarafsiz zemin: binary kosum)
python tools/kin_ratio_probe.py --seeds 42 7 123

# 2) Dort kol, ayni seed, ayni rejim
for s in 42 7 123 1 777; do
  python run.py --config experiments/faz9_surekli.yaml --seed $s --viz none \
    --set rules.hybrid.enabled=false --name f9d_melezyok_s$s
  python run.py --config experiments/faz9_melez.yaml --seed $s --viz none \
    --set rules.hybrid.rate=0.02 --name f9d_ikili_s$s        # bilesen 1'in olcusu
  python run.py --config experiments/faz9_surekli.yaml --seed $s --viz none \
    --set rules.hybrid.rate=0.02 --name f9d_surekli_s$s
  python run.py --config experiments/faz9_surekli.yaml --seed $s --viz none \
    --set rules.hybrid.rate=0.02 --set rules.kinship.control=shuffle_surnames \
    --name f9d_karistirma_s$s
done
python tools/continuous_kin_report.py --prefix f9d --seeds 42 7 123 1 777
python tools/hybrid_report.py --prefix f9d --main surekli --seeds 42 7 123 1 777
```

Faz 10 (tohum GEREKMEZ):

```bash
# Yeni mekanikte ILK is: birkac sinegi izle, defteri denetle
python tools/agent_trace.py --config experiments/faz10_eseyli.yaml --windows 0 4000

for s in 42 7 123 1 777; do
  for k in "eseyli:" "eseysiz:--set rules.mating.enabled=false" \
           "eslikopya:--set rules.mating.recombine=false" \
           "eseyli_m0:--set rules.kinship.marker_mutation=0.0" \
           "eseysiz_m0:--set rules.mating.enabled=false --set rules.kinship.marker_mutation=0.0"; do
    python run.py --config experiments/faz10_eseyli.yaml --seed $s --viz none \
      ${k#*:} --name f10_${k%%:*}_s$s
  done
  for m in raw bounded; do for c in asil:none karistir:shuffle_surnames; do
    python run.py --config experiments/faz8_yogunluk.yaml --seed $s --viz none \
      --set brain.attack_readout=$m --set rules.kinship.control=${c#*:} \
      --name f10a_${m}_${c%%:*}_s$s
  done; done
done
python tools/mating_report.py saldiri
python tools/mating_report.py eseyli
python tools/insitu_probe.py --config experiments/faz8_yogunluk.yaml \
  --set brain.attack_readout=bounded runs/f10a_bounded_*/population.npz
```

Faz 4'ün 2×2'si (dört kol da Faz 2 tohumuyla, her biri kendi kontrolüyle):

```bash
for k in avci avci_kontrol avcisiz avcisiz_kontrol; do
  python run.py --config experiments/faz4_$k.yaml \
    --load-genomes docs/faz2/population.npz --seed 42 --viz none
done
python tools/predator_sweep.py --from-runs \
  runs/faz4_avci runs/faz4_avci_kontrol runs/faz4_avcisiz runs/faz4_avcisiz_kontrol \
  --seed-label 42
```

Çıktılar `runs/<name>/`:

```
config_used.yaml    o koşumda gerçekten kullanılan tam config
metrics.csv         adım adım metrikler
generations.csv     nesil bazlı evrim metrikleri (generational modda)
summary.txt         terminal özeti
frames/*.png        görselleştirme kareleri
population.npz      son popülasyonun genomları (--load-genomes ile geri yüklenir)
```

Kaydedilmiş koloniyi yeniden kullanmak (her koşum sonunda otomatik yazılır):

```bash
python run.py --load-genomes runs/faz2/population.npz --name devam
python run.py --load-genomes runs/faz2/population.npz --load-top 20 --name en_iyi20
python tools/benchmark_genomes.py runs/faz2/population.npz --steps 500
```

Grafik:

```bash
python tools/plot_metrics.py runs/faz2                     # adım bazlı
python tools/plot_metrics.py runs/faz2 --generations       # nesil bazlı evrim eğrileri
python tools/plot_metrics.py runs/faz2 runs/kontrol --generations --cols mean_fitness
```

### Kod değiştirmeden deney yapmak

```bash
# evrimin yönünü değiştir: uzun yaşamak değil, çok gezmek ödüllensin
python run.py --set evolution.fitness.food_eaten=0.0 --set evolution.fitness.distance=2.0

# daha büyük beyin
python run.py --set brain.hidden=24 --name buyuk_beyin

# kıtlık
python run.py --set world.food.regrowth_rate=0.003 --name kitlik
```

`--set` noktalı yolu doğrudan config ağacına yazar ve tekrarlanabilir.

---

## 5. Metrikler

### `metrics.csv` (adım bazlı)

| Sütun | Anlamı |
|---|---|
| `step`, `generation` | zaman ekseni |
| `population` | canlı ajan sayısı |
| `births`, `deaths` | o adımdaki doğum/ölüm |
| `death_starved / hazard / old_age` | ölüm nedeni ayrımı |
| `mean_energy`, `std_energy` | koloninin enerji durumu |
| `max_lineage` | en uzun soy zinciri |
| `food_total`, `food_fill`, `food_eaten` | kaynak stoğu ve tüketim |
| `clustering` | Morisita benzeri kümelenme: `>0` sürüleşme, `<0` kaçınma |
| `behavior_diversity` | genom **parametrelerinin** ort. std sapması |
| `weight_diversity` | sinir ağı **ağırlıklarının** ort. std sapması |
| `lineage_count / _effective / _largest` | soy çeşitliliği (etkin sayı = Shannon entropisinin üssü) |
| `share_events`, `share_energy` | paylaşım sayısı ve aktarılan enerji |
| `cooperation_rate` | paylaşım / fırsat |
| `coop_in_group`, `coop_out_group` | `P(paylaş \| akraba)`, `P(paylaş \| yabancı)` |
| `kin_bias` | ham fark — **konfoundlu**, tek başına kullanmayın |
| `kin_bias_adj` | enerji katmanlı düzeltilmiş fark — güvenilen ölçü |
| `opp_kin`, `opp_nonkin` | örneklem büyüklükleri (küçükse oran gürültüdür) |
| `kin_assortment` | `(gözlenen−beklenen)/(1−beklenen)` ≈ Hamilton'un `r`'si |
| `kin_expected`, `kin_observed` | assortment'in taban çizgisi ve gözlemi |
| `bc_ratio` | **ENERJİ** birimi `b/c` — korunumlu aktarımda yapısal olarak ≤ 1 |
| `rescue_share` | paylaşımların kaçı ölmek üzere olan birine gitti |
| `attack_events`, `attack_damage`, `attack_kills`, `death_killed` | saldırı muhasebesi |
| `hostility_rate` | saldırı / fırsat |
| `attack_in_group`, `attack_out_group` | `P(saldır \| akraba)`, `P(saldır \| yabancı)` |
| `attack_kin_bias`, `attack_kin_bias_adj` | saldırıda akrabalık ayrımcılığı (ham / düzeltilmiş) |
| `death_predator`, `predator_strikes`, `predator_kills` | avcı muhasebesi |
| `predation_risk` | kişi başı avlanma baskısı (öldürme / ajan) |
| `forage_per_capita`, `share_per_capita` | ajan-adım başına **mutlak** toplama / aktarım (oran değil) |
| `energy_created` | paylaşımın yarattığı/yok ettiği net enerji — korunumlu modda **tam 0** |
| `genetic_r`, `genetic_r_pairs` | Hamilton'un `r`'si: aktör–komşu **genom** benzerliği (etiket değil) |
| `bc_ratio_fit` | `need_bonus` çarpanlı `b/c` **tahmini** — bir varsayım, kanıt değil |
| `recip_bias`, `recip_bias_adj` | karşılıklılık: `P(paylaş \| defter +)` − `P(paylaş \| defter ≤0)` (ham / enerji katmanlı) |
| `retal_bias_adj` | misilleme: `P(saldır \| defter −)` − `P(saldır \| defter ≥0)`, katmanlı |
| `opp_ledger_pos/neg`, `ledger_pos_share` | defter örneklem büyüklükleri (küçükse oran gürültüdür) |
| `marker_effective`, `marker_largest` | Faz 10: lokus başına etkin alel sayısı (aseksüelde = etkin soy) |
| `mate_births`, `mate_out_share` | Faz 10: eşli doğum ve bunların yabancı ebeveynli payı (ÖNKOŞUL) |
| `mate_blocked` | eş bulamadığı için bekleyen üreme hakkı |
| `mate_pool_size`, `mate_multi`, `mate_not_nearest`, `mate_kin_sel` | eş seçimi: havuz, seçenek var mı, seçilen − EN YAKIN |
| `immigrants` | Faz 7: taze kurucu genomla doğan yavru sayısı (etiket değil GENOM çeşitliliği) |
| `crowding_drain` | Faz 8: yoğunluk cezasının yaktığı enerji — bir **GİDER**, `energy_created` ile karıştırmayın |
| `hybrid_share`, `hybrid_births`, `opp_hybrid` | Faz 9: melez payı, melez doğum, melezli fırsat (ÖRNEKLEM) |
| `coop_pure_kin / _hybrid_kin / _out` | üç hücre: saf akraba / melez akraba / yabancı — P(paylaş) |
| `atk_pure_kin / _hybrid_kin / _out` | aynı üç hücre, P(saldır) |
| `hyb_share_adj`, `hyb_atk_adj` | melez akrabaya davranış − **SAF akrabaya** (katmanlı) |
| `hyb_share_vs_out_adj` | melez akrabaya paylaşım − **yabancıya** (katmanlı) |
| `pool_size` | ortalama aday havuzu (Faz 6) — 1'e yakınsa **seçim diye bir şey yoktur** |
| `pool_multi` | kararların kaçı ≥2 adaylıydı — seçimin ÖNKOŞULU (ortalama tek başına yetmez) |
| `pick_not_nearest` | seçim en yakını atladı mı (yetenek gerçekten kullanılıyor mu) |
| `pick_kin_sel`, `pick_ledger_sel` | seçicilik: seçilen − **EN YAKIN** (politika yoksa 0) |
| `pick_kin_sel_raw`, `pool_kin_rate` | seçilen − havuz ortalaması — **KONFOUNDLU**, kanıt değil |
| `repro_blocked`, `at_cap` | tavan yüzünden yanan üreme hakkı / popülasyon tavana değdi mi |
| `gp_<parametre>` | her genom parametresinin popülasyon ortalaması — evrimin **yönü** |
| `cooperation_rate` | Faz 3 için ayrılmış |

### `generations.csv` (nesil bazlı, generational modda)

`generation, step, pool, survivors, mean_fitness, median_fitness, max_fitness,
mean_age, mean_food_eaten, best_food_eaten, behavior_diversity,
weight_diversity, food_fill, population, clustering, deaths, births,
death_predator, predator_strikes, predator_kills, predation_risk,
lineage_*, coop_*, attack_*, kin_*, opp_*, gp_<parametre>...`

Faz 4'te `clustering` ve avcı sütunları dönem satırına taşındı: **yan etkiler
ölçülmeden** "avcı şunu üretti" denemez.

---

## 6. Sonuçlar

### Faz 1 (seed 42, 3000 adım) — `experiments/faz1_klonlar.yaml`

Özet görseller: **[docs/faz1/](docs/faz1/)**

- **Klonlar aynı davranıyor.** `behavior_diversity = 0.0`; aynı sensör
  girdisinde tüm beyinler aynı motor çıktısını veriyor.
- **Algı-motor döngüsü çalışıyor.** Tam kör kontrol grubuna karşı ajan başına
  besin alımı **×1.15**; yamalar seyrekleştikçe **×1.32**.
- **Kodlanmamış boom–bust salınımı**, sönümlenerek ~300'e oturuyor.
- **Kaynak yamalarına kümelenme** (`crowd_bias = 0` olmasına rağmen).
- Tehlikeden kaçınma çalışıyor; ölüm ~0.

### Faz 2 (seed 42, 8000 adım = 32 nesil)

Tam tablo ve görseller: **[docs/faz2/](docs/faz2/)**

- **Evrim gerçek.** Ortalama fitness 356 → 815 (+129%), ajan başına yenen
  yemek 16.3 → 61.6 (×3.8), nesli tamamlayan 63/120 → 118/120.
- **Kemotaksis sıfırdan evrimleşti.** Evrimleşmiş koloni vs rastgele ağırlıklı
  acemi koloni, aynı dünyada, üreme ve seçilim kapalı: koku gradyanıyla
  hizalanma **0.013 → 0.424 (×32.6)**, hayatta kalma ×2.0, yemek ×2.0.
  Faz 1'in *elle yazılmış* refleks devresi 0.66 hizalanma sağlıyordu — evrim,
  kimse söylemeden, o çözümün ~2/3'ünü kendi buldu.
- **Seçilimsiz kontrol grubu** (`experiments/faz2_kontrol_secilimsiz.yaml`):
  yemek 27.9 (vs 61.6), toplam ölüm 1598 (vs 261), kümelenme 0.130 (vs 0.601).
  Dikkat: sürüklenen kolonide de yemek 16.3 → 27.9 çıkıyor — bu uyum değil,
  ağırlık büyüklüğünün rastgele yürüyüşle artması (doymuş `tanh` = daha
  kararlı hareket). "Bir şeyler iyileşti" tek başına evrim kanıtı değildir.
- **Ödüllendirilmeyen davranış evrimleşmiyor.** Tehlikeden kaçınma *kötüleşti*
  (tehlikede geçen zaman ×1.40): `evolution.fitness` içinde tehlike terimi yok
  ve tehlike kaynaklı ölüm 32 nesilde sadece 155. Risk/ödül gerilimi için
  `world.hazard.avoid_food_patches: false`.
- **`wander` yükseldi** (0.322 → 0.469): daha fazla keşif gürültüsü seçildi.
  Diğer 9 parametreyi `rnn` okumadığı için onlar nötr sürüklenme referansıdır;
  `summary.txt` ikisini ayrı raporlar.

### Faz 3 adım 1 (seed 42, 12000 adım = 24 dönem)

Tam tablo ve görseller: **[docs/faz3/](docs/faz3/)**

- **Paylaşma seçilimle elendi.** Paylaşım oranı %28.2 → %1.0. Beklenen:
  net maliyeti var, fitness'ta karşılığı yok, dolaylı getirisi maliyeti
  karşılamıyor.
- **Akrabalığa yönelik fedakârlık EVRİMLEŞMEDİ.** Ham `kin_bias` +0.37 puan
  (12/12 dönem pozitif) — ama soyisimlerin her adım karıştırıldığı, yani
  etiketin tanımı gereği bilgisiz olduğu kontrolde **+0.63**. Nedensel sonda
  aynı sonucu veriyor: asıl koşum +0.029 (%53.8 akrabayı kayırıyor), anlamsız
  etiketli kontrol +0.104 (%82.4).
- **Kontrolsüz okunsaydı yanlış pozitif raporlanacaktı.** Ham metrik,
  akrabalık sensörünü okuyamayan refleks beyinle bile +3.80 puan veriyor
  (bkz. §3.5, konfound). Faz 3 adım 2'de saldırı metrikleri de aynı
  disiplinle okunmalı.
- **Genom taşıması doğrulandı**: Faz 2 tohumunun sonda farkı tam olarak
  0.000 — yeni sensör sütunu gerçekten sıfırla başlıyor.
- Soy çeşitliliği 300 kurucu → 14 soy (etkin 4.9). Ölçüm için yeterli ama
  daha uzun koşumlarda `lineage_effective` ve `opp_kin` izlenmeli.

### Faz 3 adım 2 (seed 42, 12000 adım = 24 dönem)

Tam tablo: **[docs/faz3/adim2_parochial.md](docs/faz3/adim2_parochial.md)**

⚠⚠ **Bu bölüm ve aşağıdaki bütün `need_bonus > 0` sonuçları, paylaşımın
enerji ÜRETTİĞİ bir dünyada ölçüldü (§3.5 düzeltmesi).** Her kolun kendi
kontrolüne karşı okunması geçerliydi, ama temel bulgu — in-grup fedakârlığın
evrimleşmesi — korunumlu ekolojide **tekrarlanmadı** (5/5 → 0/5 seed, §3.8).

Dört hücreli matris (son çeyrek, fırsata koşullu):

| | asıl in-grup | asıl dış-grup | kontrol in | kontrol dış |
|---|---|---|---|---|
| PAYLAŞ | **56.11%** | 21.51% | 4.85% | 4.47% |
| SALDIR | 5.10% | 3.84% | 4.09% | 4.18% |

- **Grup-içi fedakârlık evrimleşti.** Paylaşım in/out oranı ×2.6; düzeltilmiş
  ayrımcılık +28…+57 puan, kontrolde +0.3…+1.1 (≈50× fark). Kontrolün dört
  hücresi birbirinin aynı — kontrol tam olarak yapması gerekeni yaptı.
- **Grup-dışı düşmanlık bu rejimde evrimleşmedi.** Saldırı in-grupta biraz
  daha yüksek (%5.10 vs %3.84); düzeltilmiş ayrımcılık kararsız ve
  paylaşımdan ~20× küçük. Saldırı oranı kontrolde de aynı şekilde yükseliyor.
  ⚠ **DÜZELTME (eksen A):** bu, *bu taban rejime özgüymüş*. Dünya
  parametreleri oynatıldığında 12 koşumun 10'unda saldırı yabancıya yöneldi;
  kör kalan tek koşul dokunulmamış taban rejimdi. "Bu kurulumda düşmanlık
  evrimleşmiyor" genellemesi fazla genişti — bkz.
  [docs/faz3/eksenA_disgrup_bollugu.md](docs/faz3/eksenA_disgrup_bollugu.md).
- Sonda yine simülasyon içi ölçüden **zayıf** çıkıyor (paylaşımda %61.0 vs
  kontrol %56.6). Sonda rastgele sensör uzayında ortalama duyarlılık ölçer;
  gerçek koşumda beyin dar bir bölgede çalışır. İkisi ayrı raporlanır.
- Sınır: etkin soy 4.7'ye düştü (`max_speed 0.20` akrabaları bir arada tutuyor
  — assortment 0.751'i mümkün kılan da, dış-grup örneklemini küçülten de bu).
  Misilleme/hafıza/itibar ve **gruplar arası rekabet** yok; literatürde
  parochial düşmanlık genelde o baskı altında çıkar.

### Faz 3 sağlamlık taraması (5 seed, aynı rejim, her biri kontrolüyle)

Tam tablo: **[docs/faz3/adim2_seed_taramasi.md](docs/faz3/adim2_seed_taramasi.md)**

⚠⚠ Bu tarama da `need_mode: energy` dünyasındadır; temiz ekolojideki
karşılığı 0/5'tir (§3.8).

- **In-grup fedakârlık 5/5 seed'de kontrolden ayrıştı.** `kin_bias_adj`
  asıl +28.02 ± 10.05 puan, kontrol +0.39 ± 0.15; Welch t +10.75 ± 5.33,
  en zayıfı +5.43. Yön sağlam.
- **Dış-grup düşmanlık 4/5 seed'de akrabalığa kör** — adım 2 sonucu tekrarlandı.
- **Büyüklük oynak**: `kin_bias_adj` 11.4–36.1 puan, in-grup paylaşım oranı
  %17.5–%91.3. Tek seed'in mutlak seviyesini "koloninin işbirliği düzeyi"
  diye okumayın; **oran ve yön** raporlanır, mutlak seviye değil.
- seed 42 adım 2'yi birebir tekrarladı — determinizm ve rejim eşleşmesi
  ayrıca doğrulandı (`test_seed_sweep_regime_matches_step2` bunu koruyor).
- **İpucu (kanıt değil):** tek istisna seed 2024, aynı zamanda en düşük
  assortment'a (0.23) ve en yüksek dış-grup fırsat payına (%53) sahip.
  5 nokta üzerinde korelasyon 0.900, ama 2024 çıkarılınca −0.087 — yani
  korelasyon tek noktaya dayanıyor. Sınamak için dış-grup fırsat payını
  doğrudan süpüren bir tarama gerekir.

### Faz 3 eksen A — dış-grup bolluğu (6 koşul × 2 seed, her biri kontrolüyle)

Tam tablo: **[docs/faz3/eksenA_disgrup_bollugu.md](docs/faz3/eksenA_disgrup_bollugu.md)**

- **H1 reddedildi.** Dış-grup fırsat payı ile saldırı ayrımcılığı arasında
  ilişki yok (r = −0.133, R² = 0.018). En güçlü düşmanlık (`atk_t` −18.04)
  en DÜŞÜK dış-grup payına (%4.8) sahip koşumda.
- **Adım 2'nin "saldırı akrabalığa kör" bulgusu taban rejime özgü.**
  12 koşumun 10'u (5 farklı koşulun hepsi) yabancıya yöneldi; kör kalan tek
  koşul `A1_taban`. Ölçüm yanlış değildi, genelleme fazla genişti.
- **Eşik hikâyesi yok.** `A1_taban`/s42 (assortment 0.767) kör,
  `A2_tam_karisma`/s42 (0.768) yabancıya — aynı assortment, zıt karar.
- **Kendi taramamda konfound:** eksen A kaldıraçları yemek dengesini de
  oynattı (%22.7–%49.4) ve yemek doluluğu `atk_t`'nin en güçlü tek
  yordayıcısı çıktı (+0.502). Eksen B artık kasıtlı süpürülmeli.
- Çoklu regresyon (n=12, 3 tahminci, R² = 0.424) zayıf; tahminciler arası
  bağımlılık yüksek (dış-grup ~ soy +0.875). Söylenebilecek tek net şey
  H1'in reddi.

### Faz 3 eksen B — kaynak kıtlığı (3 seviye × seed 42, her biri kontrolüyle)

Tam tablo: **[docs/faz3/eksenB_kitlik.md](docs/faz3/eksenB_kitlik.md)**

- **H2 reddedildi.** Kişi başı kaynak girdisinde **16 kat** aralık tarandı
  (0.573 → 0.036); saldırı üç seviyede de taban rejimin (%4.42) *altında*
  kaldı (%1.98 / %3.37 / %3.11). Koloni hiçbirinde çökmedi.
  **D/Ç ayrımı gündeme bile gelmedi** — kıtlık saldırganlığı hiç hareket
  ettirmiyor.
- **`food_fill` koşullar arası geçersizmiş.** Bir orandır ve kapasite koşula
  göre değişir: `B_cok_kit` yamaları 24→14 indirdiği için en kıt koşul en
  **yüksek** doluluğu (%59.4) gösterdi. Doğru değişken **kişi başı kaynak
  girdisi** (`yenilenme × kapasite / N`).
- **Pooling A+B işe yaradı:** yemek ile assortment artık ayrık (r = +0.023),
  yani tek eksende yapılamayan ayrıştırma mümkün oldu.
- **Ama hiçbir çevresel skaler kararı öngörmüyor.** n=15'te kör (4) ve
  yabancıya (11) sınıfları assortment'ta (0.216–0.768 vs 0.221–0.768) ve
  dış-grup payında tamamen örtüşüyor. Dört değişkenli regresyon R² = 0.511
  ama düzeltilmiş R² ≈ 0.32 ve `assortment ~ dış_pay` −0.822 bağımlı.
- ⚠ **Ara raporda verdiğim "düşük assortment → yabancıya" örüntüsü yanlıştı.**
  `B_cok_kit` assortment 0.216 (en düşük) ile **kör**. Örüntü yok.

### Faz 4 adım 1 — doğal avcı (3 seed × 2×2, her kol kendi kontrolüyle)

Tam tablo: **[docs/faz4/adim1_avci.md](docs/faz4/adim1_avci.md)**

- **Avcı dış-grup düşmanlığı ÜRETMEDİ.** `atk_t` avcılı kolda −3.55, avcısız
  kolda −5.52 — avcı altında saldırı yabancıya *daha az* yöneliyor. Saldırı
  seviyesi de 3 seed'in yalnızca birinde arttı ve orada akrabalığa **kör**
  kaldı (D/Ç: Ç, ayrım gütmeyen artış).
- **In-grup ayrımcılığını güçlendirmedi; SİLDİ.** Paylaşım patlıyor (seed 42:
  %6.9 → %97.1) ama **in ile dış eşit** (%97.8). Aynı patlama etiketin
  bilgisiz olduğu kontrolde de var (%2.6 → %53.5) → süren şey akrabalık değil
  **yoğunluk**. `share_t` avcılı +4.46, avcısız +7.35. Nedensel sonda da aynı
  yönde: paylaşım farkı avcılı kolda +0.0087, avcısız kolda +0.0548.
- **Fedakârlık ile düşmanlık avcı altında BAĞLANMADI.** Dönemler arası
  `coop_in × attack_out` r: avcılı −0.24, avcısız +0.01; işaret seed'den
  seed'e dönüyor ve karıştırma kontrolünde de benzer değerler çıkıyor.
- **Koloni iki kararlı duruma sahip**: "seyrek toplayıcı" ve "yoğun paylaşım
  yumağı". Yumak avcısız kollarda ve bilgisiz kontrollerde de çıkıyor;
  koşumlar arası büyüklük farkının çoğunu avcı değil bu **havza seçimi**
  açıklıyor. 20 avcılı partide kontrolün tükenmesi bunun uç hâliydi.
  ⚠ **DÜZELTME (tanı taraması):** burada "iki kararlı rejim arasında
  salınıyor" demiştim; 3 seed için doğru görünüyordu. 12 seed'de havzalar
  **eşit değil** — ortak başlangıçtan 11/12 koşum yumağa gidiyor, seyrek durum
  nadir ve adım 1'in seed 42'si tam o nadir koşumdu. Bkz. §3.7.
- **Faz 3 adım 2'nin seed 42 "saldırı kör" bulgusu tekrarlanmadı**: sensör
  sözleşmesi 16 → 19'a çıkınca aynı seed'in avcısız kolu `atk_t = −10.43`
  veriyor. Eksen A'nın uyarısı bir kez daha doğrulandı.
- Yan etkiler (avcılı vs avcısız, seed 42): kümelenme 0.474 → 0.989, etkin soy
  9.53 → 2.81, dış-grup payı %57.9 → %22.8, yemek doluluğu 0.239 → 0.883.
  Avcı yalnızca tehdit eklemiyor; bunlardan ikisi **ölçümün kendisini** bozuyor.

### Faz 4 tanı — rejim çatalı (51 koşum: 12 seed harita + 8 koşul × 5 seed + takas)

Tam tablo: **[docs/faz4tani/tani_bistabilite.md](docs/faz4tani/tani_bistabilite.md)**

- **Çatal gerçek ama havzalar eşit değil.** Ortak başlangıçtan 12 seed'in 11'i
  yoğun paylaşım durumuna gidiyor; seyrek toplayıcı durum nadir. Yine de genom
  takası iki durumun da kendi kendini sürdürdüğünü gösteriyor.
- **Havzayı popülasyon belirliyor, seed değil.** seed 42 + 777'nin genomları
  → %97.3; seed 777 + 42'nin genomları → %17.3. Erken dinamik de öngörmüyor
  (4000. adıma kadar r ≤ +0.42).
- **"Paylaşım toplamayı eziyor" hipotezi reddedildi.** Paylaşım 41× oynarken
  kişi başı toplama yalnızca 1.5× oynuyor.
- **Ara rejim yok.** `need_bonus` 1.0 → 2.0 → 3.0 boyunca işbirliği
  %2.1 → %15.1 → %59.4, yayılım 0.8 → 89.6 → 85.5 puan. Eşikte varyans
  patlıyor; düşük yayılımlı tek ayarlar paylaşımın söndüğü ayarlar.
- **⚠ Yapısal bulgu: popülasyonu `agents.max_count` sınırlıyor, çevre değil.**
  Adımların %99.4'ü tavanda; tavan 3000'e çıkınca koloni 3000'i de dolduruyor,
  yemek 16.7× kısılınca yine 700. Üreme bir slot kuyruğu olduğu için enerji
  fitness'a zayıf dönüşüyor — `r·b/c` 12 koşumun hepsinde 1'in **altında**
  (0.37–0.91) olmasına rağmen işbirliği %92'ye çıkabiliyor.
- **Taban bulundu ve parametre değişikliği gerektirmiyor**:
  `experiments/faz4_taban.yaml` + `docs/faz4tani/population_taban.npz`.
  5 seed'de işbirliği %10.0–22.7 (yayılım 12.7 puan), dış-grup payı %51,
  etkin soy 7.2 — önceden ilan edilmiş beş ölçütün hepsi geçildi.

### Faz 4.5 — ekoloji borcu (yemek arzı taraması + 5 seed × 2 + seçilim sondası)

Tam tablo: **[docs/faz45/ekoloji_borcu.md](docs/faz45/ekoloji_borcu.md)**

- **⚠⚠ Paylaşım enerji yaratıyordu.** `need_bonus` alıcıya vericinin
  kaybettiğinden 4 kata kadar fazla gerçek enerji veriyordu. Üretilen enerji /
  yenen yemek: %4 işbirliğinde %7, %90'da **%96**, %97'de **%321**. Tanının
  "kaçak havza"sının mekanizması bu; `need_mode: fitness` ile korunum sağlandı.
- **Çevresel sınırlama, yemek arzına dokunmadan sağlandı.** Pompa kalkıp tavan
  kaldırılınca koloni kendiliğinden N ≈ 750'de dengeleniyor (eski tavan 700'e
  yakın). Tavanda geçen adım %99.4 → %0.0; yanan üreme hakkı ~456/adım → 0.
  N, yemek arzına doğru orantılı yanıt veriyor (doz-yanıt). 5/5 seed.
- **Seçilim zinciri gerçekten kırıkmış.** Yaş kontrollü "yemek → yavru" bağı
  **+0.047 → +0.738**; hiç üremeyen yetişkin payı %67.1 → %43.8. Ham korelasyon
  (+0.317) bunu gizliyordu.
- **Eski kurulumda VERMEK kârlıydı.** Yaş *ve* servet kontrol edildiğinde bile
  paylaşan daha çok üremişti (+0.114); korunumlu kurulumda bu −0.080'e dönüyor.
  "Paylaşım ödüllendirilmez" kuralı kodda değil ama **sonuçta** ihlal oluyormuş.
- **Faz 3'ün ana bulgusu temiz zeminde TEKRARLANMADI.** In-grup fedakârlık
  5/5 → **0/5** seed'de kontrolden ayrıştı; `kin_bias_adj` asıl +1.27 ± 0.55,
  kontrol +1.94 ± 0.46 (kontrol daha yüksek). Paylaşım oranı %1.1–2.4 —
  Faz 3 adım 1'in (need_bonus = 0) sonucuyla aynı yer.
- Yan bulgu: temiz ekolojide **saldırı** yabancıya yöneliyor (`atk_t` 4/5
  seed'de −2'nin altında) — düşmanlık ayrım gözetiyor, fedakârlık gözetmiyor.
- Yan düzeltme: `death_killed` ve `death_predator` sütunları `BASE_COLUMNS`'ta
  vardı ama satıra hiç yazılmıyordu; CSV'de boş hücre, `summary.txt`'de 0
  görünüyordu.

### Faz 4.6 — korunumlu zeminde `r·b > c` araması (15 sonda + 16 kontrollü koşum)

Tam tablo: **[docs/faz46/hamilton_arayisi.md](docs/faz46/hamilton_arayisi.md)**

- **Eşik aşılamadı: `r·b/c` en yüksek 0.989, 0/15 koşul 1'i geçti.** Enerji
  korunumu 15/15 koşumda tam.
- **`b` ve `c` ölçüldü, varsayılmadı.** Yavru cinsinden regresyon (yaş + yemek
  kontrollü): `b̂` ve `ĉ` her koşulda sıfırdan açıkça farklı (|t| = 10–70).
  **`need_bonus` varsayımı gerçek faydayı 2–3 kat fazla tahmin ediyormuş**
  (tahmin 2.0–2.9, ölçülen 0.64–1.48).
- **`r` ile `b/c` ters hareket ediyor** (korelasyon −0.51). Akrabaları
  sıkıştırmak `r`'yi 0.43 → 0.89 çıkarıyor ama `b/c`'yi 1.48 → 0.98'e
  düşürüyor: komşular zaten benzer ve benzer doygunlukta.
- **En iyi ölçülebilir noktada sinyal ölçütü geçmiyor**: `r·b/c` = 0.901'de
  ayrışma 3/5 seed (ölçüt ≥2/3), etki 0.16 puan (Faz 3'ün pompalı zemininde
  +28 puandı). `r·b/c` = 0.989'a çıkan koşul dış-grup payını %3–9'a düşürüp
  ölçülemez hale geldi.
- **⚠ `min_donor_energy` kaldıracı beklentinin TERSİNE çalıştı**: 10 → 100
  yapınca `ĉ` düşmedi, `b̂` düştü (0.0126 → 0.0083), `b/c` 0.98 → 0.64.
- Yan bulgu: saldırı 5/5 seed'de yabancıya yöneliyor (`atk_t` −6.7…−14.7).
  Korunumlu zeminde düşmanlık ayrım gözetiyor, fedakârlık gözetmiyor.

### Faz 5 — karşılıklılık (4 önkoşul koşulu + 5 seed × 2 kol + sonda)

Tam tablo: **[docs/faz5/karsiliklilik.md](docs/faz5/karsiliklilik.md)**

- **Üç önkoşul da ölçülerek sağlandı.** Tekrarlı karşılaşma: ajanların %50.6'sı
  aynı bireyle ≥3 **ayrı** buluşma (ölçüt %30), dönüş aralığı medyan 16 adım.
  Tanıma: iki yeni sensör. Hafıza: RNN iç durumu zaten kalıcı + dışsal defter.
- **Karşılıklılık EVRİMLEŞMEDİ: 0/5 seed** kontrolden ayrıştı (`t` = −0.94 ± 1.56).
  İki seed'de kontrol asıl koldan daha yüksek.
- **Misilleme 1/5** (ölçüt ≥4/5). Görünen +4.3…+8.0 puanlık "bana saldırana
  saldırırım" tamamen konfound: kontrol de +4.3…+6.9 veriyor.
- **Defter kanalı tutarlı okunmuyor**: sonda hafızalı +0.038 (3/5 pozitif),
  kontrol +0.030 (4/5). Tek seed'e bakılsaydı ters okunurdu.
- **⚠ Kontrol tasarımı dersi:** ilk kontrol (`shuffle_identity`) örneklemi yok
  ediyordu (defteri pozitif fırsat 17 751 → 417). Asıl kontrol
  `shuffle_ledger` örneklemi korur, yalnızca bilgiyi siler.
- **⚠ Epizot ≠ adım**: adım-tekrarı %95.0 ama epizot-tekrarı %29.1. Uzun
  bitişiklik tekrarlı karşılaşma değildir; sıkışık mekân zemini düşürüyor.
- Enerji korunumu 10/10 koşumda tam.

### Faz 6 — partner seçimi (menzil taraması + 5 seed × 3 kol + dışlama sondası)

Tam tablo: **[docs/faz6/partner_secimi.md](docs/faz6/partner_secimi.md)**

- **⚠⚠ İlk parti hiç ölçüm yapmamıştı.** Seçim kolu, seçimsiz kolla birebir
  aynı `state_hash`'i verdi: (a) `load_population` yeni `pick_*` parametrelerini
  yüklemiyordu, dolayısıyla mutasyona da uğramıyorlardı; (b) aday havuzu
  ortalama 1.35 kişiydi. **Seçenek yoksa seçim de yoktur.** Önkoşul ilan edildi
  (havuz ≥ 2.0 ve kararların ≥ %50'si çok adaylı) ve `pool_multi` sütunu eklendi.
- **Menzil ölçütü geçen en küçük değerde sabitlendi** (`radius = 5.0`, havuz
  2.85, çok adaylı %81.3) ve **üç kola da aynı** uygulandı. Yan etkiler ölçüldü:
  N 644 → 668, kişi başı toplama sabit, `genetic_r` sabit, korunum 0.
- **İŞBİRLİĞİ TABAN BANDINDAN ÇIKMADI.** Kontrolden yukarı ayrışma 3/5 seed
  (t +3.6…+13.6) ama en yüksek seviye %0.93 — ölçüt %2.4'ün üstünü istiyordu.
  **0/5.** Aracın ilk sürümü yalnızca t'ye bakıp "KURDU" yazıyordu; ölçütün
  ikinci yarısı koda eklendi (`BASELINE_HIGH`) ve test dosyayla karşılaştırıyor.
- **Ayrışan yerde bile kaynağı politika değil: 4/5 seed'de rastgele seçim
  aynısını (ya da fazlasını) yapıyor.** Yükselişi yapan şey havuzun varlığı.
  Rastgele-seçim kontrolü tam bunun için ilan edilmişti.
- **Havuz işbirliğini değil düşmanlığı büyütüyor**: seçimsiz → rastgele geçişte
  paylaşım medyan ×1.23, saldırı medyan **×2.31** (4/5 seed). Faz 4.5/4.6
  asimetrisi üçüncü kez tekrarlandı.
- **Dışlama politikası GERÇEKTEN evrimleşti (5/5).** Aynı genomlar, yalnızca
  seçim kuralı değişerek: bireysel dışlama %12.3–36.6 vs rastgele %6.4–7.4.
  Ama "iyi vericiyi seç" biçiminde değil — defter oranı medyan 1.06, rastgelede
  1.24 (4/5 seed'de rastgele daha seçici). ⚠ Yalnızca seed 42'ye bakılsaydı
  (2.21 vs 1.24) "karşılıklı seçim evrimleşti" denecekti.
- **⚠ Ölçülebilirlik ölçütü GEÇMEDİ**: dış-grup fırsat payı %0.1–2.0, etkin soy
  ~1.0 (Faz 5 tohumu tek soya inmiş). Akrabalık kanadı okunmaz; `pick_kin_sel`
  iki sıfırın farkı olduğu için Welch t'si +14.73'e kadar çıkıyor ve rapor o
  hücreyi bayraklıyor.
- Enerji korunumu 15/15 koşumda ve sondada tam.

### Faz 7 — çeşitlilik denetimi (menzil/göçmen taraması + 2×2 + Faz 5/6 tekrarı)

Tam tablo: **[docs/faz7/cesitlilik.md](docs/faz7/cesitlilik.md)**

- **⚠⚠ Premis yanlış çıktı: taze başlangıç çeşitliliği KORUMUYOR.** Tohumlu kol
  etkin soy 13.95/8.92 ve dış-grup payı %53.6/%42.9 verirken taze kol 1.33/1.02
  ve %2.6/%0.5. Taze kolda en büyük soy **ilk 500 adımda** %32'ye çıkıyor: bu
  sürüklenme değil **seçilim süpürgesi**.
- **Çöküşün nedeni zincirleme değil, tohum popülasyonu.** 2×2 (tohum × hafıza):
  taban → 13.95/9.47, ekoloji → 2.56/2.96; hafıza neredeyse hiçbir şey yapmıyor.
  Kaydedilmiş popülasyonların genom çeşitliliği zincir boyunca **azalmıyor**
  (0.2553 → 0.3683 → 0.2806 → 0.2896).
- **Etiket çeşitliliği ile genom çeşitliliği birbirini itiyor**: başlangıç genom
  çeşitliliği ne kadar yüksekse soy çeşitliliği o kadar hızlı çöküyor (3 nokta,
  hipotez). Faz 4.5'te seçilim zincirini onarmamız, Faz 5/6 zemininin çökmesinin
  muhtemel nedeni — iyi bir düzeltme başka bir yerde ölçümü bozmuş.
- **Göçmen mekaniği (`evolution.immigration_rate`) süpürgeyi durdurmuyor.**
  0.0–0.10 arası altı oran, **0/6** ölçütü geçti; doğumların onda biri taze
  kurucu olsa bile etkin soy 1.71. Yeni soy açılıyor (6.2 → 15.2) ama
  tutunamıyor. Bedel: kişi başı toplama −24%. Enerji korunumu 6/6 koşumda tam.
- **Akrabalık negatifi ARTEFAKT DEĞİL**: Faz 4.5'in testi 4/5 koşumda ölçütü
  geçen bir zeminde (etkin soy 5.99–12.15, dış-grup %40–58) yapılmış. Taze
  zeminde tekrar etmek ölçülebilirliği *düşürürdü*.
- **Faz 5 geçerli zeminde tekrarlandı, sonuç değişmedi**: karşılıklılık 1/5
  (eski 0/5), misilleme 2/5 (ölçüt ≥4/5) — soy çeşitliliği 8×, dış-grup payı
  34× arttığı hâlde.
- **Faz 6 tekrarında verdict aynı, ölçülebilirlik farklı**: banttan çıkma 1/5
  (ölçüt ≥4/5) ama dış-grup payı %0.1 → %17–41. Faz 6'da "OKUNMAZ" diye
  bayraklanan akrabalık kanadı artık okunuyor: politika rastgeleden daha sık
  akraba seçiyor (4/5 seed), en yakından daha az.
- Yan bulgu: **seçim mekaniğinin kendisi** soy çeşitliliğini düşürüyor (seçim
  kolu 2.41–5.23, seçimsiz 8.97–13.42).

### Faz 8 — çeşitlilik koruması (7 maliyet kalibrasyonu + 5 seed × 3 kol)

Tam tablo: **[docs/faz8/yogunluk.md](docs/faz8/yogunluk.md)**

- **Yoğunluğa bağlı seçilim süpürgeyi DURDURDU: 4/5 seed**, dört ölçütü birden
  geçerek (etkin soy ≥5, dış-grup ≥%10, en büyük soy <%80, koloni sağlıklı).
  Taban 0/5, karıştırma kontrolü 0/5. En büyük soy 86.7–99.7% → 14.8–44.9%.
- **⚠⚠ Mekanizma BİLGİ, ekstra yük DEĞİL.** Karıştırma kontrolü 3/5 seed'de
  kaldıraçtan **daha fazla** enerji yakıyor (102 253 vs 42 444) ve çeşitliliği
  korumuyor. Kontrol olmadan "ceza seçilim baskısını zayıflattı" diye yanlış
  raporlanacaktı.
- **Koloni çökmedi, kişi başı toplama İYİLEŞTİ** (4/5 seed'de %117–135).
  Popülasyon %0–23 düşüyor. Tek kültürün yerini alan çok soylu koloni kişi
  başına daha iyi topluyor.
- **Döngüsellik denetimi geçti**: ceza doğrudan etikete baktığı için şarttı —
  `weight_diversity` düşmüyor, `genetic_r` 5/5 seed'de tabanın yarısının
  üstünde (en düşük 0.57×). Akrabalık yapısı yaşıyor.
- **Kalibrasyon**: `cost` 0.02–0.20 geçemedi (0.20 en yakını, iki seed'de de
  geçmedi); 0.30/0.40/0.60 geçti → en küçüğü 0.30 pinlendi. ⚠ 0.02–0.20 aralığı
  tek düze değil, tek seed'de ölçüldü.
- **Test bir hatayı önceden yakaladı**: kurucuların `crowd_label`'ı soyisim
  yeniden adlandırmasından önce atanıyordu — düzeltilmeseydi ceza "herkes aynı
  soydan" diye hesaplanacaktı.
- Enerji korunumu 15/15 koşumda tam; `crowding_drain` ayrı sütunda.
- Gözlem (ölçüt değil): işbirliği 2/5 seed'de taban bandını aştı (%5.40, %3.49)
  — ama saldırı da 4/5 seed'de yükseliyor ve eşleşmiş sosyal kontrol yok.
- **Diğer iki kaldıraç (geniş dünya, uzamsal sığınaklar) hiç koşulmadı.**

### Faz 9 bileşen 1 — melez soyisim (6 oran kalibrasyonu + 3 seed × 3 kol)

Tam tablo: **[docs/faz9/melez.md](docs/faz9/melez.md)**

- **Melez ayrımcılığa uğramıyor: FARK YOK 3/3.** DIŞLAMA 0/3, KÖPRÜ 0/3.
  Gözlem (ölçüt değil): melez akrabaya hem paylaşım hem saldırı saf akrabadan
  düşük — ayrımcılık değil, daha az **etkileşim hedefi** olma.
- **⚠⚠ Mekanik kendi ölçüm zeminini yiyor.** Melez payı doyuma kadar tırmanıyor
  (%0 → %53–78) ve dış-grup fırsat payı çöküyor (%49.7→31.0, %11.9→**1.8**,
  %16.2→**6.6**). Zemin ölçütü **1/3 seed**.
- **Oranla kontrol edilemiyor**: doğumların binde beşi melez olsa bile pay %53.
  "Melez saf döller" kuralı bir **mandal** üretiyor; `rate` yalnızca hızı
  belirliyor. Bu kural koşumdan önce ilan edilmişti — sonuç, kuralın kendi
  mantıksal sonucu.
- **`lineage_effective` ile dış-grup payı ZIT yönde**: 10.24 → 21.60 artarken
  dış-grup %49.7 → %31.0 düşüyor. Etiket bolluğu ölçülebilirlik değildir.
- `genetic_r` çökmedi (3/3, 0.59×–1.29×); enerji korunumu 9/9 koşumda tam;
  koloni sağlığı korundu (N ±%7, kişi başı toplama ≈ sabit).
- ⚠ Karıştırma kontrolünde melez payı düşük (%6.7–8.7): kontrol bilgiyi
  silerken melez **üretim hızını** da değiştiriyor — kontrolün bilinen sınırı.
- **Bileşen 2 (soy-arası matris) ve 3 (işbirliği kontrolü) HİÇ KOŞULMADI**:
  zemin onarılmadan başlanmaz.

### Faz 9 revize — sürekli akrabalık (3 formül sondası + 3 oran kalibrasyonu + 5 seed × 4 kol)

Tam tablo: **[docs/faz9/surekli.md](docs/faz9/surekli.md)**

- **Ölçüt B geçilmedi: 3/5 seed** (ölçüt 5/5 istiyordu). Sürekli ölçü ikiliden
  iyi (2/5) ama referans zeminin (melez-yok, 4/5) altında. **Bileşen 2–3 bu
  zemine kurulmadı.**
- **Geriye dönük uyum kanıtlandı**: saf soylarda iki mod birebir aynı hash;
  `ikili` kolu bileşen 1'in dış-grup paylarını (%31.0 / %1.8 / %6.6) birebir
  tekrarladı. Enerji korunumu 15/15 koşumda tam.
- **Formül ölçülerek seçildi** (`jaccard`, 3/3 seed), üstelik **tarafsız
  zeminde**: kalibrasyon `binary` koşumunda yapıldı.
- **`lineage_effective` ile dış-grup payı artık AYNI yönde** (corr +0.699,
  15 nokta) — bileşen 1'de zıt yöndeydiler. Etiket enflasyonunun ölçümü
  kandırma kanalı kapandı.
- **Mandal duruyor**: melez payı yine %44–93'e tırmanıyor. Sürekli akrabalık
  onu çözmüyor, yalnızca zararını kısmen tolere ediyor.
- **Melez ayrımcılığı yine YOK: FARK YOK 4/5** (DIŞLAMA 0/5, KÖPRÜ 1/5) —
  bileşen 1'in sonucu farklı bir akrabalık tanımıyla ve 5 seed'le tekrarlandı.
- **Asimetri BEŞİNCİ kez**: yabancıya saldırı, bilgisiz kontrolün 10–20 katı
  (4/5 seed); paylaşımda böyle bir ayrım yok.
- **⚠ Artefakt**: `population.npz` `surname2`'yi hiç yazmıyordu — kaydedilmiş
  bir melez koloni geri yüklendiğinde **saf** görünüyordu. Düzeltildi, eski
  kayıtlar hâlâ yükleniyor (alan yoksa hepsi saf sayılır).

### Faz 10 — saldırı motoru + eşeyli üreme (20 + 25 koşum + yerinde sonda)

Tam tablolar: **[docs/faz10/](docs/faz10/)**

- **⚠⚠ Saldırı motoru Faz 3 adım 2'den Faz 9'a kadar ilklendirilmemiş bellekten okundu**;
  düzeltildi, eski deneyler `raw` ile birebir yeniden üretiliyor (23/23 hash).
- **Asimetri ayakta ve ilk kez nedensel**: bağlam sabitken akrabalık kanalını
  "yabancı"ya çevirmek saldırı olasılığını 27–53 puan artırıyor (5/5 seed).
  Paylaşım aynı kanala 4/5 seed'de neredeyse kör.
- **Eşeyli üreme zemini onarmadı (0/5)** ve "işaret genoma yakınsar" iddiası ters
  çıktı (0/5). Öneri bendendi; negatif olarak kaydedildi.
- **Bireysel iz aracı** eski iki artefaktı da geriye dönük bayraklıyor: pompalı
  zeminde 300 adımda alınan − verilen = +264 960 enerji.

### Kalibrasyon notları

**Sıcak yol.** `sense`/`apply_motors` içinde config ağacı dolaşmak ve skaler
`np.clip` kullanmak adım süresinin ~%60'ını yiyordu: 52 → 23 ms/adım
(`sinek/physics.py`). Yeni bir ajan-başına-adım fonksiyonu yazarken aynı
tuzağa düşmeyin.

**`food_strength` ölçeği.** Gradyan büyüklüğü, *tam dolu bir dünyada
erişilebilecek en dik gradyana* (`World._reference_gradient()`) bölünerek
normalize edilir. İlk sürümde ölçek `food_scale / food_radius` idi; sinyal
~0.08'de kalıp gezinme gürültüsü altında eziliyordu. Yeni ölçekle gradyanla
hizalanma 0.42 → 0.66'ya çıktı. **Yeni bir sensör eklerken ölçeğini böyle bir
referansa bağlayın, yoksa sensör sessizce ölür.**

**Seçilim baskısı vs çeşitlilik.** `tournament_size: 4` + düşük ağırlık
mutasyonu ile 24 nesilde `weight_diversity` 0.60 → 0.12'ye çöküyordu (erken
yakınsama: arama duruyor). `tournament_size: 3` + `weight_mutation_rate: 0.10`
aynı fitness'a ulaşıp çeşitliliği 0.43'te tutuyor. Uzun koşumlarda bu sütunu
izleyin: 0'a giderse evrim durmuştur.

**Popülasyon büyüklüğü.** 240 sineklik popülasyon 120'likten *daha kötü* sonuç
veriyor (ajan başına yemek 41.6 vs 61.3) — aynı dünyada iki kat rekabet.
Popülasyonu büyütmek GA'yı otomatik iyileştirmez.

---

## 7. Faz 4 adım 2'ye geçerken yapılacaklar

1. ✅ **Doğal avcı** eklendi (`sinek/predator.py`, `rules.predator`). Sonuç:
   düşmanlık da sürü işbirliği de çıkmadı — avcı tek başına literatürdeki
   tetikleyicinin yalnızca yarısıymış. Eksik olan **gruplar arası rekabet**:
   ortak tehdit kaynak paylaşmıyor, bir soyun kazancı diğerinin kaybı değil.
   Bunu eklemeden parochial düşmanlık beklenmemeli.
2. ✅ **Rejim çatalı** teşhis edildi (§3.7). Ölçülebilir taban hazır:
   `experiments/faz4_taban.yaml` + `docs/faz4tani/population_taban.npz`.
   Adım 2'nin bütün kolları bu tohumla kurulmalı; müdahale eklenince Bölüm B
   ölçütü **yeniden** denetlenmeli.
3. ✅ **Ekoloji borcu** kapatıldı (§3.8). Popülasyonu artık çevre sınırlıyor,
   seçilim zinciri sağlam, paylaşım korunumlu. Yeni taban:
   `experiments/faz45_ekoloji.yaml`.
4. ✅ **Soru cevaplandı (§3.9): bu mekanik repertuvarda `r·b > c` ulaşılamıyor.**
   `b/c` kolu yapısal (korunumlu aktarımda ≤ 1), `r` kolu ekolojik (0.89 üstü
   koloniyi çökertiyor) ve ikisi ters hareket ediyor. Fedakârlık istenirse
   **yeni bir kanal** gerekir: misilleme/hafıza, itibar, tekrarlı etkileşim,
   kısmi akrabalık (melez soyisim) veya grup seçilimi. Bunlardan biri
   eklenmeden fedakârlık beklenmemeli.
5. ✅ **Karşılıklılık da elendi (§3.10).** Üç önkoşul ölçülerek sağlandı,
   yine de 0/5. İki negatif bağımsız olmayabilir: karşılıklılık, üzerine
   kurulacağı işbirliği (~%1 paylaşım) olmadığı için başlayamıyor olabilir.
   Sınamak için paylaşımı **ödüllendirmeden** dışarıdan yükseltip
   karşılıklılığın o zaman çıkıp çıkmadığına bakmak gerekir.
6. ✅ **Partner seçimi de elendi (§3.11).** Önkoşul ölçülerek sağlandı
   (havuz 2.57–2.91), yetenek gerçekten kullanıldı (dışlama 5/5 seed'de
   rastgeleden ayrıştı) — ama işbirliği taban bandından çıkmadı (0/5) ve
   ayrıştığı yerde bile rastgele seçim aynısını yapıyor (4/5). **Üç mekanizma
   da elendi.** Bundan sonra denenecek üç aday, önem sırasıyla:
   (a) **soy çeşitliliğini geri getirmek** — Faz 5/6 tohumunda etkin soy ~1 ve
   dış-grup payı %2; akrabalıkla ilgili her ölçü bu zeminde okunmuyor,
   (b) **gruplar arası rekabet** (bir soyun kazancı diğerinin kaybı — Faz 4
   adım 1'in eksik yarısı), (c) paylaşımı **ödüllendirmeden** dışarıdan
   yükseltip karşılıklılık/seçimin o zaman ayrım yapıp yapmadığına bakmak.
   ⚠ (a) her durumda ilk sırada: ölçülebilirlik ölçütü (dış-grup payı ≥ %10)
   Faz 6'da GEÇMEDİ, yani yeni bir sosyal mekanik eklemek yine okunamaz bir
   ölçüm üretir.
7. ✅ **Çeşitlilik denetlendi (§3.12).** Üç negatif de ayakta: akrabalık zaten
   geçerli zemindeydi, karşılıklılık ve partner seçimi geçerli zeminde
   tekrarlandı ve değişmedi. Ama iki yeni iş çıktı:
   (a) **ölçülebilir çeşitliliği koruyan bir mekanizma hâlâ yok** — göçmen
   0/6 koşulda ölçütü geçemedi; denenmemiş kaldıraçlar: daha geniş dünya /
   daha çok yama (CLAUDE.md'de ~13 etkin soy verdiği yazılı), uzamsal
   sığınaklar, yoğunluğa bağlı seçilim;
   (b) **seçim mekaniği çeşitliliği düşürüyor** (etkin soy 2.4–5.2 vs 9.0–13.4)
   — Faz 6'nın dışlaması süpürgeyi hızlandırıyor, bu ayrıca incelenmeli.
8. ✅ **Çeşitlilik koruması bulundu (§3.13).** `rules.crowding` (yoğunluğa
   bağlı seçilim, `cost: 0.30`) süpürgeyi 4/5 seed'de durduruyor, koloniyi
   çökertmeden, ve karıştırma kontrolüne karşı okunuyor. **Melez soyisim,
   soy-arası ilişki matrisi ve grup seçilimi artık ölçülebilir bir zemine
   oturuyor**; zemin `experiments/faz8_yogunluk.yaml` (tohum gerekmez).
   ⚠ Bu zeminde ölçülecek her sosyal sonuç **kendi eşleşmiş kontrolüne** karşı
   okunmalı: kaldıraç ekolojiyi de oynatıyor (N −%0–23, kişi başı toplama
   +%17–35, saldırı 4/5 seed'de yukarı).
   Denenmemiş: geniş dünya ve uzamsal sığınaklar (Faz 8'in diğer iki kaldıracı).
9. ⏸ **Melez soyisim eklendi ama zemini yiyor (§3.14).** Ayrımcılık yok
   (FARK YOK 3/3), fakat melez payı bir MANDAL gibi doyuma tırmanıyor
   (%0 → %53–78, doğumların binde beşinde bile) ve "yabancı" kategorisi eriyor
   (dış-grup payı 2/3 seed'de %10'un altına). **Soy-arası matris ve işbirliği
   kontrolü bu zemine kurulmaz** — Faz 5/6'nın hatası olurdu. Önce doyum
   çözülmeli; denenmemiş üç seçenek §3.14'te.
10. ⏸ **Sürekli akrabalık zemini KISMEN onardı (§3.15).** Akrabalık artık
   paylaşılan bileşen oranı (`jaccard`, ölçülerek seçildi) ve sensöre ham
   giriyor. Ölçülebilirlik 2/5 → 3/5 çıktı ama referans zeminin (4/5) altında,
   yani **ölçüt geçilmedi**; seed'ler arası fark kol farkından büyük.
   `lineage_effective` ile dış-grup payı artık aynı yönde (+0.699) ve melez
   ayrımcılığı sorusu 5 seed'de tekrarlandı (FARK YOK 4/5). **Bileşen 2–3 hâlâ
   beklemede.** Denenmemiş üç kaldıraç: (a) melez saf döllemesin (mandalın
   kaynağı o kural), (b) melezleşme menzilini daraltmak (⚠ Faz 4.6: hareketi
   kısmak koloniyi çökertiyor), (c) Faz 8'in denenmemiş iki kaldıracı (geniş
   dünya, uzamsal sığınaklar) ile melez-yok zeminini yukarı çekmek.
   ✅ (Faz 10) Dördüncü yol, **eşeyli üreme, denendi ve elendi** (0/5, §3.16).
   Sıradaki adaylar: isteğe bağlı eş (boğazı kaldırır), coğrafi ayrışma.
   Sosyal sorular için zemin: aseksüel `faz8_yogunluk` + `attack_readout=bounded`.
   Kültür/itibar da bu zeminde sorulabilir, eşeyli zeminde değil.
11. **Melez soyismin ESKİ notu (kısmen aşıldı)**: `Genome.surname` tek tam sayı. Faz 4'te X-Y birleşik
   etiket olacak; `lineage_stats`, `kin_assortment` ve kontrol grupları
   etiketi yalnızca **eşitlik** üzerinden kullanır, dolayısıyla etiket tipini
   değiştirmek bu kodu bozmaz — kısmi akrabalık isteniyorsa
   `agent.sense`'teki `kin` hesabı sürekli bir orana çevrilir.
12. **Soy-arası ilişki matrisi**: `opp_kin`/`opp_nonkin` ikili sayımı
   `(soy_i, soy_j)` matrisine genişletilecek. `stratified_kin_bias`
   `action` parametresiyle zaten genel; hücre başına da uygulanabilir.
13. Adım 2 tohumu: ⚠ **artık tohum gerekmiyor** — `experiments/faz8_yogunluk.yaml`
   taze başlangıçta ölçülebilir çeşitlilik veriyor (§3.13). Tohumlu alternatifler:
   `docs/faz8/population_cok_soylu.npz` (çok soylu),
   `docs/faz4tani/population_taban.npz` (§3.12); diğerleri:
   `docs/faz6/population_secim.npz` (seçimli),
   `docs/faz5/population_hafiza.npz` (hafızalı) ya da
   `docs/faz45/population_ekoloji.npz` (hafızasız temiz ekoloji).
   Eski zeminin tabanı `docs/faz4tani/population_taban.npz`, Faz 4 adım 1'in
   avcılı kazananları `docs/faz4/population.npz`.

---

## 8. Kod yazarken uyulacak kurallar

- **Parametre kodda değil config'te.** Yeni bir sabit ekliyorsan `config.yaml`'a
  koy ve `cfg.get("yol.anahtar", varsayilan)` ile oku.
- **Rastgelelik `sim.rng`'den.** `random` modülü ya da `np.random.seed`
  kullanma; determinizm testi bunu yakalar.
- **Ajan sırası bozulmasın.** Sözlük/küme üzerinde gezinip ajan işleme.
  Sıralama gerekiyorsa `kind="stable"`.
- **Sensör/motor listesine ekleme yaparsan** `SENSOR_NAMES`/`MOTOR_NAMES`'in
  **sonuna** ekle, mevcut indeksleri kaydırma (kayıtlı genomlar bozulur).
  `N_SENSORS` değişirse `rnn` genom boyutu da değişir — eski genomlar
  yüklenemez, `TinyRNN` bunu sessizce geçmez, `ValueError` atar.
- **Davranış katsayısı beyne gömülmez.** Refleks devresindeki her katsayı
  `genome.params`'tan gelir; yenisini eklerken `config.yaml → genome.params`
  **ve** `evolution.param_bounds`'a da ekle.
- **`Agent.fitness` bir metottur**, property değil: `a.fitness(sim.fitness_weights)`.
- **`sense` / `apply_motors` `cfg` değil `Physics` alır** (`sim.physics`).
  Sıcak yolda config ağacı dolaşılmaz.
- **Fitness'a asla sosyal terim eklenmez.** `given`, `received`, `shares_made`
  yalnızca ölçüm içindir. Ödüllendirilirse işbirliği bulgusu değersizleşir;
  `test_fitness_has_no_sharing_term` bunu bekler.
- **Grup-içi/grup-dışı oranlar kontrol koşumuna karşı okunur**, sıfıra karşı
  değil. Ham `kin_bias` uzamsal kümelenme yüzünden konfoundludur.
- **Testler kendi fazlarını sabitler.** `tests/test_phase1.py` refleks + mutasyon
  kapalı override'ları ile başlar; `config.yaml` varsayılanı ilerlese de Faz 1
  testleri Faz 1'i ölçmeye devam eder.
- **Faz sınırına saygı.** Bilinmeyen bir kural değeri varsayılana düşmez,
  `ValueError` atar; sessizce yok saymak yerine yüksek sesle patlamak tercih edildi.
- **Tek seed sonuç değildir.** Bir bulguyu rapor etmeden önce
  `tools/seed_sweep.py` ile birkaç seed'de tekrarlayın: Faz 3'te yön 5/5
  tuttu ama büyüklükler 3–5× aralıkta oynadı.
- **Tek rejim de sonuç değildir.** Adım 2 "saldırı akrabalığa kör" dedi ve
  5 seed'de tekrarlandı — ama rejim biraz oynatılınca 10/12 koşumda tersine
  döndü. Bir negatifi genellemeden önce `tools/env_sweep.py` ile çevreyi
  süpürün.
- **Kaldıracınızın ne yaptığını ÖLÇÜN.** Eksen A'da `split_rate`'i düşürmek
  dış-grup payını yükseltti (beklentinin tersi) ve kaldıraçlar yemek
  dengesini de oynattı. Tarama koşullarında niyetlenen değişkenin yanında
  yan etkileri de kaydedin (`kin_assortment`, `food_fill`, `opp_*`).
- **ORANLARI koşullar arası kıyaslamayın.** `food_fill = mevcut/kapasite`
  bir orandır; kapasiteyi değiştiren bir koşul (yama sayısı) onu
  karşılaştırılamaz kılar — eksen B'de en kıt koşul en yüksek doluluğu
  gösterdi. Kıtlık için **kişi başı** büyüklük kullanın
  (`yenilenme × kapasite / N`).
- **Ara sonucu örüntü diye sunmayın.** Eksen A'nın ilk 8 noktası temiz bir
  assortment eşiği gösteriyordu; kalan 4 nokta ve eksen B onu tamamen
  çürüttü. Örüntü iddiası ancak tüm koşullar bitince yazılır.
- **Bir aracın rejimi bir deney dosyasını taklit ediyorsa test edin.**
  `test_seed_sweep_regime_matches_step2` ikisi ayrışırsa kırmızıya döner.
- **Kalibrasyonu deneyin TAM UFKUNDA yapın.** Avcı gücü 1500 adımda sağlıklı
  görünüp 12000 adımda karıştırma kontrolünü tüketti. Kısa kalibrasyon eksik
  değil, yanıltıcıdır.
- **Ölçütü sonucu görmeden ilan edin.** Avcı sayısı, üç önceden yazılmış
  ölçütle seçildi (kontrol yaşar / dış-grup payı ≥ %10 / avcıya bağlı ölüm
  ≥ %10). Aksi halde parametre, istenen sonucu verene kadar ayarlanmış olur.
- **Kontrolü ölmüş bir koldan sonuç okumayın.** `predator_sweep` bunu ve
  dış-grup payının %10'un altına düşmesini yüksek sesle bayraklar; iki durumda
  da o kol OKUNMAZ.
- **Doygun rejimden ayrımcılık okumayın.** In ve dış birlikte %97'ye
  çıktığında dört hücreli matris tavan etkisiyle ayrımı gizler; `share_t`
  (dönem bazlı, kontrole karşı) ve nedensel sonda ayrıca bakılmalıdır.
- **Faz sınırı değiştiğinde eski deney dosyalarını sabitleyin.** `config.yaml`
  Faz 4'e ilerleyince Faz 1/2/3 deney dosyalarına ve `seed_sweep.REGIME`'e
  `rules.predator.enabled=false` eklendi; yoksa eski fazlar sessizce başka bir
  deneye dönüşürdü. Test bunu tutar (`TestPredatorArms`).
- **ORAN yerine KİŞİ BAŞI MUTLAK hız kullanın.** `food_fill` bir stoktur ve
  kapasiteye bağlıdır; "koloni topluyor mu yoksa enerjiyi yalnızca dolaştırıyor
  mu" sorusu ancak `forage_per_capita` / `share_per_capita` ile sorulabilir.
  20 avcılı kontrolün toplamayı gerçekten bıraktığı (0.0001) da böyle
  doğrulandı.
- **Sınıflandırma eşiğini veriden türetin.** `basin_map` eşiği sıralı
  değerlerdeki en büyük boşluktan alır ve boşluk ikincisine yakınsa "bimodal
  değil" der. Uydurma bir eşik, olmayan bir çatalı var gösterir.
- **Popülasyon tavanda mı diye bakın.** `agents.max_count` bağlayıcıysa üreme
  bir slot kuyruğudur ve enerji fitness'a zayıf dönüşür; enerji biriminde
  ölçülen `b/c` o durumda seçilim ölçütü **değildir**.
- **Varyans patlaması eşiğin imzasıdır.** Bir kaldıraçta seed'ler arası yayılım
  tepe yapıyorsa oradasınız kritik noktadasınız; o ayarı taban seçmeyin.
- **ENERJİ DEFTERİNİ TUT.** Enerji aktaran her yeni kural için korunumu
  doğrulayan bir test yazın. `need_bonus` "alıcının dönüşüm verimi" diye
  belgelenmişken alıcıya 4 kata kadar fazla GERÇEK enerji veriyordu; sonuç
  sınırsız bir iç enerji kaynağı, çevreden kopmuş bir popülasyon ve kârlı
  hale gelen bir "fedakârlık" oldu. `energy_created` sayacı bunun için var.
- **Bir fitness iddiasını enerji olarak uygulamayın.** "Aynı kalori aç bir
  alıcıya daha değerlidir" bir fitness iddiasıdır; muhasebeye girer, enerji
  defterine değil (`need_mode: fitness`).
- **Popülasyon tavana yapışıyorsa seçilim kırıktır.** `at_cap` ve
  `repro_blocked` ölçün. Tavan bağlıyorken "çok toplayan çok ürer" bağı
  +0.05'e kadar düşüyordu; tavan kalkınca +0.74. Enerji biriminde ölçülen
  `b/c` o durumda seçilim ölçütü **değildir**.
- **Fitness korelasyonlarında YAŞ ve SERVET birlikte kontrol edilir.** Yaşlı
  ajan hem çok yer hem çok ürer; çok toplayan hem çok paylaşır hem çok ürer.
  Yalnız yaş kontrolüyle "vermek kârlı" görünüyordu; servet eklenince işaret
  döndü.
- **Bir bulgu, üretildiği dünyanın özelliği olabilir.** Faz 3'ün ana sonucu
  kendi kontrolüne karşı 5/5 ayrışıyordu ve ölçüm doğruydu — ama o dünyada
  paylaşım enerji üretiyordu. Zemin değişince 0/5. Zemini değiştiren her
  düzeltmeden sonra ana bulguları **yeniden doğrulayın**.
- **`r`'yi ETİKETTEN değil GENOMDAN okuyun.** `kin_assortment` soyisim
  eşitliğidir; `genetic_r` genom benzerliğidir. Hamilton eşitsizliği ikincisiyle
  çalışır — aynı soyisim mutasyonla ayrışır, yeni bölünen soy ise ayrılma
  anında genetik olarak aynıdır.
- **Bir katsayıyı muhasebeye koyup onunla kanıt üretmeyin.** `need_bonus`
  çarpanlı `b/c` bir varsayımdır (`bc_ratio_fit`), ondan "Hamilton sağlandı"
  çıkmaz. `b` ve `c` simülasyonun kendi para biriminde — **yavru** cinsinden —
  ölçülür (`tools/hamilton_probe.py`). Ölçüm, varsayımı 2–3 kat fazla
  bulmuştu.
- **Eşiğe yaklaşırken ölçülebilirliği kaybetmeyin.** `r·b/c` 0.989'a çıkan
  koşul dış-grup fırsat payını %3'e düşürdü; o kol okunmaz. Her taramada
  ölçülebilirlik şartını da denetleyin.
- **Kontrol ÖRNEKLEMİ değil BİLGİYİ silmelidir.** `shuffle_identity` defteri
  pozitif fırsatı 17 751'den 417'ye düşürüyordu; o kontrole karşı okunan hiçbir
  oran yorumlanamaz. `shuffle_ledger` aynı sayıda partneri ve aynı değerleri
  bırakıp yalnızca eşleşmeyi bozar. Yeni bir kontrol yazarken **örneklem
  büyüklüğünü iki kolda da ölçüp karşılaştırın**.
- **Tekrarlı karşılaşmada EPİZOT sayın, adım değil.** Aynı komşunun yanında
  100 adım durmak tek karşılaşmadır. Adım-tekrarı %95 iken epizot-tekrarı
  %29'du; mekânı sıkıştırmak zemini yükseltmiyor, **düşürüyor**.
- **YENİ BİR YETENEK EKLERKEN SEÇENEĞİN VAR OLDUĞUNU ÖLÇÜN.** Faz 6'da partner
  seçimi açıldı ama aday havuzu ortalama 1.35 kişiydi: seçim kolu, seçimsiz
  kolla **birebir aynı** `state_hash`'i verdi ve üç koşum boşa gitti. Yeteneğin
  *kullanılabilirliği* bir önkoşuldur ve ölçülür (`pool_multi`). Ortalama tek
  başına yetmez — 1 ve 4 adaylı kararların karışımı da 2.5 ortalama verir.
- **SÖZLEŞME BÜYÜDÜĞÜNDE PARAMETRELER DE TAŞINMALI.** `migrate_weights` Faz
  2'den beri sensör sütunu ekliyordu, ama `genome.params`'a eklenen yeni bir
  isim kayıtlı popülasyonda **yoktu** ve `mutate` mevcut anahtarlar üzerinde
  gezdiği için asla mutasyona uğramadı. Yeni parametre config varsayılanıyla
  eklenir ve `meta["migrated"]["new_params"]` ile **raporlanır**; sessizce genom
  değiştirmek gizlenmemesi gereken şeydir.
- **ÖLÇÜTÜN HER YARISINI KODA KOYUN.** Faz 6 ölçütü iki şey istiyordu:
  kontrolden yukarı ayrışma **ve** taban bandından çıkma. Araç yalnızca Welch
  t'ye bakıp "2/3 GEÇTİ → KURDU" yazdı; oysa seviye tabanın içindeydi.
  "Kontrolden yukarı ayrıştı" ile "kurdu" aynı şey değildir; test aracı ölçüt
  dosyasıyla karşılaştırır.
- **YETENEK Mİ POLİTİKA MI: rastgele-kullanım kontrolü şart.** Faz 6'da
  işbirliği %0.44 → %0.89 çıktı, ama **rastgele** seçim de aynısını yaptı
  (4/5 seed). Yeni bir karar yeteneği eklerken "yeteneği rastgele kullanan" bir
  kol olmadan artışı politikaya yazamazsınız.
- **SEÇİCİLİK REFERANSI, POLİTİKA YOKKEN SEÇİLECEK OLANDIR.** Havuz ortalamasına
  karşı okunan seçicilik politika hiç yokken bile +0.05 çıkıyor; en yakın komşu
  uzamsal olarak zaten daha akraba ve tekrarlı bitişiklik yüzünden daha sık
  defteri pozitif. Aynı sonda referansa göre **zıt işaret** verebiliyor —
  hangisinin kanıt olduğu önceden yazılır.
- **ZEMİNİNİZİ ÖLÇÜN, VARSAYMAYIN.** Bir sosyal ölçüm yapmadan önce
  `tools/diversity_report.py` ile etkin soy ve dış-grup fırsat payını okuyun.
  Faz 5 ve Faz 6'nın bütün koşumları etkin soy ~1 ve dış-grup payı %0.1–4.6
  olan bir zeminde üretildi: "grup-içi vs grup-dışı" ölçülürken ortada **tek
  grup** vardı. Ölçüt: etkin soy ≥ 5.0 **ve** dış-grup payı ≥ %10.
- **TAZE BAŞLANGIÇ ÇEŞİTLİLİK DEMEK DEĞİLDİR.** Sezgi "rastgele 0. nesil en
  çeşitlidir" der; ölçüm tersini söyledi. Rastgele ağlardan birkaçı çalışan bir
  devreye sahiptir ve **ilk 500 adımda** hepsini alır (en büyük soy %32 → %99).
  Sıfırdan evrim güçlü yönlü seçilimdir, güçlü yönlü seçilim soy çeşitliliğini
  siler. Ölçülebilir soy çeşitliliği isteyen deney
  `docs/faz4tani/population_taban.npz` tohumuyla kurulur.
- **ETİKET ÇEŞİTLİLİĞİ İLE GENOM ÇEŞİTLİLİĞİ BİRBİRİNİ İTER.** Seçilimin
  üzerinde çalışacağı varyans ne kadar çoksa süpürge o kadar hızlı. "Hem çok soy
  hem çok genetik varyans" bir ayar noktası değil, bir gerilim; hangisini
  ölçtüğünüzü yazın (`lineage_effective` vs `weight_diversity` vs `genetic_r`).
- **BİR YERİ ONARMAK BAŞKA YERDE ÖLÇÜMÜ BOZABİLİR.** Faz 4.5'te seçilim
  zincirini onardık (yemek → yavru +0.047 → +0.738); bu, Faz 5/6 zemininde soy
  çeşitliliğinin çökmesinin muhtemel nedeni. Zemini değiştiren her düzeltmeden
  sonra yalnızca ana bulguları değil **ölçülebilirliği** de yeniden denetleyin.
- **BİR KALDIRACIN "ÇALIŞTIĞINI" GÖSTERMEK İÇİN BİLGİSİZ SÜRÜMÜNÜ DE KOŞUN.**
  Faz 8'in yoğunluk cezası çeşitliliği kurtardı — ama karıştırılmış etiketten
  hesaplanan kontrol **daha fazla** enerji yakıp hiçbir şey kurtarmadı. Ceza
  eklemek tek başına seçilim baskısını zayıflatır; kaldıracın BİLGİ üzerinden
  çalıştığı ancak o kontrol varsa söylenebilir.
- **ETİKETE BAKAN BİR KALDIRAÇ ETİKET ÇEŞİTLİLİĞİNİ TANIM GEREĞİ YÜKSELTİR.**
  Faz 8'in cezası soyisme bakıyor; "çeşitlilik korundu" demek için
  `weight_diversity`'nin düşmediğini **ve** `genetic_r`'nin çökmediğini ayrıca
  göstermek gerekti. Ölçtüğünüz şeyi doğrudan ödüllendiren bir mekanizmada
  döngüsellik şartını ölçüt dosyasına önceden yazın.
- **ETİKET BOLLUĞU ÖLÇÜLEBİLİRLİK DEĞİLDİR.** Faz 9'da melez etiket
  `lineage_effective`'i 10.24 → 21.60 çıkardı ama dış-grup fırsat payını
  %49.7 → %31.0 (ve iki seed'de %10'un altına) düşürdü — iki sayı **zıt yönde**
  hareket etti. "Kaç farklı etiket var" ile "yabancı bulabiliyor muyum" ayrı
  sorulardır; sosyal ölçümün ihtiyacı ikincisidir.
- **GERİ DÖNÜŞSÜZ BİR ETİKET KURALI MANDALDIR.** "Melez saf döller" kuralı,
  doğumların binde beşi melez olsa bile payı %53'e çıkardı: oran yalnızca
  **hızı** belirliyor, doyumu değil. Yeni bir etiket kuralı yazarken "geri
  dönüşü var mı" diye sorun; yoksa kaçınılmaz olarak doyar.
- **KATEGORİ SINIRINI ÖLÇÜYE ÇEVİRİRKEN EŞİĞİ ÖNCEDEN VE AYRI YAZIN.** Faz 9
  revizesinde akrabalık sürekli orana çevrildi; sensöre **ham** oran girer,
  fakat in/out sayımı bir eşik ister. O eşik (`out_threshold: 0.5`) koşumdan
  önce ilan edildi ve **yalnızca analizde** kullanılır — kaynak testi karar
  dalına sızmadığını denetler. Ölçünün kendisi ile ölçüyü raporlamak için
  kullanılan kategori ayrı şeylerdir; ikisini aynı yerde tanımlarsanız
  "eşiği sonuçtan sonra seçtim" itirazına cevabınız kalmaz.
- **İKİ ADAY FORMÜL VARSA TARAFSIZ ZEMİNDE KIYASLAYIN.** `jaccard` ile `mean`
  arasındaki seçim, adaylardan biriyle koşulmuş bir popülasyonda ölçülseydi
  kendi varsayımını ölçmüş olurdu; kalibrasyon bu yüzden `binary` koşumunda
  yapıldı. Ve seçim ölçütü (genom benzerliğiyle korelasyon) **ölçülebilirlik
  sonucundan bağımsız** ilan edildi — yoksa "hangisi istediğim tabloyu
  veriyorsa o" olurdu.
- **ÖNKOŞULU GEÇMEYEN KOLDAN SONUÇ OKUMAYIN — ÖNKOŞUL KOLDAN KOLA DEĞİŞİR.**
  Aynı `rate` (0.005) ikili kolda %53 melez üretirken sürekli kolda %0.1'de
  kaldı: mekanik aynı, zemin farklı. Önkoşul olmasaydı "sürekli akrabalık
  dış-grup payını korudu" diye yanlış pozitif raporlanacaktı — oysa orada
  okunacak melez yoktu.
- **KALİBRASYONDA "ÖLÇÜTÜ GEÇEN EN KÜÇÜK" KURALINA SADIK KALIN.** Faz 9
  revizesinde `rate = 0.05` asıl ölçütü de geçiyordu ve **seçilmedi**; kural
  önkoşulu geçen en küçük değeri (0.02) söylüyordu. Seçilseydi parametre,
  istenen sonucu verene kadar ayarlanmış olurdu. Reddedilen değeri de raporlayın.
- **KALICI DURUMUN HEPSİNİ DİSKE YAZIN.** `population.npz` `surname2`'yi hiç
  kaydetmiyordu: kaydedilmiş bir melez koloni geri yüklendiğinde **saf**
  görünüyordu, yani "melez tohum" diye bir şey olamazdı. Faz 6'da aynı tuzağın
  parametre versiyonu mekaniği sessizce öldürmüştü. Genoma yeni bir alan
  eklerken kayıt/yükleme yuvarlak testini de yazın.
- **HER MOTOR YAZILMALI, `np.empty` DÖNDÜRÜLMEMELİ.** Saldırı motoru dokuzuncu faza kadar
  boyunca bellekten okundu: değer deterministik, kalıtsal ve seçilime duyarlıydı,
  bu yüzden hiçbir metrik ve test yakalamadı. `test_every_motor_is_written`
  belleği önceden kirletip arar; yeni bir beyin eklerken de geçmek zorunda.
- **ORTALAMAYI OKUMADAN ÖNCE BİR SİNEĞE BAKIN.** `tools/agent_trace.py` yeni bir
  mekanikte ilk koşulacak araçtır. Faz 4.5'in enerji pompasını da, saldırı
  motorunu da tek pencerede bayraklar (ikisi de testle sabit).
- **KARIŞTIRMA KONTROLÜ BAĞLAMI AYIRAMAZ.** `shuffle_surnames` etiketi bilgisiz
  kılarken yerden de koparır; "yabancı hep yama kenarında" gibi bir etki asıl
  kolda ayrımcılık gibi görünür. "Kanalı okuyor" cümlesi için
  `tools/insitu_probe.py` gerekir.
- **BİR SONDANIN KENDİSİNİ DE BİLİNEN BİR DEVREDE SINAYIN.** Yerinde sondanın ilk
  sürümü yoğunluk etiketini yüklemiyordu; testi yazılmasaydı yanlış ekolojide
  ölçülmüş bir tablo raporlanacaktı.
- Test: `python -m unittest discover -s tests` yeşil kalmalı.
