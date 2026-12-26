"""Yerinde sonda: gercek karari birebir yeniden uretir, koloniyi degistirmez,
ve bilinen bir devrede sensor etkisini baglamdan ayirir."""

import os
import sys
import tempfile
import unittest

import numpy as np

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)

from sinek.agent import M, N_MOTORS, S
from sinek.config import load_config
from sinek.simulation import Simulation
from sinek.persistence import save_population
from tools.insitu_probe import colony, effects, probe, record, replay

CFG = os.path.join(ROOT, "experiments", "faz10_eseyli.yaml")
QUIET = ["viz.mode=none", "metrics.enabled=false", "seed=3"]


def make(*sets):
    return Simulation(load_config(CFG, overrides=QUIET + list(sets)))


class TestInsituProbe(unittest.TestCase):
    def test_replay_reproduces_the_real_decision(self):
        sim = make()
        sim.run(60)
        rng = np.random.default_rng(0)
        checked = 0
        for a, state, rows in record(sim).values():
            if not a.alive or len(rows) < 8:
                continue
            m = replay(a, state, rows, None, rng)
            for k in ("share", "attack"):
                self.assertEqual(m[M[k]], a.last_motors[M[k]])
            checked += 1
        self.assertGreater(checked, 50)

    def test_probing_does_not_change_the_colony(self):
        a, b = make(), make()
        probe(a, 40, 2, 20)
        b.run(80)
        self.assertEqual(a.state_hash(), b.state_hash())

    def test_colony_keeps_its_own_lineages(self):
        """Kayittan canlanan koloni kendi soylarini tasir (yeniden adlandirilmaz)."""
        for cfg in ("faz8_yogunluk.yaml", "faz10_eseyli.yaml"):
            path = os.path.join(ROOT, "experiments", cfg)
            sim = Simulation(load_config(path, overrides=QUIET))
            sim.run(80)
            with tempfile.TemporaryDirectory() as d:
                f = save_population(os.path.join(d, "p.npz"), sim)
                twin = colony(f, path, [], 1)
            key = lambda s: sorted((a.genome.surname, a.genome.markers.tobytes(),  # noqa: E731
                                    a.crowd_label) for a in s.agents)
            self.assertEqual(key(twin), key(sim))
            self.assertGreater(twin._next_surname, max(a.genome.surname for a in sim.agents))

    def _wired(self, channel, weight):
        """Butun beyinler: saldiri istegi YALNIZCA `channel`'dan gelir."""
        sim = make("evolution.enabled=false", "rules.mating.enabled=false",
                   "rules.kinship.marker_mutation=0.0", "rules.kinship.radius=8.0",
                   "rules.attack.damage=0.0", "rules.attack.cost=0.0")
        for i, a in enumerate(sim.agents):      # iki soy: ikisi de karsilasilir
            a.genome.set_markers(np.full(32, i % 2, dtype=np.int64))
            b = a.brain
            for w in (b.W_ih, b.W_hh, b.b_h, b.W_ho, b.b_o):
                w[...] = 0.0
            b.W_ih[0, S[channel]] = weight
            b.W_ho[M["attack"], 0] = 5.0
            b.b_o[:N_MOTORS] = -3.0
            b.b_o[M["attack"]] = 0.0
            b.b_o[M["eat"]] = 3.0
        return effects(probe(sim, 0, 3, 10), "atk")

    def test_a_kin_reader_is_all_sensor(self):
        e = self._wired("kin", -3.0)
        self.assertGreater(e["sensor"], 0.9)
        self.assertLess(abs(e["baglam"]), 0.1)

    def test_a_context_reader_is_never_sensor(self):
        self.assertEqual(self._wired("energy", 3.0)["sensor"], 0.0)


if __name__ == "__main__":
    unittest.main()
