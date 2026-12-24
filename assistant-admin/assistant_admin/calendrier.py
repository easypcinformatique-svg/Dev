"""Generation du calendrier legal a partir d'un profil et d'une bibliotheque de regles."""
from __future__ import annotations

import json
from dataclasses import dataclass
from datetime import date, timedelta
from pathlib import Path

from .profile import Profil

RULES_PAR_DEFAUT = Path(__file__).resolve().parent.parent / "rules" / "obligations.json"
TRIMESTRES = [(3, 31), (6, 30), (9, 30), (12, 31)]


@dataclass(order=True)
class Echeance:
    date: date
    libelle: str
    domaine: str
    priorite: int
    a_confirmer: bool
    responsable: str
    sujet: str = ""  # ex. reference du salarie concerne


def _ajouter_mois(d: date, n: int) -> date:
    m = d.month - 1 + n
    annee, mois = d.year + m // 12, m % 12 + 1
    jour = min(d.day, [31, 29 if annee % 4 == 0 and (annee % 100 or annee % 400 == 0) else 28,
                       31, 30, 31, 30, 31, 31, 30, 31, 30, 31][mois - 1])
    return date(annee, mois, jour)


def _applicable(regle: dict, profil: Profil) -> bool:
    exige = set(regle.get("si", []))
    exclut = set(regle.get("sauf", []))
    # "si" : au moins un des tags doit etre present ; "sauf" : aucun ne doit l'etre
    return (not exige or bool(exige & profil.tags)) and not (exclut & profil.tags)


def _dates_regle(regle: dict, profil: Profil, debut: date, fin: date):
    """Retourne des tuples (date, sujet)."""
    t = regle["type"]
    if t == "annuelle":
        for annee in range(debut.year, fin.year + 1):
            try:
                yield date(annee, regle["mois"], regle["jour"]), ""
            except ValueError:
                continue
    elif t == "apres_cloture":
        mois, jour = profil.date_cloture
        for annee in range(debut.year - 1, fin.year + 1):
            try:
                base = date(annee, mois, jour)
            except ValueError:
                continue
            yield _ajouter_mois(base, regle.get("mois", 0)) + timedelta(days=regle.get("jours", 0)), ""
    elif t == "trimestrielle":
        for annee in range(debut.year, fin.year + 1):
            for m, j in TRIMESTRES:
                yield date(annee, m, j) + timedelta(days=regle["jours_apres"]), ""
    elif t == "mensuelle":
        courant = date(debut.year, debut.month, 1)
        while courant <= fin:
            yield date(*_ajouter_mois(courant, 1).timetuple()[:2], regle["jour"]), ""
            courant = _ajouter_mois(courant, 1)
    elif t == "evenement_salarie":
        for s in profil.salaries:
            if regle.get("si_suivi_renforce") and not s.suivi_renforce:
                continue
            if regle.get("seulement_cdd") and s.type_contrat != "CDD":
                continue
            base = s.fin if regle["evenement"] == "fin" else s.debut
            if base is None:
                continue
            mois = regle.get("mois", 0)
            if regle.get("mois_depuis_profil"):
                if not s.essai_mois:
                    continue  # duree d'essai inconnue : pas d'echeance inventee
                mois = s.essai_mois
            yield _ajouter_mois(base, mois) + timedelta(days=regle.get("jours", 0)), s.ref


def generer(profil: Profil, debut: date, fin: date, regles_path: Path | str = RULES_PAR_DEFAUT) -> list[Echeance]:
    regles = json.loads(Path(regles_path).read_text(encoding="utf-8"))["obligations"]
    resultat: list[Echeance] = []
    for r in regles:
        if not _applicable(r, profil):
            continue
        for d, sujet in _dates_regle(r, profil, debut, fin):
            if debut <= d <= fin:
                resultat.append(Echeance(d, r["libelle"], r["domaine"], r["priorite"],
                                         bool(r.get("a_confirmer", True)),
                                         profil.prestataires.get(r.get("prestataire", ""), r.get("responsable", "Dirigeant")),
                                         sujet))
    return sorted(resultat)
