#!/usr/bin/env python3
"""YERINDE NEDENSEL SONDA — karar gercekten akrabalik kanalindan mi geliyor?

`kin_probe` beyne RASTGELE sensorler verir; sinek o bolgelerde hic yasamiyor
olabilir. `shuffle_surnames` kontrolu ise etiketi BAGLAMDAN da koparir: "yabanci
hep yama kenarinda bulunur" gibi bir etki, hicbir sey okunmadan asil kolda
ayrimcilik gibi gorunur, kontrolde gorunmez.

Burada koloni gercekten yasar. Komsusu olan her sinegin son 8 adimdaki GERCEK
sensorleri ve ic durumu alinir, karar uc kez yeniden oynatilir: oldugu gibi,
akrabalik +1, akrabalik -1. Simulasyonun kendisi degismez.

  sensor etkisi = P(eylem | kin=-1) - P(eylem | kin=+1)          ayni baglam
  baglam etkisi = kanal SABITKEN gercek yabanci yanindakiler - akraba yanindakiler

Olcut K1: docs/faz10/olcut_saldiri.md (EK).

    python tools/insitu_probe.py --config experiments/faz8_yogunluk.yaml \\
        --set brain.attack_readout=bounded runs/a/population.npz ...
"""

from __future__ import annotations

import argparse
import os
import sys

import numpy as np

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)

from sinek.agent import M, S  # noqa: E402
from sinek.config import load_config  # noqa: E402
from sinek.persistence import load_population  # noqa: E402
from sinek.simulation import Simulation  # noqa: E402

WINDOW = 8        # leak 0.5: 8 adim sonra eski ic durumun payi 1/256


def colony(path: str, config: str, extra: list[str], seed: int) -> Simulation:
    """Kayitli koloniyi KENDI akrabalik yapisiyla yeniden canlandirir."""
    base = ["viz.mode=none", "metrics.enabled=false", f"seed={seed}", *extra]
    genomes, _ = load_population(path, load_config(config, base))
    cfg = load_config(config, [*base, f"agents.initial_count={len(genomes)}"])
    sim = Simulation(cfg, initial_genomes=genomes)
    # Kurucular yeniden adlandirilir (dogrusu o); burada ise soylar gerekli.
    for a, g in zip(sim.agents, genomes):
        a.genome.surname, a.genome.surname2 = g.surname, g.surname2
        a.crowd_label = g.label()
        if sim.marker_on and g.markers.size:
            a.genome.set_markers(g.markers)
    top = max(max(g.surname, int(g.markers.max(initial=0))) for g in genomes)
    sim._next_surname = max(sim._next_surname, top + 1)
    return sim


def record(sim: Simulation) -> dict[int, tuple]:
    """Bir pencere boyunca her beynin gordugu sensorleri kaydeder."""
    log = {}
    for a in sim.agents:
        rows: list[np.ndarray] = []
        log[a.id] = (a, a.brain.state.copy(), rows)
        real = a.brain.act

        def spy(sensors, rng, real=real, rows=rows):
            rows.append(sensors.copy())
            return real(sensors, rng)

        a.brain.act = spy
    for _ in range(WINDOW):
        sim.step()
    for a, _state, _rows in log.values():
        del a.brain.act       # sinif metoduna geri don
    return log


def replay(a, state, rows, kin: float | None, rng) -> np.ndarray:
    keep = a.brain.state.copy()
    a.brain.state[:] = state
    for row in rows:
        s = row.copy()
        if kin is not None and s[S["near_agent"]] > 0.0:
            s[S["kin"]] = kin
        out = a.brain.act(s, rng)
    a.brain.state[:] = keep
    return out


def probe(sim: Simulation, burn: int, samples: int, every: int) -> dict[str, np.ndarray]:
    """Her satir bir (sinek, an): gercek akrabalik + uc kosulda iki eylem."""
    th_s = float(sim.cfg.rules.share.threshold)
    th_a = float(sim.cfg.rules.attack.threshold)

    def decide(m) -> tuple[bool, bool]:       # `_apply_social_rules` ile ayni sira
        ms, ma = float(m[M["share"]]) - th_s, float(m[M["attack"]]) - th_a
        attack = ma > ms and ma >= 0.0
        return attack, (not attack and ms >= 0.0)

    rng = np.random.default_rng(0)            # yalnizca `turn` gurultusunu besler
    sim.run(burn)
    out: list[list[float]] = []
    for _ in range(samples):
        sim.run(max(0, every - WINDOW))
        for a, state, rows in record(sim).values():
            other = a.nearest
            if not a.alive or other is None or len(rows) < WINDOW:
                continue
            kin = sim._kin_r(a.genome, other.genome) >= sim.kin_out_threshold
            cells = [decide(replay(a, state, rows, k, rng)) for k in (None, 1.0, -1.0)]
            out.append([kin, *(x for c in cells for x in c)])
    d = np.array(out, dtype=float).reshape(-1, 7)
    names = ("kin", "atk", "shr", "atk_kin", "shr_kin", "atk_non", "shr_non")
    return {n: d[:, i] for i, n in enumerate(names)}


def effects(d: dict[str, np.ndarray], act: str) -> dict[str, float]:
    k, n = d["kin"] > 0, d["kin"] == 0
    if not k.any() or not n.any():
        return {"toplam": float("nan"), "sensor": float("nan"), "baglam": float("nan")}
    fixed = 0.5 * (d[act + "_kin"] + d[act + "_non"])
    return {
        "toplam": float(d[act][n].mean() - d[act][k].mean()),
        "sensor": float((d[act + "_non"] - d[act + "_kin"]).mean()),
        "baglam": float(fixed[n].mean() - fixed[k].mean()),
    }


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description="yerinde nedensel sonda")
    ap.add_argument("populations", nargs="+")
    ap.add_argument("--config", default="config.yaml")
    ap.add_argument("--set", dest="extra", action="append", default=[])
    ap.add_argument("--seed", type=int, default=42)
    ap.add_argument("--burn", type=int, default=300)
    ap.add_argument("--samples", type=int, default=10)
    ap.add_argument("--every", type=int, default=40)
    args = ap.parse_args(argv)
    print("  puan (yabanci - akraba); toplam = gercek kararlar, sensor = yalnizca kanal cevrildi")
    print(f"  {'kayit':28s} {'n':>6} {'yabanci':>8} | {'SALDIR top':>10} {'sensor':>8} "
          f"{'baglam':>8} | {'PAYLAS top':>10} {'sensor':>8} {'baglam':>8}")
    for path in args.populations:
        d = probe(colony(path, args.config, args.extra, args.seed),
                  args.burn, args.samples, args.every)
        name = os.path.basename(os.path.dirname(path)) or path
        if not d["kin"].size:
            print(f"  {name:28s} koloni tukendi")
            continue
        a, s = effects(d, "atk"), effects(d, "shr")
        print(f"  {name:28s} {d['kin'].size:6d} {(d['kin'] == 0).mean()*100:7.1f}% | "
              + " | ".join(f"{e['toplam']*100:+10.2f} {e['sensor']*100:+8.2f} {e['baglam']*100:+8.2f}"
                           for e in (a, s)), flush=True)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
