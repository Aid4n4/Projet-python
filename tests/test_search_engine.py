import math
from datetime import date
from Document import Document, HackerNewsDocument, ArxivDocument
from Chargement import construire_corpus
from SearchEngine import SearchEngine

def test_search_engine():
    doc1 = HackerNewsDocument(
        "Article 1", "Alice", "August 9, 2016",
        "", "Cats cats dogs.",
        100, 20
    )

    doc2 = ArxivDocument(
        "Article 2", "Bob", ["Julie"],
        "2015-06-13T12:00:00Z",
        "", "Dogs and cats."
    )

    doc3 = Document(
        "Article 3", "Emma", "2016-01-01",
        "", "Birds fly."
    )

    corpus = construire_corpus("Test moteur", {
        10: doc1,
        20: doc2,
        30: doc3
    })

    moteur = SearchEngine(corpus)

    # Construction du vocabulaire
    assert len(moteur.vocab) == 5

    assert set(moteur.vocab) == {
        "cats", "dogs", "and", "birds", "fly"
    }

    print("Test 1 réussi : construction du vocabulaire")

    # Calcul des fréquences
    assert moteur.vocab["cats"]["fm"] == 3
    assert moteur.vocab["cats"]["fd"] == 2

    assert moteur.vocab["dogs"]["fm"] == 2
    assert moteur.vocab["dogs"]["fd"] == 2

    print("Test 2 réussi : calcul des fréquences")

    # Matrice TF
    assert moteur.mat_TF.shape == (3, 5)
    assert moteur.mat_TF.sum() == 8

    id_cats = moteur.vocab["cats"]["id"]

    assert list(
        moteur.mat_TF[:, id_cats].toarray().flatten()
    ) == [2, 1, 0]

    print("Test 3 réussi : matrice TF")

    # Matrice TF-IDF
    assert moteur.mat_TFxIDF.shape == (3, 5)

    idf_cats = math.log(3 / 2)

    assert math.isclose(
        moteur.mat_TFxIDF[0, id_cats],
        2 * idf_cats
    )

    assert math.isclose(
        moteur.mat_TFxIDF[1, id_cats],
        idf_cats
    )

    print("Test 4 réussi : matrice TF-IDF")

    # Normes précalculées
    assert len(moteur.normes_docs) == 3

    for i in range(corpus.ndoc):
        ligne = moteur.mat_TFxIDF[i, :]
        norme_attendue = math.sqrt(
            ligne.multiply(ligne).sum()
        )

        assert math.isclose(
            moteur.normes_docs[i],
            norme_attendue
        )

    print("Test 5 réussi : normes des documents")

    # Vectorisation
    vecteur = moteur.vecteur("cats CATs inexistant")

    assert len(vecteur) == len(moteur.vocab)
    assert vecteur[id_cats] == 2
    assert sum(vecteur) == 2

    print("Test 6 réussi : vectorisation")

    # Recherche par pertinence
    resultats = moteur.search("cats", 5)

    assert len(resultats) == 2
    assert resultats["Score"].is_monotonic_decreasing
    assert list(resultats["Titre"]) == [
        "Article 1", "Article 2"
    ]

    assert all(
        0 < score <= 1 + 1e-9
        for score in resultats["Score"]
    )

    assert len(moteur.search("cats", 1)) == 1

    print("Test 7 réussi : recherche par pertinence")

    # Filtrage par auteur
    resultats = moteur.search(
        "cats", 5, auteur="Alice"
    )

    assert len(resultats) == 1
    assert resultats.iloc[0]["Auteur"] == "Alice"

    resultats = moteur.search(
        "", 5, auteur="Alice"
    )

    assert len(resultats) == 1
    assert resultats["Score"].isna().all()

    print("Test 8 réussi : filtrage par auteur")

    # Recherche par coauteur
    resultats = moteur.search(
        "", 5, auteur="Julie"
    )

    assert len(resultats) == 1
    assert resultats.iloc[0]["Titre"] == "Article 2"

    resultats = moteur.search(
        "cats", 5, auteur="Julie"
    )

    assert len(resultats) == 1
    assert resultats.iloc[0]["Titre"] == "Article 2"

    print("Test 9 réussi : filtrage par coauteur")

    # Conversion des différents formats de date
    assert moteur.dates_docs == [
        date(2016, 8, 9),
        date(2015, 6, 13),
        date(2016, 1, 1)
    ]

    print("Test 10 réussi : conversion des dates")

    # Filtrage par date sans mot-clé
    resultats = moteur.search(
        "", 5,
        date_debut=date(2016, 1, 1),
        date_fin=date(2016, 12, 31)
    )

    assert len(resultats) == 2

    assert list(resultats["Titre"]) == [
        "Article 3", "Article 1"
    ]

    print("Test 11 réussi : filtrage par date")

    # Tri chronologique avec mot-clé
    resultats = moteur.search(
        "cats", 5, tri_date=True
    )

    assert list(resultats["Titre"]) == [
        "Article 2", "Article 1"
    ]

    print("Test 12 réussi : tri chronologique")

    # Combinaison des filtres
    resultats = moteur.search(
        "cats", 5,
        auteur="Julie",
        date_debut=date(2015, 1, 1),
        date_fin=date(2015, 12, 31)
    )

    assert len(resultats) == 1
    assert resultats.iloc[0]["Titre"] == "Article 2"

    print("Test 13 réussi : combinaison des filtres")

    # Requêtes sans résultat
    assert moteur.search("inexistant", 5).empty
    assert moteur.search("", 5).empty

    assert moteur.search(
        "cats", 5, auteur="Inconnu"
    ).empty

    print("Test 14 réussi : requêtes sans résultat")

    # Nombre de résultats invalide
    for n in [0, -5]:
        try:
            moteur.search("cats", n)
        except ValueError:
            pass
        else:
            raise AssertionError(
                "Une ValueError était attendue"
            )

    print("Test 15 réussi : nombre de résultats invalide")

    # Intervalle de dates invalide
    try:
        moteur.search(
            "cats", 5,
            date_debut=date(2016, 12, 31),
            date_fin=date(2016, 1, 1)
        )
    except ValueError:
        pass
    else:
        raise AssertionError(
            "Une ValueError était attendue"
        )

    print("Test 16 réussi : intervalle de dates invalide")

if __name__ == "__main__":
    test_search_engine()

    print("\nTous les tests du moteur de recherche sont réussis.")