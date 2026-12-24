# Assistant administratif multi-structures (moteur commun)

Phase 1 du projet decrit dans le document d'architecture : separer le moteur
(commun) des donnees d'une structure (profil).

- `profiles/*.json` : fiche d'une structure (aucune donnee personnelle sensible).
- `rules/obligations.json` : bibliotheque d'obligations, dates INDICATIVES
  (`a_confirmer`), a faire valider par un professionnel et a revoir chaque annee.
- `assistant_admin/` : chargement et validation du profil, generation du calendrier.

```bash
PYTHONPATH=. python3 cli.py profiles/exemple.json 2026-12-24 2027-12-31 --csv calendrier.csv
PYTHONPATH=. python3 -m unittest discover -s tests
```

Limites : outil d'organisation et d'alerte, pas un conseil juridique, fiscal ou comptable.
Le profil `exemple.json` est fictif. Ne jamais y mettre de numero de securite sociale, d'IBAN ou de mot de passe.
