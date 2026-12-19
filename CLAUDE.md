# CLAUDE.md - Projet QSC (EuroMillions et Loto)

Fichier à placer à la racine du dépôt chg637/qsc-euromillions (ou du clone de travail). Il fixe le cadre permanent. La mission d'audit en cours est dans BRIEF_audit_QSC.md.

## Ce qu'est le projet

Moteur personnel de sélection de grilles EuroMillions et Loto FDJ, exécuté par GitHub Actions les jours de tirage (EuroMillions mardi et vendredi, Loto lundi, mercredi et samedi) et restitué par une tâche Claude planifiée. Propriétaire unique : Charles. Le dépôt de production est chg637/qsc-euromillions. Le labo collaboratif est chg637/qsc-labo (privé, sans cron). Une copie intacte existe dans chg637/qsc-euromillions-backup.

## Principe de fond (non négociable)

Le tirage est uniforme et indépendant. Aucune méthode ne change la probabilité de gagner. Ne jamais écrire, suggérer ou coder quoi que ce soit qui prétende prédire un tirage ou améliorer cette probabilité. Les seuls leviers légitimes sont :

1. Moins de partage du jackpot (jouer des grilles que peu de joueurs jouent).
2. Perte attendue par euro misé (règle de mise, budget).
3. Fiabilité du pipeline (jamais de message d'erreur à la place d'un résultat).

Toute proposition doit se rattacher à l'un de ces trois leviers, sinon elle est hors périmètre.

## Règles de mise en vigueur (ne pas modifier sans demande explicite)

- Budget plafonné à 650 euros par an, tous jeux confondus (relevé de 520 € le 19/12/2026 par décision de Charles : 1 grille par tirage dans les deux jeux coûte 605,70 € sur 2027).
- EuroMillions : 1 grille à chaque tirage au minimum (décision de Charles du 15/12/2026, qui remplace le seuil de 100 M€ de la v4.6), 2 grilles à 100 M€, 3 à 150 M€, 4 à 200 M€.
- Loto : règle inchangée.
- Une demande ponctuelle de Charles (ex. 5 grilles pour un tirage exceptionnel) n'est pas un changement de régime.
- Grille tirée uniformément dans l'univers des grilles les moins jouées (table R7), sans modèles porteurs ni rotation.
- Le jackpot officiel est lu sur fdj.fr par le run.

## Méthode de travail

- Une branche et une PR par sujet. Jamais de commit direct sur main.
- Ne jamais fusionner une PR. Charles fusionne lui-même. Ne jamais modifier la protection de branche.
- Ne pas toucher aux tâches planifiées, aux crons GitHub Actions ni aux secrets. Si un changement de prompt de tâche est nécessaire, le fournir en texte dans la PR.
- La méthode et la sortie du moteur ne changent que dans une PR dédiée, annoncée comme telle. Un correctif de fiabilité ne change pas la méthode.
- Le test golden doit rester vert. S'il doit changer, expliquer pourquoi dans la PR.
- Toute affirmation chiffrée (biais, gain de partage, perte par euro) doit venir d'un script reproductible, graine fixée, commité dans le dépôt, avec la commande pour le rejouer.
- Ordre fixe quand on propose un changement : d'abord la recommandation et ce que ça change concrètement, ensuite seulement le code.
- Ne jamais présenter une action comme faite si elle ne l'est pas.

## Style

- Réponses et documents en français.
- Ton simple et direct, pas de remplissage, pas d'emoji sauf demande.
- Écrire "Tosa" jamais "TOSA" si le sujet sort du projet (ce n'est pas un sujet ici, mais la règle vaut partout).

## Fichiers clés (à confirmer en lisant le dépôt)

- qsc_core.py : socle commun aux deux jeux.
- qsc_euromillions.py : moteur EuroMillions.
- qsc.py : point d'entrée.
- update_master.py : mise à jour de l'historique des tirages (source principale, repli FDJ).
- loto/ : transposition Loto sur le même socle.
- Tests golden, archive des anciennes versions (v36 à v39), registre append-only des runs.
- PROMPT_tache_cloud_*.md : prompts des tâches planifiées (lecture seule pour l'audit).

## Données sensibles

Aucun identifiant FDJ, mot de passe, jeton ou donnée de compte dans le dépôt, les PR ou les commentaires. Si une donnée de l'historique FDJ en ligne est nécessaire, Charles la fournit lui-même.
