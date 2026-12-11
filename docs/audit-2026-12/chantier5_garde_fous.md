# Chantier 5 : garde-fous de fiabilité

Statut des chiffres : MESURÉ = rejoué par `tests/test_garde_fous.py` (29 tests, aucune connexion réseau).
Source des constats : rapport « ingénieur fiabilité » (30 pannes simulées).
Rejeu : `python3 tests/test_garde_fous.py`.

## Constat
Sur 30 pannes simulées, six laissaient le moteur sans résultat ou avec une donnée fausse figée :
- date décalée acceptée sans alerte (#5) ;
- jackpot ×10 plausible (170 pour 17) accepté et figé dans le registre (#8) ;
- cellule illisible du fichier des gagnants : plantage, aucun livrable (#14) ;
- ligne de registre tronquée : plantage et écriture non atomique (#22) ;
- en-tête de registre renommé : 72 gains effacés en silence (#23) ;
- table R7 absente : repli silencieux sur le proxy UK, environ un quart de l'avantage anti-partage perdu (#12, #13) ;
- tolérance flottante absente sur le nombre de grilles EuroMillions (#28).

## Ce que le code change (aucun changement de méthode)
- `update_master.py` : chaque tirage reçu est validé (jour de tirage, numéros, étoiles) ; un tirage invalide est mis de côté et tracé dans `api_meta.json`, les autres sont conservés. Une réponse d'API qui n'est pas une liste passe par le repli FDJ.
- `popularite.py`, `qsc_euromillions.py` : lecture tolérante ligne par ligne, lignes ignorées signalées en alerte.
- `run_qsc.py` : registre lu strictement (colonne renommée ou ligne tronquée : refus, aucune réécriture, run sans grille avec motif explicite), écriture atomique ; R7 non estimable : reprise de la dernière table saine avec alerte (proxy UK seulement s'il n'y en a pas) ; jackpot fdj.fr refusé s'il est incohérent avec le tirage précédent ; jackpot précédent utilisé comme borne basse quand l'API est muette sur un report ; jackpot fourni non fini ou hors [0 ; 250] ignoré avec alerte.
- `n_grids` : tolérance 1e-9, comme le Loto.

## Impact sur la sortie du moteur
Aucun sur données saines : golden 4/4 inchangé, EuroMillions 158/158, Loto 119/119. Règle de mise, budget, méthode : inchangés.

## Non implémenté, à décider
Côté Loto (#11), garde sur l'heure d'horloge (#18), script CI append-only du registre (#24), empreinte hachant PRIZES (#26, changerait latest.json et le golden), constantes de prix dans `qsc_games` (#27), actes dans CLAUDE.md (#29).

## Changements de workflow : texte seulement (rien n'est modifié dans `.github`)
1. Push avec reprise : `for i in 1 2 3; do git pull --rebase -X theirs --quiet && git push -q && break; git rebase --abort 2>/dev/null; sleep $((i*5)); done`
2. Ne pas sauter le commit quand la checklist sort en code 4 : `python3 run_qsc.py ... || [ $? -eq 4 ]`
3. Garde « propre » : `propre = (... and L.get("popularite", {}).get("estimee"))`
4. Prompt cloud : remplacer « restituer les fails et arrêter » par « restituer les grilles avec l'alerte de la checklist ».
