"""Registres de grilles : lecture stricte, validation du contenu, écriture atomique.

Introduit par la PR de fiabilité du 18/12/2026. Ce module ne touche ni à la méthode de tirage ni aux règles
de mise : il ne fait que protéger les fichiers registre (un par jeu) et le budget annuel commun de 520 €.

Principes
- Un registre illisible (en-tête modifié, ligne tronquée, grille hors bornes, identifiant invalide) lève
  RegistreInvalide. Le fichier n'est alors jamais réécrit ni corrigé.
- Un registre ABSENT n'est pas un registre invalide : il vaut « aucune grille » (premier run, tests, rejeu).
- Quand un registre est invalide, le budget commun n'est plus vérifiable : le run ne dépense rien de nouveau,
  mais restitue les grilles déjà figées pour ce tirage (voir `figees_valides`).
- L'écriture passe par un fichier temporaire puis os.replace : jamais de registre à moitié écrit.
"""
import csv
import os
from datetime import date


class RegistreInvalide(Exception):
    """Registre illisible ou incohérent. Le fichier n'est alors jamais réécrit."""


def _entiers(txt, nom, k, borne, ligne):
    """'a-b-c' -> tuple d'entiers : k valeurs distinctes entre 1 et `borne`."""
    try:
        vals = tuple(int(x) for x in str(txt).split("-"))
    except ValueError:
        raise RegistreInvalide(f"ligne {ligne} : {nom} illisible ({txt!r})")
    if len(vals) != k or len(set(vals)) != k or any(not 1 <= v <= borne for v in vals):
        raise RegistreInvalide(f"ligne {ligne} : {nom} invalide ({txt!r} : {k} valeurs distinctes de 1 à {borne} attendues)")
    return vals


def valider_ligne(r, spec, ligne):
    """Contrôle le contenu d'une ligne de registre selon la fiche du jeu (qsc_games.GameSpec).
       Lève RegistreInvalide au premier défaut ; renvoie (numéros, bonus) sinon."""
    try:
        date.fromisoformat(r.get("draw_date") or "")
    except ValueError:
        raise RegistreInvalide(f"ligne {ligne} : date de tirage invalide ({r.get('draw_date')!r})")
    try:
        ident = int(r.get("grid"))
    except (TypeError, ValueError):
        raise RegistreInvalide(f"ligne {ligne} : identifiant de grille invalide ({r.get('grid')!r})")
    if ident < 1:
        raise RegistreInvalide(f"ligne {ligne} : identifiant de grille invalide ({ident})")
    nums = _entiers(r.get("nums"), "numéros", spec.k_pick, spec.n_pool, ligne)
    if spec.bonus == "etoiles":
        bonus = _entiers(r.get("stars"), "étoiles", 2, spec.bonus_pool, ligne)
    else:
        bonus = _entiers(r.get("chance"), "numéro Chance", 1, spec.bonus_pool, ligne)
    return nums, bonus


def lire_registre(path, champs, spec, requis=("draw_date", "grid", "nums")):
    """Lecture stricte. Absent = []. Sinon : en-tête exact (aucune colonne inconnue ni manquante parmi les
       colonnes requises), aucune ligne incomplète ou trop longue, contenu de chaque ligne valide.
       Les colonnes optionnelles absentes (registres des versions antérieures) sont complétées par ''."""
    if not os.path.exists(path):
        return []
    with open(path, newline="", encoding="utf-8-sig") as f:
        rd = csv.DictReader(f, delimiter=";")
        presents = rd.fieldnames or []
        inconnus = [c for c in presents if c not in champs]
        manquants = [c for c in requis if c not in presents]
        if inconnus or manquants:
            raise RegistreInvalide(f"en-tête du registre modifié (inconnues : {inconnus}, manquantes : {manquants})")
        rows = []
        for i, r in enumerate(rd, start=2):
            if None in r or any(v is None for v in r.values()):
                raise RegistreInvalide(f"ligne {i} du registre incomplète ou trop longue")
            valider_ligne(r, spec, i)
            rows.append(r)
    for r in rows:
        for k in champs:
            r.setdefault(k, "")
    return rows


def figees_valides(path, champs, spec, draw_iso):
    """Mode dégradé : grilles déjà inscrites pour CE tirage, lues de façon tolérante, celles dont le contenu
       est valide seulement, et seulement si l'en-tête du fichier est intact. Ne sert qu'à restituer des grilles figées quand le budget n'est plus vérifiable ;
       n'autorise aucune dépense nouvelle et n'écrit rien."""
    out = []
    try:
        with open(path, newline="", encoding="utf-8-sig") as f:
            rd = csv.DictReader(f, delimiter=";")
            presents = rd.fieldnames or []
            # en-tête modifié : on ne sait plus ce que veulent dire les colonnes, rien n'est restitué
            if any(c not in champs for c in presents) or any(c not in presents for c in ("draw_date", "grid", "nums")):
                return []
            for i, r in enumerate(rd, start=2):
                try:
                    if None in r or any(v is None for v in r.values()):
                        continue
                    if r.get("draw_date") != draw_iso:
                        continue
                    valider_ligne(r, spec, i)
                except (RegistreInvalide, AttributeError):
                    continue
                for k in champs:
                    r.setdefault(k, "")
                out.append(r)
    except (OSError, csv.Error, UnicodeDecodeError):
        return []
    ids = [int(r["grid"]) for r in out]
    if len(ids) != len(set(ids)):          # identifiants en double : on ne restitue rien d'ambigu
        return []
    return sorted(out, key=lambda r: int(r["grid"]))


def ecrire_atomique(path, champs, rows):
    """Écriture atomique : fichier temporaire dans le même dossier, puis os.replace."""
    tmp = path + ".tmp"
    with open(tmp, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=champs, delimiter=";", lineterminator="\n", extrasaction="ignore")
        w.writeheader()
        for r in rows:
            w.writerow(r)
        f.flush()
        os.fsync(f.fileno())
    os.replace(tmp, path)


def depense_registre_strict(path, champs, annee, prix, requis=("draw_date", "grid")):
    """Dépense de l'année du registre de l'AUTRE jeu (une grille inscrite = une grille jouée), lecture stricte.
       Absent = 0 €. Pour le budget seuls comptent l'en-tête, la date de tirage et l'identifiant de grille :
       le contenu des numéros n'est contrôlé que par le jeu propriétaire du registre (lire_registre).
       Registre invalide : lève RegistreInvalide, le budget commun devient invérifiable."""
    if not os.path.exists(path):
        return 0.0
    n = 0
    with open(path, newline="", encoding="utf-8-sig") as f:
        rd = csv.DictReader(f, delimiter=";")
        presents = rd.fieldnames or []
        inconnus = [c for c in presents if c not in champs]
        manquants = [c for c in requis if c not in presents]
        if inconnus or manquants:
            raise RegistreInvalide(f"en-tête du registre modifié (inconnues : {inconnus}, manquantes : {manquants})")
        for i, r in enumerate(rd, start=2):
            if None in r or any(v is None for v in r.values()):
                raise RegistreInvalide(f"ligne {i} du registre incomplète ou trop longue")
            try:
                date.fromisoformat(r.get("draw_date") or "")
            except ValueError:
                raise RegistreInvalide(f"ligne {i} : date de tirage invalide ({r.get('draw_date')!r})")
            try:
                ok = int(r.get("grid")) >= 1
            except (TypeError, ValueError):
                ok = False
            if not ok:
                raise RegistreInvalide(f"ligne {i} : identifiant de grille invalide ({r.get('grid')!r})")
            if r["draw_date"][:4] == str(annee):
                n += 1
    return prix * n
