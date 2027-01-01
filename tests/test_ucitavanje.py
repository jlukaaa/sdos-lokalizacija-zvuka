"""Testovi učitavanja na sintetičkom folderu (pravi snimci nisu u repou)."""

import json

import numpy as np
import pytest
from scipy.io import wavfile

from lokalizacija.ucitavanje import (
    ucitaj_fdm,
    ucitaj_mikrofone,
    ucitaj_scenario,
    ucitaj_tacne_polozaje,
)

FDM = {
    "carrier_hz": 10000,
    "bandwidth_hz": 2500,
    "baseband_gain": 0.35,
    "carrier_gain": 0.25,
    "modulation_index": 0.6,
}
MIKROFONI = [[0.0, 0.0], [3.0, 0.0], [3.0, 3.0], [0.0, 3.0]]


def napravi_snimak(folder, pomak=100, n=1000, dodatno=None):
    folder.mkdir(parents=True, exist_ok=True)
    scenario = {
        "name": "proba",
        "sample_rate_hz": 48000,
        "payload_offset_samples": pomak,
        "duration_s": n / 48000,
        "speed_of_sound_mps": 343.0,
        "fdm": FDM,
        "snr_db": 35,
        "microphones_m": MIKROFONI,
    }
    scenario.update(dodatno or {})
    (folder / "scenario.json").write_text(json.dumps(scenario), encoding="utf-8")
    # lijevi kanal: rastuci brojac, desni: negativan, da se vidi redoslijed i pomak
    lijevi = np.arange(pomak + n, dtype=np.int16)
    wavfile.write(folder / "fdm.wav", 48000, np.stack([lijevi, -lijevi], axis=1))
    return folder


def test_scenario_se_ucitava(tmp_path):
    s = ucitaj_scenario(napravi_snimak(tmp_path / "s"))
    assert s.fs == 48000 and s.pomak_korisnog == 100 and s.c == 343.0
    assert s.fdm.fc == 10000 and s.fdm.a == 0.35 and s.fdm.b == 0.25 and s.fdm.mu == 0.6
    assert s.mikrofoni.shape == (4, 2)
    assert s.poznata_kasnjenja is None and s.mreza is None and s.grupe == ()


def test_korisni_dio_pocinje_poslije_pomaka(tmp_path):
    lijevi, desni = ucitaj_fdm(napravi_snimak(tmp_path / "s", pomak=100, n=1000))
    assert lijevi.size == desni.size == 1000
    assert lijevi[0] == pytest.approx(100 / 32768)  # prvi odmjerak korisnog dijela
    assert desni[0] == pytest.approx(-100 / 32768)


def test_kalibracija_ima_poznata_kasnjenja(tmp_path):
    folder = napravi_snimak(
        tmp_path / "k", dodatno={"known_delays_samples": [0.0, 13.5, -8.25, 25.75]}
    )
    assert np.allclose(ucitaj_scenario(folder).poznata_kasnjenja, [0, 13.5, -8.25, 25.75])
    wavfile.write(folder / "microphones.wav", 48000, np.zeros((50, 4), dtype=np.float32))
    assert ucitaj_mikrofone(folder).shape == (50, 4)


def test_raspored_grupa_u_mrezi(tmp_path):
    grupe = [
        {"first_sample": 0, "group_id": 0, "microphone_ids": [0, 1, 6, 5],
         "microphones_m": MIKROFONI},
        {"first_sample": 641024, "group_id": 1, "microphone_ids": [1, 2, 7, 6],
         "microphones_m": [[3.0, 0.0], [6.0, 0.0], [6.0, 3.0], [3.0, 3.0]]},
    ]  # fmt: skip
    s = ucitaj_scenario(napravi_snimak(tmp_path / "m", dodatno={"group_schedule": grupe}))
    assert s.grupa_za(0).id == 0
    assert s.grupa_za(641023).id == 0
    assert s.grupa_za(641024).id == 1
    assert s.grupa_za(641024).mikrofoni[0].tolist() == [3.0, 0.0]


def test_grupa_bez_mreze_javlja_gresku(tmp_path):
    with pytest.raises(ValueError):
        ucitaj_scenario(napravi_snimak(tmp_path / "s")).grupa_za(0)


def test_tacni_polozaji(tmp_path):
    folder = napravi_snimak(tmp_path / "s")
    (folder / "ground_truth.csv").write_text(
        "receive_sample,emission_time_s,x_m,y_m\n0,-0.0067,1.12,2.03\n1024,0.0145,1.12,2.03\n",
        encoding="utf-8",
    )
    t = ucitaj_tacne_polozaje(folder)
    assert t["receive_sample"].tolist() == [0, 1024]
    assert t["x_m"].tolist() == [1.12, 1.12]


def test_mono_fdm_se_odbija(tmp_path):
    folder = napravi_snimak(tmp_path / "s")
    wavfile.write(folder / "fdm.wav", 48000, np.zeros(1100, dtype=np.int16))
    with pytest.raises(ValueError):
        ucitaj_fdm(folder)
