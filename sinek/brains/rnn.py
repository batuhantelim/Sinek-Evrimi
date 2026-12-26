"""Faz 2 beyni: kucuk, evrimlesebilir recurrent sinir agi.

Tum agirliklar `genome.weights`'ten gelir — kodda tek bir davranis katsayisi
yoktur. Ne yapacagini kimse soylemez; ne yapanin daha cok cocuk biraktigina
secilim karar verir.

    h_t = tanh(W_ih @ s + W_hh @ h_{t-1} + b_h)
    h_t = (1 - leak) * h_{t-1} + leak * h_t        (sizintili integratör)
    o   = W_ho @ h_t + b_o

Recurrent baglanti (W_hh) sinegin KISA SURELI BELLEGI: "az once yemek
kokusu daha guclu muydu?" gibi bir bilgi ancak boyle tutulabilir. Bu,
refleks beynin yapisal olarak yapamadigi seydir.
"""

from __future__ import annotations

import numpy as np

from ..agent import M, N_MOTORS, N_SENSORS
from .base import Brain, register

#: Saldiri motorunun okunus bicimi (`brain.attack_readout`). Bkz. docs/faz10/saldiri_motoru.md
ATTACK_READOUTS = ("bounded", "raw")


@register("rnn")
class TinyRNN(Brain):
    # Davranis tamamen agirliklarda; isimli parametrelerden yalnizca kesif
    # gurultusunun olcegi okunur. Geri kalanlar notr surukleme referansidir.
    uses_params = ("wander",)

    def __init__(self, genome, cfg):
        super().__init__(genome, cfg)
        h = self.hidden_size(cfg)
        need = self.genome_size(cfg)
        w = genome.weights
        if w.size != need:
            raise ValueError(
                f"genom agirlik sayisi uyusmuyor: {w.size} var, {need} gerekli "
                f"(brain.hidden={h}). Genom baska bir beyin icin uretilmis olabilir."
            )

        # Dilimler genomun uzerine GORUNUM (view) acar: kopya maliyeti yok.
        # Mutasyon her zaman yeni bir dizi baglar ve beyin cocuk genomundan
        # SONRA kurulur, dolayisiyla bayat gorunum olusmaz.
        i = 0
        self.W_ih = w[i : i + h * N_SENSORS].reshape(h, N_SENSORS); i += h * N_SENSORS
        self.W_hh = w[i : i + h * h].reshape(h, h); i += h * h
        self.b_h = w[i : i + h]; i += h
        self.W_ho = w[i : i + N_MOTORS * h].reshape(N_MOTORS, h); i += N_MOTORS * h
        self.b_o = w[i : i + N_MOTORS]

        self.leak = float(np.clip(cfg.get("brain.rnn_leak", 0.5), 0.0, 1.0))
        # Kesif gurultusu de evrimlesir: genomdaki 'wander' onu olcekler.
        self.noise = float(cfg.get("brain.noise", 0.15)) * float(genome.params.get("wander", 1.0))
        self.state = np.zeros(h, dtype=np.float32)
        readout = str(cfg.get("brain.attack_readout", "bounded"))
        if readout not in ATTACK_READOUTS:
            raise ValueError(
                f"bilinmeyen brain.attack_readout={readout!r} ({' | '.join(ATTACK_READOUTS)})"
            )
        self.attack_raw = readout == "raw"

    # ------------------------------------------------------------------
    @staticmethod
    def hidden_size(cfg) -> int:
        return max(1, int(cfg.get("brain.hidden", 12)))

    @staticmethod
    def genome_size(cfg) -> int:
        h = TinyRNN.hidden_size(cfg)
        return h * N_SENSORS + h * h + h + N_MOTORS * h + N_MOTORS

    @classmethod
    def linkage_groups(cls, cfg) -> np.ndarray:
        """Bir gizli noronun BUTUN baglantilari tek gruptur (+ cikis bias'lari).

        Agirlik agirlik karistirmak, iki ebeveynde calisan bir devrenin
        yarisini alip digerinin yarisina baglardi.
        """
        h = cls.hidden_size(cfg)
        unit = np.arange(h, dtype=np.int64)
        return np.concatenate([
            np.repeat(unit, N_SENSORS),            # W_ih satirlari
            np.repeat(unit, h),                    # W_hh satirlari
            unit,                                  # b_h
            np.tile(unit, N_MOTORS),               # W_ho sutunlari
            h + np.arange(N_MOTORS, dtype=np.int64),  # b_o
        ])

    def reset(self) -> None:
        self.state[:] = 0.0

    # ------------------------------------------------------------------
    def act(self, sensors: np.ndarray, rng: np.random.Generator) -> np.ndarray:
        pre = self.W_ih @ sensors + self.W_hh @ self.state + self.b_h
        self.state += self.leak * (np.tanh(pre) - self.state)
        drive = self.W_ho @ self.state
        out = drive + self.b_o

        # np.zeros, np.empty DEGIL. Yazilmayan bir motor sessizce BELLEKTEN
        # okunuyordu: `attack` Faz 3 adim 2 - Faz 9 boyunca hic atanmamisti ve
        # tesadufen az once birakilan ara vektoru (`W_ho @ h`) tasiyordu.
        motors = np.zeros(N_MOTORS, dtype=np.float32)
        turn = out[M["turn"]]
        if self.noise > 0.0:
            turn = turn + self.noise * float(rng.normal(0.0, 1.0))
        motors[M["turn"]] = np.tanh(turn)
        # thrust ve eat 0..1 araliginda olmali; tanh'i kaydirip olcekliyoruz
        motors[M["thrust"]] = 0.5 * (np.tanh(out[M["thrust"]]) + 1.0)
        motors[M["eat"]] = 0.5 * (np.tanh(out[M["eat"]]) + 1.0)
        motors[M["share"]] = 0.5 * (np.tanh(out[M["share"]]) + 1.0)  # Faz 3
        if self.attack_raw:
            # ESKI DAVRANIS, acikca: bias'siz ve SINIRSIZ. Yalnizca Faz 3b-9
            # sonuclarini birebir yeniden uretmek icin.
            motors[M["attack"]] = drive[M["attack"]]
        else:
            motors[M["attack"]] = 0.5 * (np.tanh(out[M["attack"]]) + 1.0)
        return motors
