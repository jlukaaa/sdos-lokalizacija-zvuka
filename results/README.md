# Rezultati

Izlaz sistema za svaki snimak u formatu koji traži projektni zadatak:

```
receive_sample,x,y,pouzdano
```

- `receive_sample` – redni broj odmjerka (48 kHz) na koji se procjena odnosi,
- `x`, `y` – procijenjeni položaj izvora u metrima,
- `pouzdano` – 1 ako je procjena pouzdana, inače 0.

Privremeni rezultati se ne commit-uju. U `results/konacni/` se čuvaju samo rezultati
iz kojih su dobijeni grafici u izvještaju.
