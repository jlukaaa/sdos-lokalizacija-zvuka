# Podaci

Snimci iz projektnog zadatka **ne commit-uju se** u repo (pravilo u `.gitignore`).
Raspakuj dostavljeni folder `audio` ovako:

```
data/audio/
├── 01_calibration/            fdm.wav, microphones.wav, scenario.json, ground_truth.csv
├── 02_stationary_broadband/
├── 03_stationary_drone/
├── 04_moving_broadband/
├── 05_moving_drone/
├── 06_moving_drone_noise/
├── 07_mesh_drone/
└── start_marker.wav
```

`ground_truth.csv` služi **isključivo za provjeru** rezultata i ne koristi se kao ulaz u algoritam.

Porijeklo zvuka drona: *Drone noises from AVQ dataset: isolated single-channel noise-only
recordings* (L. Wang, R. Sanchez-Matilla, A. Cavallaro), doi:10.5281/zenodo.4553667, CC BY 4.0.
Snimak je obrađen, a prostiranje zvuka, položaji mikrofona i kretanje izvora su simulirani.
