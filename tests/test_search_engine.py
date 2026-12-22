import math
from datetime import date
from Document import Document, HackerNewsDocument, ArxivDocument
from Chargement import construire_corpus
from SearchEngine import SearchEngine

# TD7 et TD8 — Vérifier les calculs du moteur de recherche ainsi que les filtres et le tri.
def test_search_engine():

    # Créer trois documents fictifs avec des textes courts et des formats de dates différents.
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

    # Les identifiants 10, 20 et 30 permettent de vérifier que le moteur ne les confond pas avec les indices des lignes.
    corpus = construire_corpus("Test moteur", {
        10: doc1,
        20: doc2,
        30: doc3
    })

    moteur = SearchEngine(corpus)

    # Test 1 — Vérifier que le vocabulaire contient exactement les cinq mots distincts attendus.
    assert len(moteur.vocab) == 5

    assert set(moteur.vocab) == {
        "cats", "dogs", "and", "birds", "fly"
    }

    print("Test 1 réussi : construction du vocabulaire")

    # Test 2 — Vérifier les fréquences totales et documentaires de cats et dogs.
    assert moteur.vocab["cats"]["fm"] == 3
    assert moteur.vocab["cats"]["fd"] == 2

    assert moteur.vocab["dogs"]["fm"] == 2
    assert moteur.vocab["dogs"]["fd"] == 2

    print("Test 2 réussi : calcul des fréquences")

    # Test 3 — Vérifier les dimensions de la matrice TF et le nombre total de mots du corpus.
    assert moteur.mat_TF.shape == (3, 5)
    assert moteur.mat_TF.sum() == 8

    # Vérifier la colonne de cats : deux occurrences dans le premier document, une dans le deuxième et aucune dans le troisième.
    id_cats = moteur.vocab["cats"]["id"]

    assert list(
        moteur.mat_TF[:, id_cats].toarray().flatten()
    ) == [2, 1, 0]

    print("Test 3 réussi : matrice TF")

    # Test 4 — Vérifier les dimensions et la pondération de la matrice TF-IDF.
    assert moteur.mat_TFxIDF.shape == (3, 5)

    # cats apparaît dans deux des trois documents : son IDF vaut log(3/2).
    # La valeur attendue est le produit de cet IDF par la fréquence du mot dans chaque document.
    idf_cats = math.log(3 / 2)

    # math.isclose permet de comparer les valeurs flottantes sans exiger une égalité numérique exacte.
    assert math.isclose(
        moteur.mat_TFxIDF[0, id_cats],
        2 * idf_cats
    )

    assert math.isclose(
        moteur.mat_TFxIDF[1, id_cats],
        idf_cats
    )

    print("Test 4 réussi : matrice TF-IDF")

    # Test 5 — Vérifier que chaque norme précalculée correspond à la racine carrée de la somme des coefficients TF-IDF au carré.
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

    # Test 6 — Vérifier la taille du vecteur, l'insensibilité à la casse et l'exclusion des mots inconnus.
    vecteur = moteur.vecteur("cats CATs inexistant")

    assert len(vecteur) == len(moteur.vocab)
    assert vecteur[id_cats] == 2
    assert sum(vecteur) == 2

    print("Test 6 réussi : vectorisation")

    # Test 7 — Vérifier que les résultats contenant cats sont classés par score décroissant.
    resultats = moteur.search("cats", 5)

    assert len(resultats) == 2
    assert resultats["Score"].is_monotonic_decreasing
    assert list(resultats["Titre"]) == [
        "Article 1", "Article 2"
    ]

    # Vérifier que les scores sont positifs et ne dépassent pas 1, avec une faible tolérance numérique.
    assert all(
        0 < score <= 1 + 1e-9
        for score in resultats["Score"]
    )

    # Vérifier que le nombre de résultats est limité par la valeur demandée.
    assert len(moteur.search("cats", 1)) == 1

    print("Test 7 réussi : recherche par pertinence")

    # Test 8 — Vérifier le filtrage par auteur avec et sans mot-clé.
    resultats = moteur.search(
        "cats", 5, auteur="Alice"
    )

    assert len(resultats) == 1
    assert resultats.iloc[0]["Auteur"] == "Alice"

    resultats = moteur.search(
        "", 5, auteur="Alice"
    )

    assert len(resultats) == 1

    # Une recherche sans mot-clé ne doit pas produire de score de pertinence.
    assert resultats["Score"].isna().all()

    print("Test 8 réussi : filtrage par auteur")

    # Test 9 — Vérifier qu'un article peut être retrouvé par le nom d'un coauteur, avec ou sans mot-clé.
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

    # Test 10 — Vérifier que les dates rédigées en anglais, ISO avec heure et ISO simple sont converties correctement.
    assert moteur.dates_docs == [
        date(2016, 8, 9),
        date(2015, 6, 13),
        date(2016, 1, 1)
    ]

    print("Test 10 réussi : conversion des dates")

    # Test 11 — Vérifier que le filtrage par date sans mot-clé retourne les deux articles de 2016 par ordre chronologique.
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

    # Test 12 — Vérifier que le tri par date croissante remplace le classement par pertinence lorsqu'il est demandé.
    resultats = moteur.search(
        "cats", 5, tri_date=True
    )

    assert list(resultats["Titre"]) == [
        "Article 2", "Article 1"
    ]

    print("Test 12 réussi : tri chronologique")

    # Test 13 — Vérifier qu'un document satisfait simultanément le mot-clé, le filtre d'auteur et les bornes de dates.
    resultats = moteur.search(
        "cats", 5,
        auteur="Julie",
        date_debut=date(2015, 1, 1),
        date_fin=date(2015, 12, 31)
    )

    assert len(resultats) == 1
    assert resultats.iloc[0]["Titre"] == "Article 2"

    print("Test 13 réussi : combinaison des filtres")

    # Test 14 — Vérifier les tableaux vides pour un mot inconnu, une requête vide sans filtre et un auteur inconnu.
    assert moteur.search("inexistant", 5).empty
    assert moteur.search("", 5).empty

    assert moteur.search(
        "cats", 5, auteur="Inconnu"
    ).empty

    print("Test 14 réussi : requêtes sans résultat")

    # Test 15 — Vérifier que les limites nulles ou négatives provoquent une ValueError.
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

    # Test 16 — Vérifier qu'une date de début postérieure à la date de fin provoque une ValueError.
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

# Exécuter les tests uniquement lorsque le module est lancé directement.
if __name__ == "__main__":
    test_search_engine()

    print("\nTous les tests du moteur de recherche sont réussis.")