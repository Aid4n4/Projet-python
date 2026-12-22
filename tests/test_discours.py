import math
from datetime import date
import pandas as pd
from Chargement import charger_discours_US
from SearchEngine import SearchEngine

# TD8 — Test de non-régression du moteur de recherche sur le corpus des discours américains.
def test_discours():

    # Charger le corpus de référence et construire le moteur avec les données réelles.
    corpus = charger_discours_US()
    moteur = SearchEngine(corpus)

    # Vérifier les 33 836 documents et les deux auteurs attendus dans le fichier de référence.
    assert corpus.ndoc == 33836
    assert corpus.naut == 2
    assert set(corpus.authors) == {"CLINTON", "TRUMP"}

    # Vérifier les nombres d'occurrences retrouvées par la recherche de contextes et le concordancier.
    assert len(corpus.search("United States", 5)) == 434
    assert len(corpus.concorde("America", 5)) == 1245

    # Vérifier la taille du vocabulaire et les dimensions des matrices TF et TF-IDF.
    assert len(moteur.vocab) == 12203
    assert moteur.mat_TF.shape == (33836, 12203)
    assert moteur.mat_TFxIDF.shape == (33836, 12203)

    # Vérifier que la liste des dates précalculées contient une entrée par document.
    assert len(moteur.dates_docs) == corpus.ndoc

    # Vérifier que la recherche retourne cinq documents classés par score décroissant.
    resultats = moteur.search("America", 5)

    assert len(resultats) == 5
    assert resultats["Score"].is_monotonic_decreasing

    # Vérifier que le premier résultat possède un score proche de 1, en tenant compte des arrondis numériques.
    assert math.isclose(resultats.iloc[0]["Score"], 1.0)

    # Vérifier que le filtre par auteur fonctionne même en l'absence de mots-clés.
    resultats = moteur.search("", 5, auteur="CLINTON")

    assert len(resultats) == 5
    assert all(resultats["Auteur"] == "CLINTON")

    # Aucun score de pertinence ne doit être calculé pour une requête sans mot-clé.
    assert resultats["Score"].isna().all()

    # Combiner le filtre par auteur, une période comprise dans l'année 2015 et le tri chronologique.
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

    # Convertir les dates affichées en objets date pour vérifier leur année et leur ordre chronologique.
    dates = [pd.to_datetime(d).date() for d in resultats["Date"]]

    assert all(d.year == 2015 for d in dates)
    assert dates == sorted(dates)

    # Vérifier qu'un mot absent du vocabulaire et une requête vide sans filtre retournent un tableau vide.
    assert moteur.search("zzzzzz", 5).empty
    assert moteur.search("", 5).empty

    print("Tous les tests du corpus des discours US sont réussis.")


# Exécuter le test uniquement lorsque le module est lancé directement.
if __name__ == "__main__":
    test_discours()