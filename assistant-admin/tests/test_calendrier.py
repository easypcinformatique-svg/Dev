import unittest
from datetime import date
from pathlib import Path

from assistant_admin.calendrier import generer
from assistant_admin.profile import ProfilError, charger_profil, profil_depuis_dict

RACINE = Path(__file__).resolve().parent.parent


def base(**kw):
    d = {"nom": "T", "forme": "SARL", "activite": "x", "regime_tva": "CA3_TRIMESTRIELLE",
         "cloture": {"mois": 12, "jour": 31}}
    d.update(kw)
    return d


class TestProfil(unittest.TestCase):
    def test_champ_manquant(self):
        with self.assertRaises(ProfilError):
            profil_depuis_dict({"nom": "x"})

    def test_cdd_sans_fin(self):
        with self.assertRaises(ProfilError):
            profil_depuis_dict(base(salaries=[{"ref": "a", "debut": "2026-01-01", "type_contrat": "CDD"}]))

    def test_forme_inconnue(self):
        with self.assertRaises(ProfilError):
            profil_depuis_dict(base(forme="XYZ"))


class TestCalendrier(unittest.TestCase):
    def test_sans_salarie_pas_de_social(self):
        ech = generer(profil_depuis_dict(base()), date(2026, 12, 24), date(2027, 12, 31))
        self.assertFalse([e for e in ech if e.domaine == "Social"])

    def test_tva_trimestrielle_t4(self):
        ech = generer(profil_depuis_dict(base()), date(2026, 12, 24), date(2027, 2, 1))
        tva = [e for e in ech if e.domaine == "TVA"]
        self.assertEqual([e.date for e in tva], [date(2027, 1, 21)])

    def test_societe_cessee_pas_de_tva(self):
        ech = generer(profil_depuis_dict(base(societe_cessee=True)), date(2026, 12, 24), date(2027, 12, 31))
        self.assertFalse([e for e in ech if e.domaine == "TVA"])

    def test_evenements_salaries(self):
        p = charger_profil(RACINE / "profiles" / "exemple.json")
        ech = generer(p, date(2026, 11, 1), date(2027, 3, 31))
        libelles = {(e.libelle[:20], e.sujet, e.date) for e in ech}
        self.assertIn(("Fin de CDD : decider", "S2", date(2027, 1, 28)), libelles)
        self.assertTrue(any(e.sujet == "S1" and e.date == date(2026, 11, 24) for e in ech))
        self.assertTrue(any(e.sujet == "S1" and e.date == date(2027, 3, 1) for e in ech))

    def test_essai_inconnu_pas_d_echeance(self):
        d = base(salaries=[{"ref": "a", "debut": "2026-12-01", "type_contrat": "CDI"}])
        ech = generer(profil_depuis_dict(d), date(2026, 12, 1), date(2027, 6, 30))
        self.assertFalse([e for e in ech if e.libelle.startswith("Fin de periode")])

    def test_tri_chronologique(self):
        p = charger_profil(RACINE / "profiles" / "exemple.json")
        ech = generer(p, date(2026, 12, 1), date(2027, 12, 31))
        self.assertEqual(ech, sorted(ech))


if __name__ == "__main__":
    unittest.main()
