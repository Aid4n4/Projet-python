from tempfile import TemporaryDirectory
from Corpus import Corpus
from Document import Document, HackerNewsDocument, ArxivDocument
from Chargement import construire_corpus
from io import StringIO
from contextlib import redirect_stdout

# Vérifier les fonctionnalités du corpus développées aux TD3, TD4 et TD6.
def test_corpus():

    # Créer trois documents fictifs de types différents, sans dépendre des API.
    doc1 = HackerNewsDocument(
        "Article 1", "Alice", "2026-01-01",
        "https://example.com/1", "Cats cats dogs.",
        100, 20
    )

    doc2 = ArxivDocument(
        "Article 2", "Bob", ["Julie"], "2026-01-02",
        "https://example.com/2", "Dogs and cats."
    )

    doc3 = Document(
        "Article 3", "Emma", "2026-01-03",
        "https://example.com/3", "Birds fly."
    )

    documents = {
        1: doc1,
        2: doc2,
        3: doc3
    }

    # Test 1 — Vérifier la construction du corpus, les dictionnaires et leurs compteurs.
    corpus = construire_corpus("Test", documents)

    assert corpus.nom == "Test"
    assert corpus.ndoc == 3
    assert corpus.naut == 4
    assert len(corpus.id2doc) == 3
    assert len(corpus.authors) == 4

    print("Test 1 réussi : construction du corpus")

    # Test 2 — Vérifier que le Singleton renvoie toujours la même instance de Corpus.
    autre_corpus = Corpus("Autre corpus")

    assert autre_corpus is corpus

    print("Test 2 réussi : Singleton")

    # Test 3 — Vérifier les dimensions, les colonnes, l'ordre des identifiants et les sources du tableau.
    df = corpus.construire_dataframe()

    assert df.shape == (3, 3)
    assert list(df.columns) == ["id", "texte", "origine"]
    assert list(df["id"]) == [1, 2, 3]
    assert list(df["origine"]) == [
        "hackernews", "arxiv", "Document"
    ]

    print("Test 3 réussi : construction du DataFrame")

    # Test 4 — Vérifier que seuls les documents assez longs sont retenus, sans modifier le corpus initial.
    documents_filtres = corpus.filtrer_documents(12)

    assert set(documents_filtres) == {1, 2}
    assert len(corpus.filtrer_documents(0)) == 3
    assert corpus.ndoc == 3

    print("Test 4 réussi : filtrage des documents")

    # Test 5 — Vérifier que les textes sont assemblés dans l'ordre des documents et séparés par des espaces.
    corpus.concatener_texte()

    assert corpus.texte_concatene == (
        "Cats cats dogs. Dogs and cats. Birds fly."
    )

    print("Test 5 réussi : concaténation")

    # Test 6 — Vérifier que les balises HTML sont supprimées sans retirer le texte qu'elles contiennent.
    assert corpus.supprimer_balises(
        "<p>Python</p>"
    ).strip() == "Python"

    # Vérifier la mise en minuscules et la suppression des chiffres, de la ponctuation et des retours à la ligne.
    assert corpus.nettoyer_texte(
        "<p>I have 3 CATS!</p>\nThey are adorable."
    ) == "i have cats they are adorable"

    print("Test 6 réussi : nettoyage du texte")

    # Test 7 — Vérifier que le vocabulaire contient exactement les cinq mots distincts attendus.
    vocabulaire = corpus.construire_vocabulaire()

    assert set(vocabulaire) == {
        "cats", "dogs", "and", "birds", "fly"
    }

    print("Test 7 réussi : construction du vocabulaire")

    # Test 8 — Vérifier le nombre de mots distincts, le total des occurrences et les fréquences documentaires.
    df = corpus.calculer_frequences()

    assert len(df) == 5
    assert df["Fréquence Mot"].sum() == 8

    # cats apparaît trois fois dans deux documents.
    cats = df[df["Mot"] == "cats"].iloc[0]

    assert cats["Fréquence Mot"] == 3
    assert cats["Fréquence Document"] == 2

    # dogs apparaît deux fois dans deux documents.
    dogs = df[df["Mot"] == "dogs"].iloc[0]

    assert dogs["Fréquence Mot"] == 2
    assert dogs["Fréquence Document"] == 2

    print("Test 8 réussi : calcul des fréquences")

    # Test 9 — Vérifier le nombre d'occurrences, l'insensibilité à la casse et les recherches sans résultat.
    assert len(corpus.search("cats", 2)) == 3
    assert len(corpus.search("CATS", 2)) == 3
    assert corpus.search("inexistant", 2) == []

    print("Test 9 réussi : recherche des contextes")

    # Test 10 — Vérifier les lignes et les colonnes du concordancier pour un mot-clé.
    resultat = corpus.concorde("cats", 2)

    assert len(resultat) == 3
    assert list(resultat.columns) == [
        "contexte gauche",
        "motif trouvé",
        "contexte droit"
    ]

    # Vérifier que le motif alternatif cats|dogs retrouve les occurrences des deux mots.
    assert len(corpus.concorde("cats|dogs", 2)) == 5

    print("Test 10 réussi : concordancier")

    # Test 11 — Vérifier que la sauvegarde et le rechargement du CSV préservent les documents et les auteurs.
    # Le dossier temporaire permet de tester ces opérations sans écraser les fichiers du projet.
    with TemporaryDirectory() as dossier:
        fichier = f"{dossier}/corpus_test.csv"

        corpus.save(fichier)
        corpus.load(fichier)

        assert corpus.ndoc == 3
        assert corpus.naut == 4

        # Vérifier que les classes des documents sont correctement reconstruites après le chargement.
        assert isinstance(corpus.id2doc[1], HackerNewsDocument)
        assert isinstance(corpus.id2doc[2], ArxivDocument)
        assert type(corpus.id2doc[3]) is Document

        # Vérifier que les attributs spécifiques de chaque sous-classe sont conservés.
        assert corpus.id2doc[1].score == 100
        assert corpus.id2doc[1].nb_commentaires == 20
        assert corpus.id2doc[2].co_auteurs == ["Julie"]

        # Vérifier la conservation du texte et la réinitialisation du cache de concaténation.
        assert corpus.id2doc[1].texte == "Cats cats dogs."
        assert corpus.texte_concatene is None

    print("Test 11 réussi : sauvegarde et chargement")

# Test 12 — Vérifier le tri chronologique malgré les formats de dates différents et les dates manquantes.
def test_tri_dates():
    documents = {
        1: Document(
            "Récent", "Alice", "August 9, 2016",
            "", "Texte"
        ),
        2: Document(
            "Ancien", "Bob", "June 13, 2015",
            "", "Texte"
        ),
        3: Document(
            "Intermédiaire", "Julie", "2016-01-01",
            "", "Texte"
        ),
        4: Document(
            "Date inconnue", "Emma", "",
            "", "Texte"
        )
    }

    corpus = construire_corpus("Test dates", documents)

    # StringIO crée un flux en mémoire ; redirect_stdout y redirige l'affichage de la méthode.
    sortie = StringIO()

    with redirect_stdout(sortie):
        corpus.afficher_par_date(4)

    # Récupérer les lignes affichées et vérifier leur ordre, y compris le document sans date.
    lignes = sortie.getvalue().splitlines()

    assert lignes == [
        "1 - [Document] Titre : Ancien",
        "2 - [Document] Titre : Intermédiaire",
        "3 - [Document] Titre : Récent",
        "4 - [Document] Titre : Date inconnue"
    ]

    print("Test 12 réussi : tri chronologique")

# Exécuter les deux fonctions de test uniquement lorsque le module est lancé directement.
if __name__ == "__main__":
    test_corpus()
    test_tri_dates()

    print("\nTous les tests du corpus sont réussis.")