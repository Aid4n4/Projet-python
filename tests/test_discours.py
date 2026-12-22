import math
from datetime import date
import pandas as pd
from Chargement import charger_discours_US
from SearchEngine import SearchEngine


def test_discours():
    corpus = charger_discours_US()
    moteur = SearchEngine(corpus)

    # Chargement du corpus
    assert corpus.ndoc == 33836
    assert corpus.naut == 2
    assert set(corpus.authors) == {"CLINTON", "TRUMP"}

    # Recherche simple et concordancier
    assert len(corpus.search("United States", 5)) == 434
    assert len(corpus.concorde("America", 5)) == 1245

    # Construction du moteur
    assert len(moteur.vocab) == 12203
    assert moteur.mat_TF.shape == (33836, 12203)
    assert moteur.mat_TFxIDF.shape == (33836, 12203)

    # Précalcul des dates
    assert len(moteur.dates_docs) == corpus.ndoc

    # Recherche par pertinence
    resultats = moteur.search("America", 5)

    assert len(resultats) == 5
    assert resultats["Score"].is_monotonic_decreasing
    assert math.isclose(resultats.iloc[0]["Score"], 1.0)

    # Recherche par auteur sans mots-clés
    resultats = moteur.search("", 5, auteur="CLINTON")

    assert len(resultats) == 5
    assert all(resultats["Auteur"] == "CLINTON")
    assert resultats["Score"].isna().all()

    # Recherche avec des filtres par date
    resultats = moteur.search(
        "",
        5,
        auteur="CLINTON",
        date_debut=date(2015, 1, 1),
        date_fin=date(2015, 12, 31),
        tri_date=True
    )

    assert len(resultats) == 5
    assert all(resultats["Auteur"] == "CLINTON")

    dates = [pd.to_datetime(d).date() for d in resultats["Date"]]

    assert all(d.year == 2015 for d in dates)
    assert dates == sorted(dates)

    # Requêtes sans résultat
    assert moteur.search("zzzzzz", 5).empty
    assert moteur.search("", 5).empty

    print("Tous les tests du corpus des discours US sont réussis.")


if __name__ == "__main__":
    test_discours()