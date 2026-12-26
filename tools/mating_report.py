#!/usr/bin/env python3
"""FAZ 10 — saldiri motorunun yeniden sinanmasi (S) + eseyli ureme (Ö Z Y E I).

Olcutler KOSUMLARDAN ONCE ilan edildi:
  docs/faz10/olcut_saldiri.md   S1 S2 S3
  docs/faz10/olcut.md           Ö (onkosul) Z (zemin) Y (iddia) E (es secimi) I (isbirligi)

Esikler asagidaki sabitlerdir; `tests/test_phase10.py` bunlari dosyalarla
karsilastirir. Eksik kosum "gecti" sayilmaz.

    python tools/mating_report.py saldiri --runs runs --prefix f10a
    python tools/mating_report.py eseyli  --runs runs --prefix f10
"""

from __future__ import annotations

import argparse
import os
import sys

import numpy as np

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)

from tools.diversity_report import rows as read_rows  # noqa: E402
from tools.seed_sweep import series, welch_t  # noqa: E402

SEEDS = [42, 7, 123, 1, 777]
PASS = 4                    # >= 4/5 seed
T_MIN = 2.0                 # S1, S2, I
SAMPLE_MIN = 0.03           # opp_kin / opp_nonkin payi
LINEAGE_MIN = 5.0           # S3, Z2
SHARE_MIN = 0.10            # S3, Z1 (ic VE dis)
MATE_OUT_MIN = 0.05         # Ö
POP_MIN, FORAGE_MIN = 0.50, 0.70   # Z3
COOP_MIN = 0.024            # I: taban bandinin ustu
SELECT_T = 3.96             # E: uc agirlik icin Bonferroni, sd = 4
RATCHET_SEEDS = 3           # Y: mandal

MATE = ("mate_kin", "mate_energy", "mate_dist")
NEUTRAL = ("pick_kin", "pick_ledger", "pick_need", "pick_energy", "pick_dist")


# ------------------------------------------------------------------ okuma
class Runs:
    def __init__(self, root: str, prefix: str):
        self.root, self.prefix, self._cache = root, prefix, {}

    def path(self, arm: str, seed: int) -> str:
        return os.path.join(self.root, f"{self.prefix}_{arm}_s{seed}")

    def rows(self, arm: str, seed: int) -> list[dict]:
        """Yalnizca BITMIS kosum: yarim bir kosumun son ceyregi yoktur."""
        key = (arm, seed)
        if key not in self._cache:
            d = self.path(arm, seed)
            done = os.path.exists(os.path.join(d, "summary.txt"))
            self._cache[key] = read_rows(d, "generations.csv") if done else []
        return self._cache[key]


def late(rs, key, frac=0.25) -> float:
    x = series(rs, key, frac)
    return float(x.mean()) if x.size else float("nan")


def out_share(rs, frac=0.25, first=False) -> float:
    if first:
        rs, frac = rs[: max(1, len(rs) // 4)], 1.0
    k, n = series(rs, "opp_kin", frac).sum(), series(rs, "opp_nonkin", frac).sum()
    return float(n / (k + n)) if k + n else float("nan")


def readable(rs) -> bool:
    """Ornek sarti: iki siniftan biri %3'un altindaysa t okunmaz."""
    s = out_share(rs, 0.5)
    return SAMPLE_MIN <= s <= 1.0 - SAMPLE_MIN


def compare(asil, kontrol, key) -> tuple[float, bool]:
    if not asil or not kontrol:
        return float("nan"), False
    t = welch_t(series(asil, key), series(kontrol, key))
    return t, readable(asil) and readable(kontrol)


def verdict(name: str, passed: int, total: int, need: int = PASS) -> bool:
    ok = passed >= need
    print(f"  {name}: {passed}/{total} seed (gereken {need})  ->  {'GECTI' if ok else 'GECMEDI'}")
    return ok


def one_sample_t(x) -> float:
    x = np.asarray(x, dtype=float)
    if x.size < 2:
        return 0.0
    se = x.std(ddof=1) / np.sqrt(x.size)
    return float(x.mean() / se) if se > 1e-12 else 0.0


# ------------------------------------------------------------------ S
def attack_report(runs: Runs, seeds) -> dict[str, bool]:
    out = {}
    for mode in ("raw", "bounded"):
        print(f"\n=== {mode} motor ===")
        print(f"  {'seed':>5} {'saldiri t':>10} {'paylas t':>9} {'okunur':>7} "
              f"{'sal ic/dis %':>14} {'(kontrol)':>14} {'disPay ort/kont':>16} "
              f"{'etkinSoy':>9} {'disPay son':>10}")
        s1 = s2 = s3 = n = 0
        for s in seeds:
            a, k = runs.rows(f"{mode}_asil", s), runs.rows(f"{mode}_karistir", s)
            if not a or not k:
                print(f"  {s:5d}  EKSIK")
                continue
            n += 1
            ta, ok = compare(a, k, "attack_kin_bias_adj")
            ts, _ = compare(a, k, "kin_bias_adj")
            le, os_ = late(a, "lineage_effective"), out_share(a)
            s1 += ok and ta < -T_MIN
            s2 += ok and ts > T_MIN
            s3 += le >= LINEAGE_MIN and os_ >= SHARE_MIN
            cell = lambda r: (f"{late(r,'attack_in_group',.5)*100:.2f}/"  # noqa: E731
                              f"{late(r,'attack_out_group',.5)*100:.2f}")
            print(f"  {s:5d} {ta:+10.2f} {ts:+9.2f} {'evet' if ok else 'HAYIR':>7} "
                  f"{cell(a):>14} {cell(k):>14} "
                  f"{out_share(a,.5)*100:7.1f}/{out_share(k,.5)*100:5.1f}% {le:9.2f} {os_*100:9.1f}%")
        out[mode + "_S1"] = verdict("S1 saldiri yabanciya yoneliyor (t < -2)", s1, n)
        out[mode + "_S2"] = verdict("S2 paylasim akrabaya yoneliyor (t > +2)", s2, n)
        out[mode + "_S3"] = verdict("S3 zemin olculebilir", s3, n)
    print("\n  Karar yalnizca `bounded` satirlarindan verilir; `raw` tekrar icindir.")
    return out


# ------------------------------------------------------------------ Ö Z Y E I
def ground(runs: Runs, seeds, arm: str, ref: str) -> tuple[int, int]:
    print(f"\n  {arm} (referans {ref})")
    print(f"  {'seed':>5} {'disPay':>7} {'icPay':>7} {'etkinAlel':>9} {'N':>6} {'N/ref':>6} "
          f"{'topla/ref':>9} {'yaratilan':>9} {'yabanciEs':>9} {'bekleyen/dogum':>14} {'durum':>6}")
    passed = n = 0
    for s in seeds:
        r, b = runs.rows(arm, s), runs.rows(ref, s)
        if not r or not b:
            print(f"  {s:5d}  EKSIK")
            continue
        n += 1
        o, me = out_share(r), late(r, "marker_effective")
        pop, fr = late(r, "population"), late(r, "forage_per_capita") / late(b, "forage_per_capita")
        pr = pop / late(b, "population")
        made = float(np.abs(series(r, "energy_created", 1.0)).sum())
        ok = (o >= SHARE_MIN and 1 - o >= SHARE_MIN and me >= LINEAGE_MIN
              and pr >= POP_MIN and fr >= FORAGE_MIN and made < 1e-6)
        passed += ok
        births = series(r, "births", .25).sum()
        print(f"  {s:5d} {o*100:6.1f}% {(1-o)*100:6.1f}% {me:9.2f} {pop:6.0f} {pr:6.2f} {fr:9.2f} "
              f"{made:9.3f} {late(r,'mate_out_share')*100:8.1f}% "
              f"{series(r,'mate_blocked',.25).sum()/max(1,births):14.1f} {'GECTI' if ok else '-':>6}")
    return passed, n


def marker_genome_corr(path: str) -> float:
    """Son populasyonun BUTUN ciftlerinde corr(isaret r, genom benzerligi).

    Genom benzerligi `metrics.genetic_relatedness` ile ayni tanim: populasyon
    ortalamasina gore merkezlenmis agirliklarin carpimi.
    """
    try:
        with np.load(os.path.join(path, "population.npz"), allow_pickle=False) as d:
            w, m = d["weights"].astype(float), d["markers"]
    except (OSError, KeyError):
        return float("nan")
    if len(w) < 20 or not m.shape[1]:
        return float("nan")
    w = w - w.mean(axis=0)
    i, j = np.triu_indices(len(w), 1)
    r = np.array([(m[a] == m[a + 1:]).mean(axis=1) for a in range(len(m) - 1)], dtype=object)
    r = np.concatenate(list(r)).astype(float)
    g = (w @ w.T)[i, j]
    return float(np.corrcoef(r, g)[0, 1]) if r.std() > 1e-12 and g.std() > 1e-12 else float("nan")


def mating_report(runs: Runs, seeds) -> dict[str, bool]:
    out: dict[str, bool] = {}
    print("OLCUT Ö — mekanik canli mi (yabanci ebeveynli dogum >= %5)")
    alive = [bool(runs.rows("eseyli", s)) and late(runs.rows("eseyli", s), "population") > 0
             and late(runs.rows("eseyli", s), "mate_out_share") >= MATE_OUT_MIN for s in seeds]
    out["Ö"] = verdict("Ö", sum(alive), len(seeds))

    print("\nOLCUT Z — zemin olculebilir mi")
    ground(runs, seeds, "eseysiz", "eseysiz")
    ground(runs, seeds, "eslikopya", "eseysiz")
    p, n = ground(runs, seeds, "eseyli", "eseysiz")
    out["Z"] = verdict("Z (ASIL)", p, n)
    p, n = ground(runs, seeds, "eseyli_m0", "eseysiz_m0")
    out["Z_m0"] = verdict("Z, lokus mutasyonu 0", p, n)
    if out["Z"] and not out["Z_m0"]:
        print("  ⚠ ZEMIN BENIM KOYDUGUM MUTASYON HIZINA BAGLI")

    print("\nOLCUT Y — etiket genoma yakinsiyor mu; mandal var mi")
    print(f"  {'seed':>5} {'corr eseyli':>12} {'corr eslikopya':>15} {'corr eseysiz':>13} "
          f"{'disPay ilk->son (eseyli)':>25} {'(eslikopya)':>18}")
    up = half = 0
    for s in seeds:
        c = {a: marker_genome_corr(runs.path(a, s)) for a in ("eseyli", "eslikopya", "eseysiz")}
        up += c["eseyli"] > c["eslikopya"]
        spans = {}
        for a in ("eseyli", "eslikopya"):
            rs = runs.rows(a, s)
            spans[a] = (out_share(rs, first=True), out_share(rs)) if rs else (np.nan, np.nan)
        half += spans["eseyli"][1] < 0.5 * spans["eseyli"][0]
        f = lambda a: f"%{spans[a][0]*100:.1f} -> %{spans[a][1]*100:.1f}"  # noqa: E731
        print(f"  {s:5d} {c['eseyli']:+12.3f} {c['eslikopya']:+15.3f} {c['eseysiz']:+13.3f} "
              f"{f('eseyli'):>25} {f('eslikopya'):>18}")
    out["Y"] = verdict("Y eseyli > eslikopya", up, len(seeds))
    out["mandal"] = half >= RATCHET_SEEDS
    print(f"  mandal: dis-grup payi {half}/{len(seeds)} seed'de yaridan fazla dustu -> "
          f"{'ESEYLI UREME DE ERITIYOR' if out['mandal'] else 'mandal yok'}")

    if any(runs.rows("essecim", s) for s in seeds):
        out["E"] = choice_report(runs, seeds, out["Ö"])
    if any(runs.rows("eseyli_karistir", s) for s in seeds):
        out["I"] = cooperation_report(runs, seeds, out["Z"])
    return out


def choice_report(runs: Runs, seeds, precondition: bool) -> bool:
    print("\nOLCUT E — es secimi evrimlesti mi" + ("" if precondition else "  (Ö GECMEDI: OKUNMAZ)"))
    found = False
    for arm in ("essecim", "esrastgele"):
        have = [s for s in seeds if runs.rows(arm, s)]
        t = {}
        for p in NEUTRAL + MATE:
            v = [late(runs.rows(arm, s), "gp_" + p) for s in have]
            t[p] = one_sample_t(v)
            print(f"  {arm:>10} {p:>12}: " + " ".join(f"{x:+.3f}" for x in v) + f"   t = {t[p]:+.2f}"
                  + ("   (notr)" if p in NEUTRAL else ""))
        bar = max([SELECT_T] + [abs(t[p]) for p in NEUTRAL])
        chosen = [p for p in MATE if abs(t[p]) > bar and len(have) >= PASS]
        print(f"  {arm}: esik |t| > {bar:.2f}; secilen agirlik: {', '.join(chosen) or 'YOK'}")
        for s in have:
            r = runs.rows(arm, s)
            print(f"    s{s}: aday {late(r,'mate_pool_size'):.2f}, cok adayli "
                  f"{late(r,'mate_multi')*100:.0f}%, en yakini atlama {late(r,'mate_not_nearest')*100:.1f}%, "
                  f"r(secilen)-r(en yakin) {late(r,'mate_kin_sel'):+.4f}")
        if arm == "essecim":
            found = bool(chosen) and precondition
    return found


def cooperation_report(runs: Runs, seeds, precondition: bool) -> bool:
    print("\nOLCUT I — isbirligi" + ("" if precondition else "  (Z GECMEDI: OKUNMAZ)"))
    print(f"  {'seed':>5} {'paylas t':>9} {'isbirligi':>10} {'(kont)':>8} {'okunur':>7} "
          f"{'saldiri t':>10} {'disPay asil/kont':>17}")
    both = n = 0
    for s in seeds:
        a, k = runs.rows("eseyli", s), runs.rows("eseyli_karistir", s)
        if not a or not k:
            print(f"  {s:5d}  EKSIK")
            continue
        n += 1
        t, ok = compare(a, k, "kin_bias_adj")
        ta, _ = compare(a, k, "attack_kin_bias_adj")
        c = late(a, "cooperation_rate")
        both += ok and t > T_MIN and c > COOP_MIN
        print(f"  {s:5d} {t:+9.2f} {c*100:9.2f}% {late(k,'cooperation_rate')*100:7.2f}% "
              f"{'evet' if ok else 'HAYIR':>7} {ta:+10.2f} "
              f"{out_share(a,.5)*100:9.1f}/{out_share(k,.5)*100:.1f}%")
    return verdict("I (ayrisma VE tabandan cikma)", both, n) and precondition


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description="Faz 10 raporu")
    ap.add_argument("what", choices=("saldiri", "eseyli"))
    ap.add_argument("--runs", default="runs")
    ap.add_argument("--prefix", default=None)
    ap.add_argument("--seeds", type=int, nargs="+", default=SEEDS)
    args = ap.parse_args(argv)
    runs = Runs(args.runs, args.prefix or {"saldiri": "f10a", "eseyli": "f10"}[args.what])
    res = (attack_report if args.what == "saldiri" else mating_report)(runs, args.seeds)
    print("\nOZET: " + "  ".join(f"{k}={'GECTI' if v else '-'}" for k, v in res.items()
                                 if k != "mandal"))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
