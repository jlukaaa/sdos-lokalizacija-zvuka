# Način rada na projektu

## Grane

| Grana | Namjena |
|---|---|
| `main` | samo provjerene, predate verzije; mijenja se isključivo kroz PR iz `dev` |
| `dev` | podrazumijevana grana; ovdje se spaja sav završen rad |
| `feature/<broj>-<opis>` | nova funkcionalnost, npr. `feature/3-demodulacija` |
| `fix/<broj>-<opis>` | ispravka greške |
| `docs/<broj>-<opis>` | dokumentacija i izvještaj |

Obje zaštićene grane (`main`, `dev`) zahtijevaju pull request i prolazak CI provjera.

## Tok rada

1. Za svaki zadatak postoji **Issue** (šablon *Zadatak* ili *Greška*), sa labelama i milestone-om.
2. Grana se pravi iz `dev` i u imenu nosi broj issue-a.
3. Commit-ovi su mali i opisni (vidi ispod).
4. **Pull request** u `dev` popunjava šablon i zatvara issue (`Closes #3`).
5. PR se spaja tek kada CI prođe.
6. Na kraju svakog milestone-a `dev` se preko PR-a spaja u `main` i dodaje se oznaka verzije.

## Poruke commit-ova

Format po [Conventional Commits](https://www.conventionalcommits.org/):

```
<tip>(<oblast>): <kratak opis u imperativu>
```

| Tip | Kada |
|---|---|
| `feat` | nova funkcionalnost |
| `fix` | ispravka greške |
| `test` | testovi |
| `perf` | optimizacija brzine ili memorije |
| `refactor` | izmjena koda bez promjene ponašanja |
| `docs` | dokumentacija, izvještaj |
| `ci` | GitHub Actions, automatizacija |
| `chore` | ostalo (konfiguracija, zavisnosti) |

Oblasti: `python`, `dsp`, `analiza`, `alati`, `izvjestaj`, `repo`.

Primjeri:

```
feat(python): kvadraturna demodulacija mikrofona 1 i 3
test(dsp): provjera kašnjenja FIR filtra
perf(dsp): decimacija prije korelacije (8x manje operacija)
```

## Potpis commit-ova (Signed-off-by)

Svaki commit se pravi sa `-s`, čime se na kraj poruke dodaje red
`Signed-off-by: Ime Prezime <email>` (Developer Certificate of Origin):

```bash
git commit -s -m "feat(python): ..."
```

Workflow **DCO** odbija pull request u kojem neki commit nema taj red. Zaboravljen potpis
na posljednjem commit-u: `git commit --amend -s --no-edit`; na više commit-ova u grani:
`git rebase --signoff dev`, pa `git push --force-with-lease`.

## Prije pull request-a

```bash
ruff check . && ruff format --check .
pytest
make -C dsp test
```
