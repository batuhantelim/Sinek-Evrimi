#!/usr/bin/env python3
"""BIREYSEL IZ — secilmis sinekler adim adim ne yapiyor + enerji denetimi.

Ortalamalar iki buyuk artefakti gizledi: paylasimin yoktan enerji uretmesi
(Faz 4.5) ve saldiri motorunun ilklendirilmemis bellekten okunmasi (Faz 10).
Ikisi de tek bir ajanin tek bir adiminda bakilinca gorunur. Bu arac:

  iz_<adim>.png    raster: satir = sinek, sutun = adim, renk = o adimdaki eylem
                   (altindaki ince serit = enerjisi)
  olaylar.txt      zaman damgali olay kaydi, isimli sineklerle
  iz.csv           ham kayit (sinek x adim)
  ekran + denetim.txt   pencereler arasi zaman butcesi ve DENETIM

DENETIM penceredeki BUTUN ajanlara bakar (yalnizca secilenlere degil):
  1. aciklanamayan kazanc: enerji degisimi bilinen kalemlerin toplamini asiyor mu
  2. transfer: alinan toplam, verilen toplami asiyor mu
  3. motor sinirlari: turn -1..1, digerleri 0..1
  4. saldiri basina hasar ilan edilen tavani asiyor mu

Arac simulasyonu yalnizca OKUR: izlenen kosumun `state_hash`'i izlenmeyenle
aynidir (test zorlar).

    python tools/agent_trace.py --config experiments/faz10_eseyli.yaml \\
        --windows 500 6000 --length 300 --agents 24 --name eseyli
"""

from __future__ import annotations

import argparse
import csv
import os
import sys

import numpy as np

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)

from sinek.agent import M  # noqa: E402
from sinek.config import load_config  # noqa: E402
from sinek.font3x5 import draw_text  # noqa: E402
from sinek.names import ascii_name, lineage_name  # noqa: E402
from sinek.persistence import load_population  # noqa: E402
from sinek.pngwrite import write_png  # noqa: E402
from sinek.simulation import Simulation  # noqa: E402

#: Eylemler ONCELIK sirasinda: bir adimda birden cok sey olabilir, raster
#: nadir olani gosterir.
ACTIONS = [
    ("dogurdu", (255, 255, 255)),
    ("saldirdi", (235, 80, 70)),
    ("paylasti", (90, 220, 130)),
    ("yedi", (240, 190, 70)),
    ("yurudu", (80, 130, 200)),
    ("durdu", (70, 76, 92)),
]
COLOR = dict(ACTIONS)
EPS = 1e-6


def full_name(a) -> str:
    return f"{lineage_name(a.genome.surname, a.genome.surname2)}-{a.id}"


def _snap(a) -> tuple:
    return (a.energy, a.food_eaten, a.distance, a.given, a.received, a.shares_made,
            a.attacks_made, a.stolen, a.damage_taken, a.damage_dealt, a.children,
            a.crowding_paid, a.predator_hits)


class Tracer:
    """Bir pencere boyunca secilen ajanlari izler, hepsini denetler."""

    def __init__(self, sim: Simulation, n_agents: int):
        self.sim = sim
        # Secim sonuca bakmaz: yasayanlar arasindan id sirasinda esit aralikli.
        alive = sim.agents
        idx = np.unique(np.linspace(0, len(alive) - 1, min(n_agents, len(alive))).astype(int))
        self.chosen = [alive[i] for i in idx] if alive else []
        self.start = sim.step_index
        self.rows: list[dict] = []
        self.events: list[str] = []
        self.audit = {"ajan_adim": 0, "aciklanamayan_kazanc": 0.0, "kazancli_kayit": 0,
                      "alinan_eksi_verilen": 0.0, "motor_tasmasi": 0,
                      "en_buyuk_motor": 0.0, "saldiri": 0, "tavani_asan_hasar": 0,
                      "en_buyuk_hasar": 0.0}
        cfg = sim.cfg
        self._share_cost = float(cfg.rules.share.overhead)
        self._attack_cost = float(cfg.rules.attack.cost)
        self._attack_cap = float(cfg.rules.attack.damage)
        self._birth_cost = float(cfg.agents.reproduction.cost)
        self._pred_damage = float(cfg.get("rules.predator.damage", 0.0))

    # ------------------------------------------------------------------
    def step(self) -> None:
        sim = self.sim
        agents = list(sim.agents)
        before = [_snap(a) for a in agents]
        sim.step()
        # Ayni adimda dogan yavrunun enerjisi ebeveynden cikmistir.
        born: dict[int, float] = {}
        for c in sim.agents[::-1]:
            if c.birth_step != sim.step_index:
                break
            born[c.parent_id] = born.get(c.parent_id, 0.0) + c.energy
        delta = {a.id: tuple(x - y for x, y in zip(_snap(a), old))
                 for a, old in zip(agents, before)}
        self._check(agents, delta, born)
        for a in self.chosen:
            if a.id in delta:
                self._record(a, delta[a.id], born)

    def _check(self, agents, delta, born) -> None:
        phys, world, au = self.sim.physics, self.sim.world, self.audit
        for a in agents:
            (de, food, dist, given, recv, shares, attacks, stolen,
             hurt, dealt, _kids, crowd, bites) = delta[a.id]
            known = (
                food * phys.energy_per_unit + recv + stolen - given
                - self._share_cost * shares - self._attack_cost * attacks - hurt
                - phys.move_cost * dist * dist - phys.metabolism - crowd
                - max(0.0, float(world.hazard_damage_at(a.x, a.y)))
                - self._pred_damage * bites
            )
            if a.id in born:
                known -= born[a.id] + self._birth_cost
            # Eksi artik normaldir (enerji tavanini asan kisim bosa gider);
            # ARTI artik, hicbir kalemin aciklamadigi enerjidir.
            extra = de - known
            au["ajan_adim"] += 1
            if extra > EPS:
                au["aciklanamayan_kazanc"] += extra
                au["kazancli_kayit"] += 1
            au["alinan_eksi_verilen"] += recv - given
            m = np.asarray(a.last_motors, dtype=np.float64)
            low = np.zeros(m.size)
            low[M["turn"]] = -1.0
            au["motor_tasmasi"] += bool(np.any(m > 1.0 + EPS) or np.any(m < low - EPS))
            au["en_buyuk_motor"] = max(au["en_buyuk_motor"], float(np.abs(m).max()))
            if attacks:
                au["saldiri"] += attacks
                au["tavani_asan_hasar"] += dealt > self._attack_cap + EPS
                au["en_buyuk_hasar"] = max(au["en_buyuk_hasar"], dealt)

    def _record(self, a, d, born) -> None:
        (_de, food, dist, given, recv, shares, attacks, _st, hurt, dealt, _k, _c, _b) = d
        step, who = self.sim.step_index, full_name(a)
        other = a.nearest
        if a.id in born:
            act = "dogurdu"
        elif attacks:
            act = "saldirdi"
        elif shares:
            act = "paylasti"
        elif food > EPS:
            act = "yedi"
        elif dist > 0.1 * self.sim.physics.max_speed:
            act = "yurudu"
        else:
            act = "durdu"
        r = self.sim._kin_r(a.genome, other.genome) if other is not None else ""
        self.rows.append({
            "adim": step, "id": a.id, "ad": who, "eylem": act, "x": round(a.x, 2),
            "y": round(a.y, 2), "enerji": round(a.energy, 3), "yenen": round(food, 4),
            "verilen": round(given, 3), "alinan": round(recv, 3),
            "yenen_hasar": round(hurt, 3), "komsu": other.id if other else "",
            "komsu_r": round(r, 3) if r != "" else "",
        })
        log = lambda text: self.events.append(f"{step:6d}  {who:<16s} {text}")  # noqa: E731
        target = f"{full_name(other)} (r={r:.2f})" if other is not None else ""
        if attacks:
            log(f"saldirdi    -> {target}  hasar {dealt:.1f}")
        if shares:
            log(f"paylasti    -> {target}  {given:.1f} enerji")
        if a.id in born:
            log(f"dogurdu     yavruya {born[a.id]:.1f} enerji")
        if recv > EPS:
            log(f"enerji aldi {recv:.1f}")
        if hurt > EPS:
            log(f"saldiriya ugradi  -{hurt:.1f}")
        if not a.alive:
            log(f"OLDU ({a.death_cause}), yas {a.age}")

    # ------------------------------------------------------------------
    def budget(self) -> dict[str, float]:
        n = max(1, len(self.rows))
        return {k: sum(r["eylem"] == k for r in self.rows) / n for k, _ in ACTIONS}

    def png(self, path: str, title: str, length: int) -> None:
        cw, lane, left, top = max(1, 900 // max(1, length)), 16, 110, 34
        rows = max(1, len(self.chosen))
        img = np.zeros((top + rows * lane + 34, left + cw * length + 12, 3), dtype=np.uint8)
        img[:] = (14, 16, 22)
        draw_text(img, ascii_name(title), 8, 8, (205, 214, 230), scale=2)
        line = {a.id: i for i, a in enumerate(self.chosen)}
        e_max = self.sim.physics.energy_max
        for a in self.chosen:
            y = top + line[a.id] * lane
            draw_text(img, ascii_name(full_name(a)), 8, y + 4, (150, 160, 180))
            img[y + 1:y + lane - 2, left:left + cw * length] = (22, 25, 33)
        for r in self.rows:
            y, x = top + line[r["id"]] * lane, left + (r["adim"] - self.start - 1) * cw
            img[y + 1:y + 10, x:x + cw] = COLOR[r["eylem"]]
            t = min(1.0, max(0.0, r["enerji"] / e_max))
            img[y + 11:y + 14, x:x + cw] = (int(40 + 215 * t), int(40 + 150 * t), 60)
        y = top + rows * lane + 6
        for f in range(0, 5):
            x = left + int(cw * length * f / 4)
            draw_text(img, str(self.start + length * f // 4), min(x, img.shape[1] - 24), y,
                      (120, 130, 150))
        x = left
        for name, col in ACTIONS:
            img[y + 14:y + 20, x:x + 10] = col
            x = draw_text(img, name, x + 14, y + 14, (170, 180, 200)) + 14
        write_png(path, img)


def audit_text(au: dict) -> list[str]:
    bad = lambda flag: "  <-- !!" if flag else "  tamam"  # noqa: E731
    return [
        f"  denetlenen ajan-adim      : {au['ajan_adim']}",
        f"  aciklanamayan kazanc      : {au['aciklanamayan_kazanc']:.4f} "
        f"({au['kazancli_kayit']} kayit)" + bad(au["kazancli_kayit"]),
        f"  alinan - verilen          : {au['alinan_eksi_verilen']:+.3f}"
        + bad(au["alinan_eksi_verilen"] > EPS),
        f"  sinirini asan motor       : {au['motor_tasmasi']} "
        f"(en buyuk |motor| {au['en_buyuk_motor']:.2f})" + bad(au["motor_tasmasi"]),
        f"  tavani asan saldiri       : {au['tavani_asan_hasar']}/{au['saldiri']} "
        f"(en buyuk hasar {au['en_buyuk_hasar']:.1f})" + bad(au["tavani_asan_hasar"]),
    ]


def trace(sim: Simulation, starts: list[int], length: int, n_agents: int) -> list[Tracer]:
    out = []
    for start in sorted(starts):
        while sim.step_index < start and sim.agents:
            sim.step()
        if not sim.agents:
            print(f"  !! koloni {sim.step_index}. adimda tukendi")
            break
        t = Tracer(sim, n_agents)
        for _ in range(length):
            if sim.agents:
                t.step()
        out.append(t)
    return out


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description="bireysel iz + enerji denetimi")
    ap.add_argument("--config", default="config.yaml")
    ap.add_argument("--set", dest="extra", action="append", default=[])
    ap.add_argument("--seed", type=int, default=42)
    ap.add_argument("--windows", type=int, nargs="+", default=[500, 4000],
                    help="pencerelerin basladigi adimlar (ilk ve son kiyaslanir)")
    ap.add_argument("--length", type=int, default=300)
    ap.add_argument("--agents", type=int, default=24)
    ap.add_argument("--name", default="iz")
    ap.add_argument("--out", default=os.path.join(ROOT, "runs"))
    args = ap.parse_args(argv)
    w = sorted(args.windows)
    if any(b < a + args.length for a, b in zip(w, w[1:])):
        ap.error("pencereler ust uste biniyor")

    cfg = load_config(args.config, ["viz.mode=none", "metrics.enabled=false",
                                    *args.extra, f"seed={args.seed}"])
    path = cfg.get("run.load_genomes", None)
    genomes = load_population(path, cfg)[0] if path else None
    traces = trace(Simulation(cfg, initial_genomes=genomes), w, args.length, args.agents)
    if not traces:
        return 1

    out = os.path.join(args.out, f"iz_{args.name}")
    os.makedirs(out, exist_ok=True)
    lines = [f"BIREYSEL IZ — {args.name}, seed {args.seed}, pencere {args.length} adim", ""]
    lines.append("  zaman butcesi  " + "".join(f"{'adim ' + str(t.start):>14s}" for t in traces))
    budgets = [t.budget() for t in traces]
    for k, _ in ACTIONS:
        lines.append(f"  {k:14s} " + "".join(f"{b[k] * 100:13.1f}%" for b in budgets))
    for t in traces:
        lines += ["", f"DENETIM — adim {t.start}..{t.sim.step_index if t is traces[-1] else t.start + args.length}"]
        lines += audit_text(t.audit)
        t.png(os.path.join(out, f"iz_{t.start}.png"),
              f"{args.name}  adim {t.start}  seed {args.seed}", args.length)
    text = "\n".join(lines)
    print(text)
    with open(os.path.join(out, "denetim.txt"), "w", encoding="utf-8") as fh:
        fh.write(text + "\n")
    with open(os.path.join(out, "olaylar.txt"), "w", encoding="utf-8") as fh:
        fh.write("\n".join(e for t in traces for e in t.events) + "\n")
    with open(os.path.join(out, "iz.csv"), "w", newline="", encoding="utf-8") as fh:
        rows = [r for t in traces for r in t.rows]
        wr = csv.DictWriter(fh, fieldnames=list(rows[0]))
        wr.writeheader()
        wr.writerows(rows)
    print(f"\n  cikti: {out}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
