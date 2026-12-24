"""Usage : python3 cli.py profiles/exemple.json 2026-12-24 2027-12-31 [--csv sortie.csv]"""
from __future__ import annotations

import csv
import sys
from datetime import date

from assistant_admin.calendrier import generer
from assistant_admin.profile import charger_profil


def main(argv: list[str]) -> int:
    if len(argv) < 4:
        print(__doc__)
        return 2
    profil = charger_profil(argv[1])
    echeances = generer(profil, date.fromisoformat(argv[2]), date.fromisoformat(argv[3]))
    lignes = [(e.date.strftime("%d/%m/%Y"), e.priorite, e.domaine, e.libelle, e.sujet,
               e.responsable, "a confirmer" if e.a_confirmer else "") for e in echeances]
    if "--csv" in argv:
        with open(argv[argv.index("--csv") + 1], "w", newline="", encoding="utf-8") as f:
            w = csv.writer(f)
            w.writerow(["Echeance", "Priorite", "Domaine", "Obligation", "Concerne", "Responsable", "Note"])
            w.writerows(lignes)
    for l in lignes:
        print(" | ".join(str(x) for x in l))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
