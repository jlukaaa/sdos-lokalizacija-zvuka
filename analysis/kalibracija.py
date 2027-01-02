"""Kalibracija na snimku 01_calibration.

Provjerava tri stvari koje traži projektni zadatak:
  1. raspored kanala: izdvojeni x0..x3 se poklapaju sa microphones.wav,
  2. vremensko poravnanje: pomak izdvojenog signala u odnosu na microphones.wav je 0,
  3. znak i tačnost kašnjenja: izmjerena kašnjenja prema mikrofonu 0 odgovaraju
     poznatim (13,5 / -8,25 / 25,75 odmjeraka pri 48 kHz).

Pokretanje (iz korijena repozitorija):
    python analysis/kalibracija.py --audio data/audio
"""

from __future__ import annotations

import argparse
import csv
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402

from lokalizacija.korelacija import procijeni_kasnjenje  # noqa: E402
from lokalizacija.razdvajanje import razdvoji_mikrofone  # noqa: E402
from lokalizacija.ucitavanje import ucitaj_fdm, ucitaj_mikrofone, ucitaj_scenario  # noqa: E402

MAKS_POMAK = 700  # veće od fizičke granice (594 odmjerka za dijagonalu 3 m)
IVICA = 4800  # 100 ms na početku i kraju se ne koristi (prelazni režim filtara)
PROZORI = (1024, 2048, 4096, 8192)


def poredjenje_sa_referencom(x: np.ndarray, ref: np.ndarray) -> list[dict]:
    """Greška, pojačanje i pomak svakog izdvojenog mikrofona u odnosu na microphones.wav."""
    n = min(len(x), len(ref))
    s = slice(IVICA, n - IVICA)
    redovi = []
    for i in range(4):
        e, r = x[s, i], ref[s, i]
        greska_db = 10 * np.log10(np.mean((e - r) ** 2) / np.mean(r**2))
        pojacanje = float(np.dot(e, r) / np.dot(r, r))
        pomak = procijeni_kasnjenje(e, r, 50)
        redovi.append({"mikrofon": i, "greska_db": greska_db, "pojacanje": pojacanje,
                       "pomak_odmjeraka": pomak})  # fmt: skip
    return redovi


def kasnjenja_po_prozorima(x: np.ndarray, duzina: int) -> np.ndarray:
    """Kašnjenja x1, x2, x3 prema x0 za uzastopne prozore date dužine, oblika (P, 3)."""
    pocetci = range(IVICA, len(x) - IVICA - duzina, duzina)
    return np.array(
        [[procijeni_kasnjenje(x[p : p + duzina, i], x[p : p + duzina, 0], MAKS_POMAK)
          for i in (1, 2, 3)] for p in pocetci]
    )  # fmt: skip


def main() -> None:
    arg = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    arg.add_argument("--audio", type=Path, default=Path("data/audio"))
    arg.add_argument("--izlaz", type=Path, default=Path("results/konacni"))
    args = arg.parse_args()

    folder = args.audio / "01_calibration"
    scenario = ucitaj_scenario(folder)
    lijevi, desni = ucitaj_fdm(folder, scenario)
    x = razdvoji_mikrofone(lijevi, desni, scenario.fdm)
    ref = ucitaj_mikrofone(folder)
    poznato = scenario.poznata_kasnjenja[1:]

    print("1) Izdvojeni mikrofoni u odnosu na microphones.wav")
    ref_redovi = poredjenje_sa_referencom(x, ref)
    for r in ref_redovi:
        print(f"   x{r['mikrofon']}: greška {r['greska_db']:6.1f} dB, pojačanje "
              f"{r['pojacanje']:.4f}, pomak {r['pomak_odmjeraka']:+.3f} odmjeraka")  # fmt: skip

    s = slice(IVICA, len(x) - IVICA)
    cijeli = np.array([procijeni_kasnjenje(x[s, i], x[s, 0], MAKS_POMAK) for i in (1, 2, 3)])
    print("\n2) Kašnjenja prema mikrofonu 0 [odmjerci], cijeli snimak")
    for i, (izm, poz) in enumerate(zip(cijeli, poznato, strict=True), start=1):
        print(f"   x{i}: izmjereno {izm:+8.3f}, poznato {poz:+7.2f}, greška {izm - poz:+.3f}")

    print("\n3) Kašnjenja po prozorima: srednja greška i standardna devijacija [odmjerci]")
    po_prozorima = []
    for d in PROZORI:
        k = kasnjenja_po_prozorima(x, d)
        g = k - poznato
        po_prozorima.append((d, g.mean(axis=0), g.std(axis=0), np.abs(g).max(axis=0)))
        print(
            f"   prozor {d:5d}: srednja {np.round(g.mean(axis=0), 3)}, "
            f"std {np.round(g.std(axis=0), 3)}, "
            f"najveća |greška| {np.round(np.abs(g).max(axis=0), 3)}"
        )

    args.izlaz.mkdir(parents=True, exist_ok=True)
    with open(args.izlaz / "kalibracija.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["mikrofon", "poznato", "izmjereno_cijeli", "greska_cijeli"]
                   + [f"std_prozor_{d}" for d in PROZORI])  # fmt: skip
        for i in range(3):
            w.writerow([i + 1, poznato[i], round(cijeli[i], 4), round(cijeli[i] - poznato[i], 4)]
                       + [round(p[2][i], 4) for p in po_prozorima])  # fmt: skip

    fig, osi = plt.subplots(2, 2, figsize=(10, 6), sharex=True)
    t0 = 2 * 48000
    t = np.arange(480) / 48
    for i, osa in enumerate(osi.flat):
        osa.plot(t, ref[t0 : t0 + 480, i], label="microphones.wav", lw=2.5, alpha=0.5)
        osa.plot(t, x[t0 : t0 + 480, i], "--", label="izdvojeno", lw=1.2)
        osa.set_title(f"mikrofon {i}")
        osa.grid(alpha=0.3)
    for osa in osi[1]:
        osa.set_xlabel("vrijeme od 2 s [ms]")
    osi[0, 0].legend(loc="upper right", fontsize=8)
    fig.suptitle("Izdvojeni mikrofoni i referenca (snimak 01_calibration)")
    fig.tight_layout()
    fig.savefig(args.izlaz / "kalibracija.png", dpi=150)
    print(f"\nSačuvano: {args.izlaz / 'kalibracija.csv'}, {args.izlaz / 'kalibracija.png'}")


if __name__ == "__main__":
    main()
