"""Metrik toplama ve CSV yazimi.

Basari olcutunu gozle degil sayiyla takip edebilmek icin her adimda
populasyon, enerji, kaynak ve davranis istatistikleri kaydedilir.
Faz 2/3 icin ayrilan sutunlar (cooperation_rate, behavior_diversity)
Faz 1'de 0 doner ama sutun semasi bastan sabittir — grafik kodu bozulmasin.
"""

from __future__ import annotations

import csv
import math
import os

import numpy as np

from .lineage import label_key

BASE_COLUMNS = [
    "step",
    "generation",
    "population",
    "births",
    "deaths",
    "death_starved",
    "death_hazard",
    "death_old_age",
    "death_killed",
    "death_predator",
    "mean_energy",
    "std_energy",
    "mean_age",
    "max_lineage",
    "food_total",
    "food_fill",       # food_total / kapasite
    "food_eaten",      # bu adimda yenen birim
    "mean_speed",
    "mean_food_eaten", # ajan basina yasam boyu
    "clustering",      # komsu yakinligi (0..1) — surulesme gostergesi
    "behavior_diversity", # Faz 2: genom parametrelerinin std ortalamasi
    "weight_diversity",   # Faz 2: sinir agi agirliklarinin std ortalamasi
    # --- Faz 3: akrabalik ve isbirligi ---
    "lineage_count",      # yasayan farkli soyisim sayisi
    "lineage_effective",  # etkin soy sayisi (Shannon entropisinin usu)
    "lineage_largest",    # en buyuk soyun populasyon payi
    "share_events",       # o adimda gerceklesen paylasim
    "share_energy",       # aktarilan enerji
    "cooperation_rate",   # paylasim / firsat (tum firsatlar)
    "coop_in_group",      # P(paylas | en yakin AKRABA)
    "coop_out_group",     # P(paylas | en yakin YABANCI)
    "kin_bias",           # ham fark: coop_in_group - coop_out_group (KONFOUNDLU)
    "kin_bias_adj",       # enerji katmanli duzeltilmis fark  <-- guvenilen olcu
    "opp_kin",            # ornek buyuklugu: en yakini akraba olan ajan-adim
    "opp_nonkin",         # ornek buyuklugu: en yakini yabanci olan ajan-adim
    "kin_expected",       # iyi karismis dunyada beklenen akraba-komsu orani
    "kin_observed",       # gozlenen akraba-komsu orani
    "kin_assortment",     # (gozlenen-beklenen)/(1-beklenen)  ~ Hamilton'un r'si
    "pick_not_nearest",   # secim EN YAKIN olmayani sectiyse (Faz 6)
    "pool_size",          # ortalama aday havuzu buyuklugu
    "pool_multi",         # kararlarin kaci >=2 adayliydi (SECIM ONKOSULU)
    "immigrants",         # Faz 7: taze kurucu genomla dogan yavru sayisi
    "crowding_drain",     # Faz 8: yogunluk cezasinin yaktigi enerji (GIDER)
    "hybrid_share",       # Faz 9: populasyonun kaci MELEZ etiketli
    "hybrid_births",      # Faz 9: birlesik etiketle dogan yavru sayisi
    "opp_hybrid",         # Faz 9: en yakini melez olan firsat (ORNEK BUYUKLUGU)
    "opph_pk", "opph_hyb", "opph_nn",   # uc hucrenin firsat sayilari
    "coop_pure_kin", "coop_hybrid_kin", "coop_out",   # P(paylas | hucre)
    "atk_pure_kin", "atk_hybrid_kin", "atk_out",      # P(saldir | hucre)
    "kin_r_mean",         # Faz 9 revize: firsatlarin ORTALAMA akrabalik orani
    "hyb_share_adj",      # MELEZ akrabaya paylasim - SAF akrabaya (katmanli)
    "hyb_atk_adj",        # ayni sey saldirida
    "hyb_share_vs_out_adj",  # melez akrabaya paylasim - YABANCIYA (katmanli)
    "pick_kin_rate",      # secilenin akraba olma orani
    "pool_kin_rate",      # HAVUZDAKI akraba orani (referans)
    "pick_kin_sel",       # secicilik: secilen - EN YAKIN (0 ise politika yok)
    "pick_kin_sel_raw",   # secilen - havuz ortalamasi — KONFOUNDLU, kanit degil
    "pick_ledger_sel",    # ayni sey defteri pozitif partner icin
    "recip_bias",         # ham P(paylas|defter+) - P(paylas|defter<=0) — KONFOUNDLU
    "recip_bias_adj",     # enerji katmanli karsiliklilik (guvenilen olcu, Faz 5)
    "retal_bias_adj",     # enerji katmanli MISILLEME (bana saldirana saldirdim mi)
    "opp_ledger_pos",     # defteri pozitif olan firsat sayisi (kucukse gurultu)
    "opp_ledger_neg",
    "ledger_pos_share",   # firsatlarin kaci defteri pozitif partnerle
    "bc_ratio",           # ENERJI birimi b/c — korunumlu modda yapisal olarak <= 1
    "bc_ratio_fit",       # FITNESS birimi TAHMINI (need_bonus carpaniyla) — varsayim
    "rescue_share",       # paylasimlarin kaci olmek uzere olan birine gitti
    # --- Faz 3 adim 2: saldiri (dort hucreli matrisin ikinci satiri) ---
    "attack_events",
    "attack_damage",
    "attack_kills",
    "hostility_rate",     # saldiri / firsat
    "attack_in_group",    # P(saldir | en yakin AKRABA)
    "attack_out_group",   # P(saldir | en yakin YABANCI)
    "attack_kin_bias",    # ham fark (akrabaya saldiri egilimi) — KONFOUNDLU
    "attack_kin_bias_adj",# enerji katmanli duzeltilmis fark
    # --- Faz 4: dogal avci ---
    "predator_strikes",
    "predator_kills",
    "predation_risk",     # oldurme / ajan  (kisi basi avlanma baskisi)
    "repro_blocked",      # tavan yuzunden yanan ureme hakki (Faz 4.5)
    "at_cap",             # populasyon max_count'a degdi mi (0/1)
    "genetic_r",          # aktor-komsu GENOM benzerligi (Hamilton r, Faz 4.6)
    "genetic_r_pairs",    # kac cift uzerinden hesaplandi (kucukse gurultu)
    # --- Faz 10: eseyli ureme + isaret akrabaligi ---
    "marker_effective",   # lokus basina etkin alel sayisi (aseksuelde = etkin soy)
    "marker_largest",     # en yaygin alelin ortalama payi
    "mate_births",        # es ile gerceklesen dogum
    "mate_out_share",     # bunlarin kaci YABANCI ebeveynlerden (ONKOSUL)
    "mate_blocked",       # es bulamadigi icin bekleyen ureme hakki
    "mate_pool_size", "mate_multi",
    "mate_not_nearest",
    "mate_kin_sel",       # r(secilen es) - r(EN YAKIN aday); politika yoksa 0
    "energy_created",     # paylasimin yarattigi net enerji — korunumlu modda 0
]


class Metrics:
    """Adim adim kayit tutar, istege bagli olarak CSV'ye yazar.

    Genom parametreleri icin `gp_<ad>` sutunlari calisma aninda eklenir:
    evrimin YONUNU (hangi parametre nereye kaydi) izleyebilmek icin.
    """

    def __init__(self, cfg, out_dir: str, param_names=()):
        self.cfg = cfg
        self.enabled = bool(cfg.get("metrics.enabled", True))
        self.every = max(1, int(cfg.get("metrics.every", 1)))
        self.param_names = sorted(param_names)
        self.columns = BASE_COLUMNS + [f"gp_{n}" for n in self.param_names]
        self.rows: list[dict] = []
        self._fh = None
        self._writer = None
        self._gen_fh = None
        self._gen_writer = None
        self._gen_written = 0
        self.gen_path = ""
        self.out_dir = out_dir
        if self.enabled:
            os.makedirs(out_dir, exist_ok=True)
            self.path = os.path.join(out_dir, str(cfg.get("metrics.csv", "metrics.csv")))
            self._fh = open(self.path, "w", newline="", encoding="utf-8")
            self._writer = csv.DictWriter(self._fh, fieldnames=self.columns)
            self._writer.writeheader()
        else:
            self.path = ""

    # ------------------------------------------------------------------
    def record(self, sim) -> dict | None:
        self.sync_generations(sim)
        if not self.enabled or sim.step_index % self.every != 0:
            return None
        row = self._collect(sim)
        self.rows.append(row)
        self._writer.writerow(row)
        return row

    def sync_generations(self, sim) -> None:
        """Yeni tamamlanan nesil satirlarini generations.csv'ye ekler."""
        rows = getattr(sim, "generation_rows", None)
        if not self.enabled or not rows or self._gen_written >= len(rows):
            return
        if self._gen_writer is None:
            self.gen_path = os.path.join(self.out_dir, "generations.csv")
            self._gen_fh = open(self.gen_path, "w", newline="", encoding="utf-8")
            self._gen_writer = csv.DictWriter(self._gen_fh, fieldnames=list(rows[0]))
            self._gen_writer.writeheader()
        for row in rows[self._gen_written :]:
            self._gen_writer.writerow(row)
        self._gen_fh.flush()
        self._gen_written = len(rows)

    def _collect(self, sim) -> dict:
        agents = sim.agents
        n = len(agents)
        if n:
            energy = np.fromiter((a.energy for a in agents), dtype=np.float64, count=n)
            age = np.fromiter((a.age for a in agents), dtype=np.float64, count=n)
            speed = np.fromiter(
                (float(a.last_motors[1]) * float(sim.cfg.agents.motors.max_speed) for a in agents),
                dtype=np.float64,
                count=n,
            )
            eaten = np.fromiter((a.food_eaten for a in agents), dtype=np.float64, count=n)
            lineage = max(a.genome.lineage for a in agents)
        else:
            energy = age = speed = eaten = np.zeros(0)
            lineage = 0

        row = {
            "step": sim.step_index,
            "generation": getattr(sim, "generation", 0),
            "population": n,
            "births": sim.stats_step["births"],
            "deaths": sim.stats_step["deaths"],
            "death_starved": sim.stats_step["death_starved"],
            "death_hazard": sim.stats_step["death_hazard"],
            "death_old_age": sim.stats_step["death_old_age"],
            # BU IKISI BASE_COLUMNS'ta vardi ama satira hic yazilmiyordu:
            # CSV'ye bos hucre dusuyor, summary'de 0 gorunuyordu.
            "death_killed": sim.stats_step["death_killed"],
            "death_predator": sim.stats_step["death_predator"],
            "mean_energy": _r(energy.mean() if n else 0.0),
            "std_energy": _r(energy.std() if n else 0.0),
            "mean_age": _r(age.mean() if n else 0.0),
            "max_lineage": lineage,
            "food_total": _r(sim.world.food_total, 2),
            "food_fill": _r(sim.world.food_total / max(1e-9, sim.world.food_capacity_total), 4),
            "food_eaten": _r(sim.stats_step["food_eaten"], 4),
            "mean_speed": _r(speed.mean() if n else 0.0, 4),
            "mean_food_eaten": _r(eaten.mean() if n else 0.0),
            "clustering": _r(clustering_index(sim), 4),
            "behavior_diversity": _r(behavior_diversity(agents), 5),
            "weight_diversity": _r(weight_diversity(agents), 5),
            "predator_strikes": sim.stats_step.get("predator_strikes", 0),
            "predator_kills": sim.stats_step.get("predator_kills", 0),
            "predation_risk": _r(sim.stats_step.get("predator_kills", 0) / max(1, n), 6),
            "repro_blocked": sim.stats_step.get("repro_blocked", 0),
            "at_cap": int(n >= int(sim.cfg.agents.max_count)),
            "energy_created": _r(sim.stats_step.get("energy_created", 0.0), 4),
        }
        lin = lineage_stats(agents)
        row.update(lin)
        row.update(genetic_relatedness(agents))
        row.update(marker_stats(agents))
        row.update(social_rates(sim.stats_step))
        row.update(
            kin_assortment(
                sim.stats_step.get("opp_kin", 0),
                sim.stats_step.get("opp_nonkin", 0),
                lin.get("kin_expected", 0.0),
            )
        )
        means = genome_param_means(agents)
        for name in self.param_names:
            row[f"gp_{name}"] = _r(means.get(name, 0.0), 4)
        return row

    def close(self) -> None:
        if self._fh:
            self._fh.close()
            self._fh = None
        if self._gen_fh:
            self._gen_fh.close()
            self._gen_fh = None

    # ------------------------------------------------------------------
    def summary(self, sim=None) -> str:
        if not self.rows:
            return "(metrik yok)"
        first, last = self.rows[0], self.rows[-1]
        pop = [r["population"] for r in self.rows]
        en = [r["mean_energy"] for r in self.rows]
        half = len(self.rows) // 2
        lines = [
            f"  adim              : {first['step']} -> {last['step']}",
            f"  populasyon        : baslangic {first['population']}, son {last['population']}, "
            f"tepe {max(pop)}, dip {min(pop)}",
            f"  ortalama enerji   : ilk yari {np.mean(en[:half or 1]):.1f}, "
            f"son yari {np.mean(en[half:]):.1f}",
            f"  toplam dogum      : {sum(r['births'] for r in self.rows)}",
            f"  toplam olum       : {sum(r['deaths'] for r in self.rows)} "
            f"(aclik {sum(r['death_starved'] for r in self.rows)}, "
            f"tehlike {sum(r['death_hazard'] for r in self.rows)}, "
            f"yaslilik {sum(r['death_old_age'] for r in self.rows)}, "
            f"oldurulme {sum(r.get('death_killed', 0) for r in self.rows)}, "
            f"avci {sum(r.get('death_predator', 0) for r in self.rows)})",
            f"  en uzun soy zinciri: {last['max_lineage']} nesil",
            f"  yemek doluluk     : baslangic {first['food_fill']:.3f}, son {last['food_fill']:.3f}",
            f"  kumelenme indeksi : {np.mean([r['clustering'] for r in self.rows]):.3f}",
            f"  TAVAN BASKISI     : adimlarin %{np.mean([r.get('at_cap', 0) for r in self.rows]) * 100:.1f}'i "
            f"tavanda, yanan ureme hakki {sum(r.get('repro_blocked', 0) for r in self.rows)}",
            f"  davranis cesitliligi: {last['behavior_diversity']:.5f}"
            f"   {'(klonlar)' if last['behavior_diversity'] == 0 else ''}",
            f"  agirlik cesitliligi : {last.get('weight_diversity', 0.0):.5f}",
        ]
        lines += self._evolution_summary(sim)
        return "\n".join(lines)

    def _evolution_summary(self, sim) -> list[str]:
        rows = getattr(sim, "generation_rows", None) if sim is not None else None
        if not rows:
            return []
        first, last = rows[0], rows[-1]
        half = max(1, len(rows) // 3)
        early = np.mean([r["mean_fitness"] for r in rows[:half]])
        late = np.mean([r["mean_fitness"] for r in rows[-half:]])
        change = (late - early) / abs(early) * 100.0 if abs(early) > 1e-9 else 0.0
        out = [
            "",
            f"  --- EVRIM ({len(rows)} nesil, mod: {getattr(sim, 'mode', '?')}) ---",
            f"  ort. fitness      : nesil {first['generation']} -> {last['generation']}: "
            f"{first['mean_fitness']:.1f} -> {last['mean_fitness']:.1f}",
            f"  ilk/son ucte bir  : {early:.1f} -> {late:.1f}  ({change:+.1f}%)",
            f"  en iyi fitness    : {max(r['max_fitness'] for r in rows):.1f}",
            f"  ort. yenen yemek  : {first['mean_food_eaten']:.2f} -> {last['mean_food_eaten']:.2f}",
        ]
        used = _params_used_by_brain(self.cfg)
        drift = [
            (name[3:], first[name], last[name])
            for name in last
            if name.startswith("gp_") and abs(last[name] - first[name]) > 1e-6
        ]
        drift.sort(key=lambda t: -abs(t[2] - t[1]))
        effective = [d for d in drift if used is None or d[0] in used]
        neutral = [d for d in drift if used is not None and d[0] not in used]

        if effective:
            out.append("  genom kaymasi — beynin OKUDUGU parametreler:")
            for name, a, b in effective[:5]:
                out.append(f"    {name:18s} {a:+.3f} -> {b:+.3f}  ({b - a:+.3f})")
        if neutral:
            out.append(
                f"  notr suruklenme   : {len(neutral)} parametre "
                f"(bu beyin okumuyor; en cok {neutral[0][0]} {neutral[0][2] - neutral[0][1]:+.3f}) "
                "-> yerlesik drift referansi"
            )
        if self.gen_path:
            out.append(f"  nesil CSV         : {self.gen_path}")
        return out


def _params_used_by_brain(cfg) -> tuple[str, ...] | None:
    """Secili beyin backend'inin fiilen okudugu genom parametreleri.

    rnn beyninde davranis agirliklarda saklidir; isimli parametrelerin cogu
    okunmaz. Bunlari "evrimlesti" diye raporlamak yaniltici olur.
    """
    from .brains import brain_class  # gec import: dairesel bagimlilik olmasin

    try:
        return brain_class(cfg).uses_params
    except KeyError:
        return None


def _r(v, nd: int = 3) -> float:
    v = float(v)
    return round(v, nd) if math.isfinite(v) else 0.0


def clustering_index(sim) -> float:
    """Morisita benzeri kumelenme indeksi (O(n), her adimda ucuz).

    Dunya komsu-yaricapi buyuklugunde kutulara bolunur, ajanlarin kutulara
    dagilimi rastgele dagilimla karsilastirilir.
      ~0  : rastgele dagilim
      >0  : kumelenme / surulesme (kaynak yamalarina toplanma)
      <0  : birbirinden kacinma / duzgun yayilma
    """
    agents = sim.agents
    n_agents = len(agents)
    if n_agents < 4:
        return 0.0
    world = sim.world
    box = max(2.0, float(sim.cfg.agents.senses.neighbor_radius))
    nx = max(2, int(world.width / box))
    ny = max(2, int(world.height / box))
    counts = np.zeros(nx * ny, dtype=np.int64)
    for a in agents:
        i = min(int(a.x / world.width * nx), nx - 1)
        j = min(int(a.y / world.height * ny), ny - 1)
        counts[j * nx + i] += 1
    denom = n_agents * (n_agents - 1)
    if denom <= 0:
        return 0.0
    morisita = counts.size * float((counts * (counts - 1)).sum()) / denom
    if morisita <= 1e-9:
        return -1.0
    return float(np.clip(1.0 - 1.0 / morisita, -1.0, 1.0))


def lineage_stats(agents) -> dict[str, float]:
    """Soy cesitliligi.

    Soy cesitliligi cokerse herkes akraba olur ve in-group/out-group ayrimi
    anlamini yitirir — bu yuzden metrik olarak izlenmesi sart.
    `lineage_effective` = exp(Shannon entropisi): 10 soydan 9'u tek bireyse
    ham sayi 10 der, etkin sayi ~1 der.
    """
    n = len(agents)
    if n == 0:
        return {"lineage_count": 0, "lineage_effective": 0.0, "lineage_largest": 0.0}
    counts: dict[int, int] = {}
    for a in agents:
        # Faz 9: melez KENDI grubudur. `label_key` alanlardan hesaplanir —
        # metoda baglanmaz, cunku testlerdeki genom taklitleri de bu yoldan
        # gecer ve olcum kodu taklide bagimli olmamali.
        key = label_key(a.genome.surname, getattr(a.genome, "surname2", -1))
        counts[key] = counts.get(key, 0) + 1
    p = np.array(list(counts.values()), dtype=np.float64) / n
    entropy = float(-(p * np.log(p)).sum())
    return {
        "lineage_count": len(counts),
        "lineage_effective": round(float(np.exp(entropy)), 3),
        "lineage_largest": round(float(p.max()), 4),
        # Iyi karismis (uzamsal yapisiz) bir dunyada iki rastgele bireyin ayni
        # soydan olma olasiligi. Assortment'in taban cizgisi.
        "kin_expected": round(float((p * p).sum()), 5),
        # Faz 9: melez payi. Etiket sayimi melezi KENDI grubu sayar, yani melez
        # uretmek `lineage_effective`'i tanim geregi yukseltebilir — olcutler
        # bu yuzden MELEZ-YOK koluna karsi okunur (docs/faz9/olcut.md).
        "hybrid_share": round(
            sum(1 for a in agents
                if getattr(a.genome, "surname2", -1) >= 0) / n, 5),
    }


def marker_stats(agents) -> dict[str, float]:
    """Isaret cesitliligi (Faz 10): lokus basina ETKIN ALEL sayisi, ortalama.

    Aseksuel kolonide butun lokuslar soyla birlikte kalitildigi icin (mutasyon
    0'da) tam olarak `lineage_effective`'tir; iki ebeveynli uremede tek bir
    "soy" olmadigindan cesitlilik ancak boyle sayilabilir.
    """
    if not agents or not getattr(agents[0].genome, "markers", np.zeros(0)).size:
        return {"marker_effective": 0.0, "marker_largest": 0.0}
    marks = np.array([a.genome.markers for a in agents])
    n = marks.shape[0]
    eff, top = [], []
    for col in marks.T:
        p = np.unique(col, return_counts=True)[1] / n
        eff.append(float(np.exp(-(p * np.log(p)).sum())))
        top.append(float(p.max()))
    return {
        "marker_effective": round(float(np.mean(eff)), 3),
        "marker_largest": round(float(np.mean(top)), 4),
    }


def genetic_relatedness(agents) -> dict[str, float]:
    """GERCEKLESEN akrabalik r'si: aktor ile EN YAKIN KOMSUSU arasindaki
    genom benzerligi, Hamilton'un regresyon tanimiyla.

        r = Sum_k Cov(x_k^aktor, x_k^alici) / Sum_k Var(x_k^aktor)

    k genom AGIRLIK boyutlari uzerinde gezer, kovaryans ciftler arasinda
    alinir. Rastgele eslesmede 0, klonlarda 1.

    NEDEN SOYISIM YETMEZ: `kin_assortment` etiket esitligini olcer, genetik
    ozdesligi degil. Ayni soyisim mutasyonla ayrisir; farkli soyisimler
    (split_rate) ayrilma aninda genetik olarak AYNIDIR. Hamilton esitsizligi
    etiketle degil genomla calisir, dolayisiyla r kolunu buradan okumak
    gerekir.

    Not: `agents[i].nearest` son adimin anlik degeridir — soy istatistikleri
    gibi bu da donem sonundaki kesittir.
    """
    pairs = [
        (a, a.nearest)
        for a in agents
        if getattr(a, "nearest", None) is not None and a.nearest.alive
    ]
    if len(pairs) < 20:
        return {"genetic_r": 0.0, "genetic_r_pairs": 0}
    A = np.array([p[0].genome.weights for p in pairs], dtype=np.float64)
    B = np.array([p[1].genome.weights for p in pairs], dtype=np.float64)
    if A.ndim != 2 or A.shape[1] == 0:
        return {"genetic_r": 0.0, "genetic_r_pairs": 0}
    # Ortak (havuz) ortalamasiyla merkezle: aktor ve alici ayni populasyondan.
    mu = 0.5 * (A.mean(axis=0) + B.mean(axis=0))
    Ac, Bc = A - mu, B - mu
    var = float((Ac * Ac).sum())
    if var < 1e-12:
        return {"genetic_r": 0.0, "genetic_r_pairs": len(pairs)}
    return {
        "genetic_r": round(float((Ac * Bc).sum()) / var, 5),
        "genetic_r_pairs": len(pairs),
    }


def kin_assortment(opp_kin: float, opp_nonkin: float, expected: float) -> dict[str, float]:
    """Akrabalarin MEKANSAL olarak ne kadar bir arada oldugu (~ Hamilton'un r'si).

        assortment = (gozlenen - beklenen) / (1 - beklenen)

    gozlenen = en yakin komsusu akraba olan ajan-adim orani
    beklenen = ayni oran, dunya iyi karismis olsaydi (soy frekanslarinin kareleri)

    0  : akrabalar rastgele dagilmis — akrabalik secilimi icin mekan avantaji yok
    1  : komsular daima akraba

    Faz 3 adim 1'de bu ~0 civarindaydi: baskin soy tum haritaya yayilmisti.
    Hamilton kuralinin (r*b > c) r kolunu buyutmek istiyorsak once BUNU
    buyutmek gerekir.
    """
    total = opp_kin + opp_nonkin
    if total <= 0:
        return {"kin_expected": round(expected, 5), "kin_observed": 0.0, "kin_assortment": 0.0}
    observed = opp_kin / total
    denom = 1.0 - expected
    return {
        "kin_expected": round(expected, 5),
        "kin_observed": round(observed, 5),
        "kin_assortment": round((observed - expected) / denom, 5) if denom > 1e-9 else 0.0,
    }


def social_rates(stats: dict) -> dict[str, float]:
    """Paylasim istatistiklerini AKRABALIGA KOSULLU oranlara cevirir.

    Ham paylasim sayisi yaniltir: komsularinin cogu akrabaysa "akrabaya cok
    paylastim" ayrimcilik degil, sadece firsat dagilimidir. Alici her zaman
    en yakin komsu oldugu icin dogru olcu sudur:
        P(paylas | en yakin akraba)  vs  P(paylas | en yakin yabanci)
    `kin_bias` bu ikisinin farki: >0 ise akrabaya ayrimcilik yapiliyor.
    """
    opp_kin = float(stats.get("opp_kin", 0))
    opp_non = float(stats.get("opp_nonkin", 0))
    in_rate = stats.get("share_kin", 0) / opp_kin if opp_kin else 0.0
    out_rate = stats.get("share_nonkin", 0) / opp_non if opp_non else 0.0
    atk_in = stats.get("attack_kin", 0) / opp_kin if opp_kin else 0.0
    atk_out = stats.get("attack_nonkin", 0) / opp_non if opp_non else 0.0
    total_opp = opp_kin + opp_non
    return {
        "share_events": stats.get("share_events", 0),
        "share_energy": round(float(stats.get("share_energy", 0.0)), 3),
        "cooperation_rate": round(stats.get("share_events", 0) / total_opp, 5) if total_opp else 0.0,
        "coop_in_group": round(in_rate, 5),
        "coop_out_group": round(out_rate, 5),
        "kin_bias": round(in_rate - out_rate, 5),
        "kin_bias_adj": round(stratified_kin_bias(stats), 5),
        "opp_kin": int(opp_kin),
        "opp_nonkin": int(opp_non),
        # --- Faz 6: PARTNER SECIMI ---
        # "Kimi seciyor" sorusu, ADAY HAVUZUNUN profiline karsi okunur;
        # sifira karsi degil. Politika evrimlesmediyse ikisi esittir.
        "pick_not_nearest": round(
            _ratio(stats.get("pick_not_nearest", 0), stats.get("pick_events", 0)), 5
        ),
        # Faz 7: gocmen sayisi. Oran degil MUTLAK sayidir — dogum sayisi
        # koşumlar arasi degistigi icin "kac tane" ile "hangi oranda" ayri
        # okunmali; oran zaten config'te ilan edilmis sabittir.
        "immigrants": int(stats.get("immigrants", 0)),
        # --- FAZ 10: ESEYLI UREME ---
        "mate_births": int(stats.get("mate_births", 0)),
        "mate_out_share": round(
            _ratio(stats.get("mate_out", 0), stats.get("mate_births", 0)), 5),
        "mate_blocked": int(stats.get("mate_blocked", 0)),
        "mate_pool_size": round(
            _ratio(stats.get("mate_pool", 0), stats.get("mate_events", 0)), 4),
        "mate_multi": round(
            _ratio(stats.get("mate_multi", 0), stats.get("mate_events", 0)), 5),
        "mate_not_nearest": round(
            _ratio(stats.get("mate_not_nearest", 0), stats.get("mate_events", 0)), 5),
        # Referans EN YAKIN aday (Faz 6 dersi: havuz ortalamasi konfoundlu).
        "mate_kin_sel": round(
            _ratio(stats.get("mate_pick_r", 0.0) - stats.get("mate_near_r", 0.0),
                   stats.get("mate_events", 0)), 5),
        # --- FAZ 9: MELEZ ETIKET ---
        # Uc hucre: saf akraba / melez akraba / yabanci. Ham oranlar bilgi
        # icindir; KANIT olan, enerji katmanli `_adj` olculeridir ve onlar da
        # kendi KARISTIRMA kontroluna karsi okunur (Faz 3'ten beri ayni kural).
        "hybrid_births": int(stats.get("hybrid_births", 0)),
        "opp_hybrid": int(stats.get("opp_hybrid", 0)),
        # Faz 9 (revize): SUREKLI akrabaligin dagilimi. `opp_kin` esikten SONRA
        # sayilir; bu sutun esikten ONCEKI ham ortalamadir — ikisi birlikte
        # esigin nereye dustugunu gosterir.
        "kin_r_mean": round(
            _ratio(stats.get("kin_r_sum", 0.0), stats.get("kin_r_pairs", 0)), 5),
        "opph_pk": int(stats.get("opph_pk", 0)),
        "opph_hyb": int(stats.get("opph_hyb", 0)),
        "opph_nn": int(stats.get("opph_nn", 0)),
        "coop_pure_kin": round(_ratio(stats.get("shr_pk", 0), stats.get("opph_pk", 0)), 5),
        "coop_hybrid_kin": round(_ratio(stats.get("shr_hyb", 0), stats.get("opph_hyb", 0)), 5),
        "coop_out": round(_ratio(stats.get("shr_nn", 0), stats.get("opph_nn", 0)), 5),
        "atk_pure_kin": round(_ratio(stats.get("atk_pk", 0), stats.get("opph_pk", 0)), 5),
        "atk_hybrid_kin": round(_ratio(stats.get("atk_hyb", 0), stats.get("opph_hyb", 0)), 5),
        "atk_out": round(_ratio(stats.get("atk_nn", 0), stats.get("opph_nn", 0)), 5),
        # ⚠ REFERANS SAF AKRABA: "melez, saf akrabadan farkli mi gorulyor?"
        # Yabanciya karsi okumak baska bir sorudur, ayri sutunda.
        "hyb_share_adj": round(
            stratified_kin_bias(stats, "shr", group="hyb", ref="pk", opp="opph"), 5),
        "hyb_atk_adj": round(
            stratified_kin_bias(stats, "atk", group="hyb", ref="pk", opp="opph"), 5),
        "hyb_share_vs_out_adj": round(
            stratified_kin_bias(stats, "shr", group="hyb", ref="nn", opp="opph"), 5),
        # Faz 8: yogunluk cezasinin yaktigi enerji. GIDER oldugu icin isareti
        # daima >= 0; `energy_created` ile karistirilmamali (o korunum sayaci).
        "crowding_drain": round(float(stats.get("crowding_drain", 0.0)), 3),
        "pool_size": round(_ratio(stats.get("pick_pool", 0), stats.get("pick_events", 0)), 4),
        # ONKOSUL: havuz tek adaydan olusuyorsa "secim" diye bir sey YOKTUR.
        # Ortalama havuz 1.4 iken kollar birebir ayni cikiyordu (olculdu).
        "pool_multi": round(
            _ratio(stats.get("pick_multi", 0), stats.get("pick_events", 0)), 5
        ),
        "pick_kin_rate": round(
            _ratio(stats.get("pick_kin", 0), stats.get("pick_events", 0)), 5
        ),
        "pool_kin_rate": round(_ratio(stats.get("pool_kin", 0), stats.get("pick_pool", 0)), 5),
        # ⚠ ASIL OLCU: secilen vs EN YAKIN. Havuz ortalamasina karsi okumak
        # konfoundludur — akrabalar uzamsal kumelendigi icin en yakin zaten
        # havuzdan daha sik akrabadir; politika hic yokken bile +0.05 cikiyor.
        "pick_kin_sel": round(
            _ratio(stats.get("pick_kin", 0), stats.get("pick_events", 0))
            - _ratio(stats.get("near_kin", 0), stats.get("pick_events", 0)), 5
        ),
        "pick_ledger_sel": round(
            _ratio(stats.get("pick_ledger_pos", 0), stats.get("pick_events", 0))
            - _ratio(stats.get("near_ledger_pos", 0), stats.get("pick_events", 0)), 5
        ),
        # Havuza karsi olan ham fark: bilgi icin tutulur, KANIT DEGILDIR.
        "pick_kin_sel_raw": round(
            _ratio(stats.get("pick_kin", 0), stats.get("pick_events", 0))
            - _ratio(stats.get("pool_kin", 0), stats.get("pick_pool", 0)), 5
        ),
        # --- Faz 5: KARSILIKLILIK (defter isaretine kosullu) ---
        # "Bana veren birine ben de verir miyim?" ve misilleme karsiligi.
        # Ham fark KONFOUNDLUDUR: defteri pozitif olan ajan enerji ALMISTIR,
        # yani zengindir ve zaten daha cok paylasir. `_adj` enerji katmanli.
        "recip_bias": round(
            _ratio(
                sum(stats.get(f"rcp_pos_{b}", 0) for b in range(5)),
                sum(stats.get(f"oppr_pos_{b}", 0) for b in range(5)),
            )
            - _ratio(
                sum(stats.get(f"rcp_non_{b}", 0) for b in range(5)),
                sum(stats.get(f"oppr_non_{b}", 0) for b in range(5)),
            ),
            5,
        ),
        "recip_bias_adj": round(
            stratified_kin_bias(stats, action="rcp", group="pos", opp="oppr"), 5
        ),
        "retal_bias_adj": round(
            stratified_kin_bias(stats, action="rtl", group="neg", opp="oppg"), 5
        ),
        "opp_ledger_pos": int(stats.get("oppr_pos", 0)),
        "opp_ledger_neg": int(stats.get("oppg_neg", 0)),
        "ledger_pos_share": round(
            _ratio(stats.get("oppr_pos", 0),
                   stats.get("oppr_pos", 0) + stats.get("oppr_nonpos", 0)), 5
        ),
        # ENERJI birimi: korunumlu modda yapisal olarak <= 1.
        "bc_ratio": round(_ratio(stats.get("share_benefit", 0.0), stats.get("share_cost", 0.0)), 5),
        # FITNESS birimi TAHMINI (need_bonus carpaniyla). Bu bir VARSAYIMDIR;
        # "r*b/c > 1" diye okumak kendi varsayimini olcmek olur (Faz 4.6).
        # Gercek fitness b ve c'si tools/selection_probe.py ile OLCULUR.
        "bc_ratio_fit": round(
            _ratio(stats.get("share_benefit_fit", 0.0), stats.get("share_cost", 0.0)), 5
        ),
        "rescue_share": round(
            _ratio(stats.get("share_rescue", 0), stats.get("share_events", 0)), 5
        ),
        # --- saldiri: paylasimla BIREBIR ayni sekilde, firsata kosullu ---
        "attack_events": stats.get("attack_events", 0),
        "attack_damage": round(float(stats.get("attack_damage", 0.0)), 3),
        "attack_kills": stats.get("attack_kills", 0),
        "hostility_rate": round(stats.get("attack_events", 0) / total_opp, 5) if total_opp else 0.0,
        "attack_in_group": round(atk_in, 5),
        "attack_out_group": round(atk_out, 5),
        "attack_kin_bias": round(atk_in - atk_out, 5),
        "attack_kin_bias_adj": round(stratified_kin_bias(stats, action="atk"), 5),
    }


def _ratio(num, den) -> float:
    den = float(den)
    return float(num) / den if den > 1e-12 else 0.0


def stratified_kin_bias(
    stats: dict, action: str = "shr", buckets: int = 5, group: str = "kin",
    opp: str = "opp", ref: str = "non",
) -> float:
    """Verici enerjisine gore katmanlanmis akrabalik ayrimciligi.

    NEDEN GEREKLI: akrabalar uzamsal olarak kumelenir, kumeler zengin yemek
    yamalarindadir, oradaki sinekler daha toktur ve paylasacak BUTCESI olan
    ancak tok sinektir. Bu yuzden "en yakini akraba olanlar daha cok paylasti"
    sonucu, hicbir ayrimcilik olmadan da cikar.

    Olculdu: akrabalik sensorunu OKUYAMAYAN refleks beyinle bile ham fark
    +3.8 puan cikiyor. Ham `kin_bias` bu yuzden tek basina kanit degildir.

    Bu fonksiyon karsilastirmayi AYNI enerji katmani icinde yapar ve
    Mantel-Haenszel agirligiyla birlestirir. Katmanlar disi enerji farki
    boylece notrlenir.

    `action`: "shr" (paylasim) ya da "atk" (saldiri). Ayni konfound saldiri
    icin de gecerlidir, bu yuzden ayni duzeltme iki eyleme de uygulanir.

    `group`/`opp`: hangi ikili ayrimin katmanlanacagi. Varsayilan akrabalik
    ("kin" vs "non", firsatlar `opp_*`). Faz 5 karsiliklilik icin
    group="pos", opp="oppr" ile cagrilir: defteri POZITIF olan partner vs
    digerleri. Konfound ayni: defteri pozitif olan ajan ENERJI ALMISTIR,
    yani zengindir ve zaten daha cok paylasir.

    `ref`: KARSILASTIRMA TABANI. Varsayilan "non" (yabanci). Faz 9'da melez
    icin ref="pk" (saf akraba) ile cagrilir: "melez akrabaya, SAF akrabaya
    davranildigindan farkli mi davraniliyor?" Referansi degistirmek sorunun
    kendisini degistirir, bu yuzden acikca yazilir.
    """
    num = den = 0.0
    for b in range(buckets):
        ok = float(stats.get(f"{opp}_{group}_{b}", 0))
        on = float(stats.get(f"{opp}_{ref}_{b}", 0))
        if ok <= 0 or on <= 0:
            continue
        w = ok * on / (ok + on)
        num += w * (
            stats.get(f"{action}_{group}_{b}", 0) / ok
            - stats.get(f"{action}_{ref}_{b}", 0) / on
        )
        den += w
    return num / den if den else 0.0


def genome_param_means(agents) -> dict[str, float]:
    """Genom parametrelerinin populasyon ortalamasi — evrimin YONUNU gosterir."""
    if not agents:
        return {}
    names = sorted(agents[0].genome.params)
    mat = np.array([a.genome.vector(names) for a in agents], dtype=np.float64)
    return {n: float(v) for n, v in zip(names, mat.mean(axis=0))}


def weight_diversity(agents) -> float:
    """Sinir agi agirliklarinin ortalama standart sapmasi.

    `behavior_diversity` isimli parametreleri olcer; rnn beyninde asil
    davranis agirliklarda saklidir, bu yuzden ayri bir sutun tutuluyor.
    """
    if len(agents) < 2 or not agents[0].genome.weights.size:
        return 0.0
    mat = np.array([a.genome.weights for a in agents], dtype=np.float64)
    spread = float(mat.std(axis=0).mean())
    return 0.0 if spread < 1e-12 else spread


def behavior_diversity(agents) -> float:
    """Genom parametrelerinin ortalama standart sapmasi.

    Faz 1'de tum ajanlar klon oldugu icin tam olarak 0.0 olmali —
    bu ayni zamanda 'mutasyon gercekten kapali mi' testidir.
    """
    if len(agents) < 2:
        return 0.0
    names = sorted(agents[0].genome.params)
    mat = np.array([a.genome.vector(names) for a in agents], dtype=np.float64)
    spread = float(mat.std(axis=0).mean())
    # np.std ozdes degerlerde ~1e-15 artik uretir; klonlarda tam 0 gormek istiyoruz
    return 0.0 if spread < 1e-12 else spread
