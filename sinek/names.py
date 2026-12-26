"""Soy adlari: numara yerine okunabilir, DETERMINISTIK ve benzersiz isim.

Yalnizca goruntuleme icindir; simulasyonun hicbir yeri adi okumaz. Adlar
bilerek insan adi degildir: bunlar 21 sensorlu bir agin tasiyicilari, bulgular
insanlar hakkinda bir iddia degil.
"""

from __future__ import annotations

_HEAD = ("Vız", "Zır", "Pır", "Kan", "Tır", "Mız", "Çıt", "Dız",
         "Fır", "Gız", "Hop", "Kır", "Lup", "Nok", "Şıp", "Tiz")
_TAIL = ("gan", "nık", "dak", "lak", "maç", "tık", "sin", "bır",
         "gır", "kan", "tor", "van", "zak", "pul", "rek", "süm")
_ASCII = str.maketrans("ıİçÇşŞğĞüÜöÖ×", "iIcCsSgGuUoOx")


def lineage_name(surname: int, surname2: int = -1) -> str:
    """16x16 taban ad; daha buyuk numaralar sira eki alir (`Vızgan3`)."""
    n = int(surname)
    # 17 ile 256 aralarinda asal: ardisik kurucular benzer ad almaz, esleme
    # yine birebir kalir.
    k, turn = (n % 256) * 17 % 256, n // 256
    name = _HEAD[k % 16] + _TAIL[k // 16] + (str(turn + 1) if turn else "")
    return f"{name}×{lineage_name(surname2)}" if surname2 >= 0 else name


def ascii_name(text: str) -> str:
    """Bitmap font Turkce harf tasimaz."""
    return text.translate(_ASCII)
