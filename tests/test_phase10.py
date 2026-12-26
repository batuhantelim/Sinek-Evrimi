"""Faz 10 testleri: saldiri motoru duzeltmesi + eseyli ureme.

En onemlileri: `test_every_motor_is_written` (Faz 3b-9 boyunca saldiri motoru
bellekten okunuyordu; ayni sinif hata bir daha sessizce giremesin),
`test_asexual_markers_equal_surnames` (yeni akrabalik olcusu eski fazlarla ayni
seyi soyluyor) ve `test_mating_leaves_the_energy_ledger_alone`.
"""

import inspect
import os
import re
import sys
import tempfile
import unittest

import numpy as np

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)

from sinek.agent import M, N_MOTORS, N_SENSORS
from sinek.brains import make_brain, registered_brains
from sinek.brains.rnn import TinyRNN
from sinek.config import load_config
from sinek.genome import founder_genome
from sinek.lineage import marker_ratio
from sinek.metrics import lineage_stats, marker_stats
from sinek.persistence import load_population, save_population
from sinek.simulation import Simulation

QUIET = ["viz.mode=none", "metrics.enabled=false"]
SEXUAL = os.path.join(ROOT, "experiments", "faz10_eseyli.yaml")
CHOICE = os.path.join(ROOT, "experiments", "faz10_essecim.yaml")


def make(path=SEXUAL, steps=0, seed=5, *sets):
    sim = Simulation(load_config(path, overrides=QUIET + [f"seed={seed}", *sets]))
    if steps:
        sim.run(steps)
    return sim


def body(sim):
    return [(a.id, a.x, a.y, a.energy) for a in sim.agents]


class TestAttackMotor(unittest.TestCase):
    def test_every_motor_is_written(self):
        """Bellek onceden KIRLETILIR: yazilmayan bir motor cop degeri gosterir."""
        for name in registered_brains():
            cfg = load_config(overrides=[f"brain.type={name}"])
            rng = np.random.default_rng(0)
            brain = make_brain(cfg, founder_genome(cfg, rng))
            real = np.empty

            def dirty(*a, **k):
                out = real(*a, **k)
                out[...] = 777.0
                return out

            np.empty = dirty
            try:
                motors = brain.act(np.ones(N_SENSORS, dtype=np.float32), rng)
            finally:
                np.empty = real
            self.assertEqual(motors.shape, (N_MOTORS,))
            self.assertTrue(np.all(np.abs(motors) <= 1.0), f"{name}: {motors}")

    def test_bounded_is_default_and_raw_is_the_old_readout(self):
        self.assertEqual(load_config().get("brain.attack_readout"), "bounded")
        s = np.ones(N_SENSORS, dtype=np.float32)
        for mode in ("bounded", "raw"):
            cfg = load_config(overrides=[f"brain.attack_readout={mode}"])
            g = founder_genome(cfg, np.random.default_rng(1))
            g.weights = g.weights * 5
            b = make_brain(cfg, g)
            out = b.act(s, np.random.default_rng(0))[M["attack"]]
            drive = (b.W_ho @ b.state)[M["attack"]]
            if mode == "raw":
                self.assertEqual(out, drive)
            else:
                self.assertAlmostEqual(
                    float(out), 0.5 * (np.tanh(drive + b.b_o[M["attack"]]) + 1), places=5)

    def test_unknown_readout_is_loud(self):
        with self.assertRaises(ValueError):
            Simulation(load_config(overrides=QUIET + ["brain.attack_readout=yok"]))

    def test_old_experiments_pin_the_old_readout(self):
        """Saldirisi acik butun Faz 3b-9 dosyalari `raw`; Faz 10 `bounded`."""
        folder = os.path.join(ROOT, "experiments")
        for f in sorted(os.listdir(folder)):
            if not f.endswith(".yaml"):
                continue
            cfg = load_config(os.path.join(folder, f))
            if not cfg.get("rules.attack.enabled"):
                continue
            want = "bounded" if f.startswith("faz10") else "raw"
            self.assertEqual(cfg.get("brain.attack_readout"), want, f)

    def test_damage_respects_the_declared_cap(self):
        sim = make(steps=300)
        st = sim.stats_total
        self.assertGreater(st["attack_events"], 0)
        self.assertLessEqual(st["attack_damage"] / st["attack_events"],
                             sim.cfg.rules.attack.damage)


class TestRecombination(unittest.TestCase):
    def setUp(self):
        self.cfg = load_config(SEXUAL, overrides=["evolution.enabled=false"])
        self.rng = np.random.default_rng(3)
        self.a = founder_genome(self.cfg, self.rng)
        self.b = founder_genome(self.cfg, self.rng)
        self.b.params = {k: v + 9 for k, v in self.b.params.items()}
        self.a.set_markers(np.zeros(32, np.int64))
        self.b.set_markers(np.ones(32, np.int64))
        self.groups = TinyRNN.linkage_groups(self.cfg)

    def test_groups_cover_the_genome(self):
        self.assertEqual(self.groups.size, TinyRNN.genome_size(self.cfg))
        h = TinyRNN.hidden_size(self.cfg)
        sizes = np.bincount(self.groups)
        self.assertTrue(np.all(sizes[:h] == N_SENSORS + h + 1 + N_MOTORS))
        self.assertTrue(np.all(sizes[h:] == 1))

    def test_each_neuron_comes_whole_from_one_parent(self):
        g = self.a.child_with(self.b, self.cfg, self.rng, self.groups)
        for k in range(self.groups.max() + 1):
            m = self.groups == k
            self.assertTrue(np.array_equal(g.weights[m], self.a.weights[m])
                            or np.array_equal(g.weights[m], self.b.weights[m]))
        for n, v in g.params.items():
            self.assertIn(v, (self.a.params[n], self.b.params[n]))

    def test_parents_contribute_equally_on_average(self):
        w = m = 0.0
        for _ in range(400):
            g = self.a.child_with(self.b, self.cfg, self.rng, self.groups)
            w += np.mean(g.weights == self.b.weights)
            m += g.markers.mean()
        self.assertAlmostEqual(w / 400, 0.5, delta=0.03)
        self.assertAlmostEqual(m / 400, 0.5, delta=0.03)

    def test_parents_are_untouched(self):
        before = self.a.weights.copy(), self.a.markers.copy(), dict(self.a.params)
        self.a.child_with(self.b, self.cfg, self.rng, self.groups)
        self.assertTrue(np.array_equal(before[0], self.a.weights))
        self.assertTrue(np.array_equal(before[1], self.a.markers))
        self.assertEqual(before[2], self.a.params)

    def test_relatedness_follows_mendel(self):
        """Haploid iki ebeveyn: ebeveyn-yavru ~0.5, tam kardes ~0.5, yari ~0.25."""
        c = founder_genome(self.cfg, self.rng)
        c.set_markers(np.full(32, 2, np.int64))
        kid = lambda p, q: p.child_with(q, self.cfg, self.rng, self.groups).markers
        r = np.mean([(marker_ratio(self.a.markers, kid(self.a, self.b)),
                      marker_ratio(kid(self.a, self.b), kid(self.a, self.b)),
                      marker_ratio(kid(self.a, self.b), kid(self.a, c)))
                     for _ in range(400)], axis=0)
        for got, want in zip(r, (0.5, 0.5, 0.25)):
            self.assertAlmostEqual(got, want, delta=0.03)


class TestMarkersMatchTheOldKinship(unittest.TestCase):
    ASEXUAL = ("rules.mating.enabled=false", "rules.kinship.marker_mutation=0.0")

    def test_asexual_markers_equal_surnames(self):
        """Yogunluk gideri disinda isaret modu eski ikili modla ayni evrimi verir."""
        off = "rules.crowding.enabled=false"
        a = make(SEXUAL, 250, 5, *self.ASEXUAL, off)
        b = make(SEXUAL, 250, 5, *self.ASEXUAL, off, "rules.kinship.kin_mode=binary")
        self.assertEqual(body(a), body(b))
        self.assertAlmostEqual(marker_stats(a.agents)["marker_effective"],
                               lineage_stats(a.agents)["lineage_effective"], places=2)

    def test_crowding_cost_is_the_exact_neighbour_sum(self):
        """Kaba kuvvetle kiyas. (Faz 8'in kova tabanli sayimi, adim icinde
        hareket eden tek tuk komsuyu kacirir; burada kacirilmaz.)"""
        sim = make(steps=150)
        before = {a.id: a.energy for a in sim.agents}
        sim.stats_step["crowding_drain"] = 0.0
        sim._apply_crowding_cost()
        total = 0.0
        for a in sim.agents:
            want = 0.0
            for o in sim.agents:
                dx, dy = sim.world.delta(a.x, a.y, o.x, o.y)
                if o is not a and dx * dx + dy * dy <= sim.crowding_radius ** 2:
                    want += marker_ratio(a.genome.markers, o.genome.markers)
            self.assertAlmostEqual(before[a.id] - a.energy, sim.crowding_cost * want, places=9)
            total += sim.crowding_cost * want
        self.assertGreater(total, 0.0)
        self.assertAlmostEqual(sim.stats_step["crowding_drain"], total, places=6)


class TestMating(unittest.TestCase):
    def test_off_by_default(self):
        self.assertFalse(load_config().get("rules.mating.enabled"))
        self.assertNotIn("mate_kin", load_config().genome.params.to_dict())

    def test_deterministic_and_actually_different(self):
        a, b = make(steps=400), make(steps=400)
        self.assertEqual(a.state_hash(), b.state_hash())
        c = make(SEXUAL, 400, 5, "rules.mating.recombine=false")
        self.assertNotEqual(a.state_hash(), c.state_hash())

    def test_every_birth_has_two_parents(self):
        st = make(steps=500).stats_total
        self.assertGreater(st["mate_births"], 20)
        self.assertEqual(st["mate_births"], st["births"])

    def test_mating_leaves_the_energy_ledger_alone(self):
        """Dogum basina kayip iki kolda da tam olarak `reproduction.cost`."""
        for sets in ((), ("rules.mating.recombine=false",), ("rules.mating.enabled=false",)):
            sim = make(SEXUAL, 200, 5, *sets)
            for a in sim.agents:
                a.energy, a.age = 140.0, 100
            before = sum(a.energy for a in sim.agents)
            n = len(sim.agents)
            sim._reproduce()
            born = len(sim.agents) - n
            self.assertGreater(born, 0)
            self.assertAlmostEqual(before - sum(a.energy for a in sim.agents),
                                   born * float(sim.cfg.agents.reproduction.cost), places=6)

    def test_waiting_without_a_mate_costs_nothing(self):
        sim = make()
        lone = sim.agents[0]
        sim.agents = [lone]
        lone.energy, lone.age = 150.0, 100
        sim.hash.build(sim.agents)
        sim._reproduce()
        self.assertEqual((lone.energy, len(sim.agents)), (150.0, 1))
        self.assertEqual(sim.stats_step["mate_blocked"], 1)

    def test_zero_weights_pick_the_nearest(self):
        near = make(CHOICE, 300, 5, "rules.mating.choice=nearest", "evolution.mutation_rate=0.0",
                    "evolution.founder_param_sigma=0.0")
        zero = make(CHOICE, 300, 5, "evolution.mutation_rate=0.0",
                    "evolution.founder_param_sigma=0.0")
        self.assertEqual(near.state_hash(), zero.state_hash())
        self.assertEqual(zero.stats_total["mate_not_nearest"], 0)

    def test_choice_policy_is_not_hardcoded(self):
        """Skorda genomdan gelmeyen bir tercih katsayisi olmamali."""
        src = inspect.getsource(Simulation._choose_mate).split('"""')[2]
        for w in ("mate_kin", "mate_energy", "mate_dist"):
            self.assertIn(f'p.get("{w}", 0.0)', src)
        nums = set(re.findall(r"(?<![\w.])\d+\.\d+", src))
        self.assertLessEqual(nums, {"0.0", "1.0", "2.0"})   # yalnizca 2r-1 olcegi

    def test_mating_is_not_rewarded(self):
        weights = load_config(CHOICE).evolution.fitness.to_dict()
        self.assertFalse([k for k in weights if "mate" in k])

    def test_undefined_combinations_are_loud(self):
        for bad in ("evolution.mode=generational", "rules.mating.choice=yok",
                    "rules.hybrid.enabled=true", "rules.crowding.control=shuffled",
                    "rules.kinship.control=random_surname_at_birth"):
            with self.assertRaises(ValueError, msg=bad):
                make(SEXUAL, 0, 5, bad)


class TestShuffleControl(unittest.TestCase):
    def test_control_erases_information_not_inheritance(self):
        sim = make(SEXUAL, 200, 5, "rules.kinship.control=shuffle_surnames")
        tags = sorted(a.genome.tag.tobytes() for a in sim.agents if a.birth_step < sim.step_index)
        self.assertTrue(any(not np.array_equal(a.genome.tag, a.genome.markers)
                            for a in sim.agents))
        self.assertTrue(tags)
        kid = sim.agents[0].genome.copy()
        self.assertTrue(np.array_equal(kid.markers, sim.agents[0].genome.markers))
        self.assertTrue(np.array_equal(kid.tag, kid.markers))

    def test_threshold_is_analysis_only(self):
        """Esik degisince sayaclar degisir, dunya degismez."""
        a = make(SEXUAL, 250, 5)
        b = make(SEXUAL, 250, 5, "rules.kinship.out_threshold=0.75")
        self.assertEqual(a.state_hash(), b.state_hash())
        self.assertNotEqual(a.stats_total["opp_kin"], b.stats_total["opp_kin"])


class TestPersistence(unittest.TestCase):
    def test_markers_survive_save_and_load(self):
        sim = make(steps=200)
        with tempfile.TemporaryDirectory() as d:
            path = save_population(os.path.join(d, "p.npz"), sim)
            genomes, meta = load_population(path, sim.cfg)
        self.assertEqual(sorted(g.markers.tobytes() for g in genomes),
                         sorted(a.genome.markers.tobytes() for a in sim.agents))
        self.assertIsNone(meta["migrated"])

    def test_readout_mismatch_is_reported(self):
        path = os.path.join(ROOT, "docs", "faz8", "population_cok_soylu.npz")
        _g, meta = load_population(path, load_config(SEXUAL))
        self.assertEqual(meta["migrated"]["attack_readout"], ["raw", "bounded"])


class TestReportMatchesTheDeclaredCriteria(unittest.TestCase):
    def test_thresholds_come_from_the_files(self):
        from tools import mating_report as R
        def read(name):
            with open(os.path.join(ROOT, "docs", "faz10", name), encoding="utf-8") as fh:
                return fh.read()

        main, atk = read("olcut.md"), read("olcut_saldiri.md")
        self.assertIn("t < −2, **≥ 4/5 seed**", atk)
        self.assertIn("payı < %3", atk)
        self.assertIn("etkin soy ≥ 5.0", atk)
        self.assertIn("**≥ %5'i**", main)
        self.assertIn("**≥ %10**, **ve iç-grup payı da ≥ %10**", main)
        self.assertIn("**≥ 5.0**", main)
        self.assertIn("%50'si ve kişi başı toplama ≥ %70'i", main)
        self.assertIn("**3.96**", main)
        self.assertIn("(%2.4)", main)
        self.assertIn("(≥ 3/5 seed)", main)
        self.assertEqual(
            (R.T_MIN, R.PASS, R.SAMPLE_MIN, R.LINEAGE_MIN, R.MATE_OUT_MIN, R.SHARE_MIN,
             R.POP_MIN, R.FORAGE_MIN, R.SELECT_T, R.COOP_MIN, R.RATCHET_SEEDS),
            (2.0, 4, 0.03, 5.0, 0.05, 0.10, 0.50, 0.70, 3.96, 0.024, 3))
        self.assertIn("42 7 123 1 777", main)
        self.assertEqual(R.SEEDS, [42, 7, 123, 1, 777])

    def test_missing_runs_never_pass(self):
        import contextlib
        import io
        from tools.mating_report import Runs, attack_report, mating_report
        with tempfile.TemporaryDirectory() as d, contextlib.redirect_stdout(io.StringIO()):
            self.assertFalse(any(attack_report(Runs(d, "x"), [1, 2]).values()))
            self.assertFalse(any(mating_report(Runs(d, "x"), [1, 2]).values()))

    def test_marker_genome_correlation_tracks_descent(self):
        from tools.mating_report import marker_genome_corr
        with tempfile.TemporaryDirectory() as d:
            save_population(os.path.join(d, "population.npz"), make(steps=150))
            self.assertGreater(marker_genome_corr(d), 0.3)


if __name__ == "__main__":
    unittest.main()
