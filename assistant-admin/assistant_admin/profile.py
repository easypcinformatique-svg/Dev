"""Profil d'une structure : fiche d'identite et evenements (embauches, etc.)."""
from __future__ import annotations

import json
from dataclasses import dataclass, field
from datetime import date
from pathlib import Path

FORMES = {"SARL", "EURL", "SAS", "SASU", "SCI", "EI", "ASSOCIATION"}
REGIMES_TVA = {"CA3_MENSUELLE", "CA3_TRIMESTRIELLE", "CA12_ANNUELLE", "FRANCHISE", "AUCUNE"}


class ProfilError(ValueError):
    pass


def _date(valeur: str, champ: str) -> date:
    try:
        return date.fromisoformat(valeur)
    except (TypeError, ValueError) as exc:
        raise ProfilError(f"{champ} : date ISO attendue (AAAA-MM-JJ), recu {valeur!r}") from exc


@dataclass
class Salarie:
    """Aucune donnee personnelle sensible ici : pas de numero de securite sociale, ni IBAN."""
    ref: str
    debut: date
    type_contrat: str  # CDI | CDD
    fin: date | None = None
    suivi_renforce: bool = False
    essai_mois: int | None = None  # duree de periode d'essai prevue au contrat


@dataclass
class Profil:
    nom: str
    forme: str
    activite: str
    regime_tva: str
    date_cloture: tuple[int, int]  # (mois, jour) de cloture de l'exercice
    convention_collective: str = ""
    societe_cessee: bool = False
    salaries: list[Salarie] = field(default_factory=list)
    prestataires: dict[str, str] = field(default_factory=dict)

    @property
    def a_salaries(self) -> bool:
        return bool(self.salaries)

    @property
    def tags(self) -> set[str]:
        t = {self.forme, self.regime_tva}
        if self.a_salaries:
            t.add("SALARIES")
        if self.societe_cessee:
            t.add("CESSEE")
        return t


def charger_profil(chemin: str | Path) -> Profil:
    donnees = json.loads(Path(chemin).read_text(encoding="utf-8"))
    return profil_depuis_dict(donnees)


def profil_depuis_dict(d: dict) -> Profil:
    for cle in ("nom", "forme", "activite", "regime_tva", "cloture"):
        if cle not in d:
            raise ProfilError(f"champ obligatoire manquant : {cle}")
    if d["forme"] not in FORMES:
        raise ProfilError(f"forme inconnue : {d['forme']} (attendu {sorted(FORMES)})")
    if d["regime_tva"] not in REGIMES_TVA:
        raise ProfilError(f"regime TVA inconnu : {d['regime_tva']}")
    cl = d["cloture"]
    if not (1 <= cl.get("mois", 0) <= 12 and 1 <= cl.get("jour", 0) <= 31):
        raise ProfilError("cloture : mois 1-12 et jour 1-31 attendus")
    salaries = []
    for s in d.get("salaries", []):
        fin = _date(s["fin"], "salarie.fin") if s.get("fin") else None
        if s["type_contrat"] not in ("CDI", "CDD"):
            raise ProfilError(f"type de contrat inconnu : {s['type_contrat']}")
        if s["type_contrat"] == "CDD" and fin is None:
            raise ProfilError(f"CDD sans date de fin : {s['ref']}")
        salaries.append(Salarie(s["ref"], _date(s["debut"], "salarie.debut"),
                                s["type_contrat"], fin, bool(s.get("suivi_renforce")),
                                s.get("essai_mois")))
    return Profil(d["nom"], d["forme"], d["activite"], d["regime_tva"],
                  (cl["mois"], cl["jour"]), d.get("convention_collective", ""),
                  bool(d.get("societe_cessee")), salaries, d.get("prestataires", {}))
