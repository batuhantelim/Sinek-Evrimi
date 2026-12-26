"""Bireysel iz araci: OKUR ama dokunmaz, ve bilinen iki artefakti yakalar."""

import os
import sys
import tempfile
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)

from sinek.config import load_config
from sinek.names import ascii_name, lineage_name
from sinek.simulation import Simulation
from tools.agent_trace import ACTIONS, EPS, Tracer, main

QUIET = ["viz.mode=none", "metrics.enabled=false", "seed=3"]


def traced(path, steps, *sets):
    sim = Simulation(load_config(os.path.join(ROOT, "experiments", path),
                                 overrides=QUIET + list(sets)))
    t = Tracer(sim, 12)
    for _ in range(steps):
        t.step()
    return sim, t


class TestNames(unittest.TestCase):
    def test_unique_and_deterministic(self):
        names = [lineage_name(i) for i in range(2000)]
        self.assertEqual(len(set(names)), 2000)
        self.assertEqual(names, [lineage_name(i) for i in range(2000)])
        self.assertIn("×", lineage_name(1, 2))
        self.assertTrue(all(ascii_name(n).isascii() for n in names))

    def test_simulation_never_reads_names(self):
        for f in ("simulation.py", "agent.py", "genome.py", "metrics.py"):
            with open(os.path.join(ROOT, "sinek", f), encoding="utf-8") as fh:
                self.assertNotIn("lineage_name", fh.read(), f)


class TestTracer(unittest.TestCase):
    def test_tracing_does_not_change_the_world(self):
        sim, _ = traced("faz10_eseyli.yaml", 150)
        plain = Simulation(load_config(
            os.path.join(ROOT, "experiments", "faz10_eseyli.yaml"), overrides=QUIET))
        plain.run(150)
        self.assertEqual(sim.state_hash(), plain.state_hash())

    def test_clean_ground_passes_the_audit(self):
        _, t = traced("faz10_eseyli.yaml", 150)
        self.assertGreater(t.audit["ajan_adim"], 5000)
        self.assertGreater(t.audit["saldiri"], 0)
        self.assertEqual(t.audit["kazancli_kayit"], 0)
        self.assertLessEqual(t.audit["alinan_eksi_verilen"], EPS)
        self.assertEqual(t.audit["motor_tasmasi"], 0)
        self.assertEqual(t.audit["tavani_asan_hasar"], 0)
        self.assertAlmostEqual(sum(t.budget().values()), 1.0, places=9)
        self.assertLessEqual({r["eylem"] for r in t.rows}, {k for k, _ in ACTIONS})

    def test_audit_catches_the_energy_pump(self):
        """Faz 4.5 artefakti: `need_mode: energy` alicıya fazladan enerji verir."""
        _, t = traced("faz4_avci.yaml", 120)
        self.assertGreater(t.audit["alinan_eksi_verilen"], 100.0)

    def test_audit_catches_the_unwritten_motor(self):
        """Faz 10 artefakti: eski saldiri okunusu 0..1 sinirini ve tavani asar."""
        _, t = traced("faz8_yogunluk.yaml", 120)
        self.assertGreater(t.audit["motor_tasmasi"], 0)
        self.assertGreater(t.audit["tavani_asan_hasar"], 0)

    def test_audit_catches_free_energy(self):
        sim, t = traced("faz10_eseyli.yaml", 5)
        real = sim._apply_crowding_cost

        def leak():
            real()
            sim.agents[0].energy += 0.5

        sim._apply_crowding_cost = leak
        sim.agents[0].energy = 50.0
        t.step()
        self.assertAlmostEqual(t.audit["aciklanamayan_kazanc"], 0.5, places=6)

    def test_cli_writes_everything(self):
        with tempfile.TemporaryDirectory() as d:
            self.assertEqual(main([
                "--config", os.path.join(ROOT, "experiments", "faz10_eseyli.yaml"),
                "--windows", "10", "40", "--length", "20", "--agents", "5",
                "--name", "t", "--out", d]), 0)
            files = set(os.listdir(os.path.join(d, "iz_t")))
        self.assertEqual(files, {"iz_10.png", "iz_40.png", "olaylar.txt", "iz.csv", "denetim.txt"})


if __name__ == "__main__":
    unittest.main()
