"""Učitavanje dostavljenih snimaka: fdm.wav, scenario.json, ground_truth.csv, microphones.wav.

Struktura foldera jednog snimka opisana je u ``data/README.md``. Vremena u
``ground_truth.csv`` mjere se od prvog odmjerka korisnog dijela snimka, pa se i
signali ovdje vraćaju od tog odmjerka (početni chirp i tišina se preskaču).
"""

from __future__ import annotations

import csv
import json
import warnings
from dataclasses import dataclass, field
from pathlib import Path

import numpy as np
from scipy.io import wavfile

from .fdm import ParametriFDM


@dataclass(frozen=True)
class Grupa:
    """Aktivna grupa od četiri mikrofona u mreži (snimak 07_mesh_drone)."""

    prvi_odmjerak: int  # od početka korisnog dijela
    id: int
    mikrofoni_id: tuple[int, int, int, int]
    mikrofoni: np.ndarray  # (4, 2), redom za kanale 0, 1, 2, 3


@dataclass(frozen=True)
class Scenario:
    """Sadržaj datoteke scenario.json."""

    ime: str
    fs: float
    pomak_korisnog: int  # payload_offset_samples
    trajanje_s: float
    c: float
    fdm: ParametriFDM
    mikrofoni: np.ndarray | None = None  # (4, 2), ne postoji za mrežu
    snr_db: float | None = None
    poznata_kasnjenja: np.ndarray | None = None  # samo kalibracija, u odmjercima
    mreza: np.ndarray | None = None  # (25, 2), samo mreža
    grupe: tuple[Grupa, ...] = field(default_factory=tuple)

    def grupa_za(self, odmjerak: int) -> Grupa:
        """Aktivna grupa za dati odmjerak (računajući od početka korisnog dijela)."""
        if not self.grupe:
            raise ValueError("scenario nema raspored grupa (nije mreža mikrofona)")
        aktivna = self.grupe[0]
        for g in self.grupe:
            if g.prvi_odmjerak <= odmjerak:
                aktivna = g
        return aktivna


def ucitaj_scenario(putanja: str | Path) -> Scenario:
    """Čita scenario.json (putanja do fajla ili do foldera snimka)."""
    putanja = Path(putanja)
    if putanja.is_dir():
        putanja = putanja / "scenario.json"
    d = json.loads(putanja.read_text(encoding="utf-8"))

    f = d["fdm"]
    fdm = ParametriFDM(
        fs=float(d["sample_rate_hz"]),
        fc=float(f["carrier_hz"]),
        a=float(f["baseband_gain"]),
        b=float(f["carrier_gain"]),
        mu=float(f["modulation_index"]),
    )
    grupe = tuple(
        Grupa(
            prvi_odmjerak=int(g["first_sample"]),
            id=int(g["group_id"]),
            mikrofoni_id=tuple(int(i) for i in g["microphone_ids"]),
            mikrofoni=np.asarray(g["microphones_m"], dtype=float),
        )
        for g in d.get("group_schedule", [])
    )

    def niz(kljuc):
        return np.asarray(d[kljuc], dtype=float) if kljuc in d else None

    return Scenario(
        ime=d["name"],
        fs=float(d["sample_rate_hz"]),
        pomak_korisnog=int(d["payload_offset_samples"]),
        trajanje_s=float(d["duration_s"]),
        c=float(d["speed_of_sound_mps"]),
        fdm=fdm,
        mikrofoni=niz("microphones_m"),
        snr_db=float(d["snr_db"]) if "snr_db" in d else None,
        poznata_kasnjenja=niz("known_delays_samples"),
        mreza=niz("mesh_microphones_m"),
        grupe=grupe,
    )


def _ucitaj_wav(putanja: Path) -> tuple[float, np.ndarray]:
    """WAV u float64: int16 se skalira na [-1, 1), float ostaje kakav jeste."""
    with warnings.catch_warnings():
        # dostavljeni snimci imaju dodatni (LIST) blok koji scipy preskače uz upozorenje
        warnings.simplefilter("ignore", wavfile.WavFileWarning)
        fs, x = wavfile.read(putanja)
    if x.dtype == np.int16:
        x = x.astype(np.float64) / 32768.0
    elif x.dtype == np.int32:
        x = x.astype(np.float64) / 2147483648.0
    else:
        x = x.astype(np.float64)
    return float(fs), x


def ucitaj_fdm(
    folder: str | Path, scenario: Scenario | None = None
) -> tuple[np.ndarray, np.ndarray]:
    """Lijevi i desni kanal korisnog dijela snimka fdm.wav (bez početnog chirp-a i tišine)."""
    folder = Path(folder)
    scenario = scenario or ucitaj_scenario(folder)
    fs, x = _ucitaj_wav(folder / "fdm.wav")
    if fs != scenario.fs:
        raise ValueError(f"fdm.wav ima fs = {fs}, a scenario {scenario.fs}")
    if x.ndim != 2 or x.shape[1] != 2:
        raise ValueError("fdm.wav mora biti stereo")
    korisno = x[scenario.pomak_korisnog :]
    return korisno[:, 0].copy(), korisno[:, 1].copy()


def ucitaj_mikrofone(folder: str | Path) -> np.ndarray:
    """Četiri razdvojena mikrofona iz microphones.wav, oblika (N, 4); samo za kalibraciju."""
    _, x = _ucitaj_wav(Path(folder) / "microphones.wav")
    return x


def ucitaj_tacne_polozaje(folder: str | Path) -> dict[str, np.ndarray]:
    """ground_truth.csv kao rječnik kolona. Služi ISKLJUČIVO za provjeru rezultata."""
    with open(Path(folder) / "ground_truth.csv", newline="", encoding="utf-8") as f:
        redovi = list(csv.DictReader(f))
    if not redovi:
        raise ValueError("ground_truth.csv je prazan")
    kolone = {k: np.array([float(r[k]) for r in redovi]) for k in redovi[0]}
    kolone["receive_sample"] = kolone["receive_sample"].astype(int)
    if "group_id" in kolone:
        kolone["group_id"] = kolone["group_id"].astype(int)
    return kolone
