from tempfile import TemporaryDirectory
from Corpus import Corpus
from Document import Document, HackerNewsDocument, ArxivDocument
from Chargement import construire_corpus
from io import StringIO
from contextlib import redirect_stdout

def test_corpus():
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

    corpus = construire_corpus("Test", documents)

    assert corpus.nom == "Test"
    assert corpus.ndoc == 3
    assert corpus.naut == 4
    assert len(corpus.id2doc) == 3
    assert len(corpus.authors) == 4

    print("Test 1 réussi : construction du corpus")

    # Singleton
    autre_corpus = Corpus("Autre corpus")

    assert autre_corpus is corpus

    print("Test 2 réussi : Singleton")

    # Construction du DataFrame
    df = corpus.construire_dataframe()

    assert df.shape == (3, 3)
    assert list(df.columns) == ["id", "texte", "origine"]
    assert list(df["id"]) == [1, 2, 3]
    assert list(df["origine"]) == [
        "hackernews", "arxiv", "Document"
    ]

    print("Test 3 réussi : construction du DataFrame")

    # Filtrage des documents
    documents_filtres = corpus.filtrer_documents(12)

    assert set(documents_filtres) == {1, 2}
    assert len(corpus.filtrer_documents(0)) == 3
    assert corpus.ndoc == 3

    print("Test 4 réussi : filtrage des documents")

    # Concaténation
    corpus.concatener_texte()

    assert corpus.texte_concatene == (
        "Cats cats dogs. Dogs and cats. Birds fly."
    )

    print("Test 5 réussi : concaténation")

    # Suppression des balises
    assert corpus.supprimer_balises(
        "<p>Python</p>"
    ).strip() == "Python"

    # Nettoyage
    assert corpus.nettoyer_texte(
        "<p>I have 3 CATS!</p>\nThey are adorable."
    ) == "i have cats they are adorable"

    print("Test 6 réussi : nettoyage du texte")

    # Construction du vocabulaire
    vocabulaire = corpus.construire_vocabulaire()

    assert set(vocabulaire) == {
        "cats", "dogs", "and", "birds", "fly"
    }

    print("Test 7 réussi : construction du vocabulaire")

    # Calcul des fréquences
    df = corpus.calculer_frequences()

    assert len(df) == 5
    assert df["Fréquence Mot"].sum() == 8

    cats = df[df["Mot"] == "cats"].iloc[0]

    assert cats["Fréquence Mot"] == 3
    assert cats["Fréquence Document"] == 2

    dogs = df[df["Mot"] == "dogs"].iloc[0]

    assert dogs["Fréquence Mot"] == 2
    assert dogs["Fréquence Document"] == 2

    print("Test 8 réussi : calcul des fréquences")

    # Recherche des contextes
    assert len(corpus.search("cats", 2)) == 3
    assert len(corpus.search("CATS", 2)) == 3
    assert corpus.search("inexistant", 2) == []

    print("Test 9 réussi : recherche des contextes")

    # Concordancier
    resultat = corpus.concorde("cats", 2)

    assert len(resultat) == 3
    assert list(resultat.columns) == [
        "contexte gauche",
        "motif trouvé",
        "contexte droit"
    ]

    assert len(corpus.concorde("cats|dogs", 2)) == 5

    print("Test 10 réussi : concordancier")

    # Sauvegarde et chargement
    with TemporaryDirectory() as dossier:
        fichier = f"{dossier}/corpus_test.csv"

        corpus.save(fichier)
        corpus.load(fichier)

        assert corpus.ndoc == 3
        assert corpus.naut == 4

        assert isinstance(corpus.id2doc[1], HackerNewsDocument)
        assert isinstance(corpus.id2doc[2], ArxivDocument)
        assert type(corpus.id2doc[3]) is Document

        assert corpus.id2doc[1].score == 100
        assert corpus.id2doc[1].nb_commentaires == 20
        assert corpus.id2doc[2].co_auteurs == ["Julie"]

        assert corpus.id2doc[1].texte == "Cats cats dogs."
        assert corpus.texte_concatene is None

    print("Test 11 réussi : sauvegarde et chargement")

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

    sortie = StringIO()

    with redirect_stdout(sortie):
        corpus.afficher_par_date(4)

    lignes = sortie.getvalue().splitlines()

    assert lignes == [
        "1 - [Document] Titre : Ancien",
        "2 - [Document] Titre : Intermédiaire",
        "3 - [Document] Titre : Récent",
        "4 - [Document] Titre : Date inconnue"
    ]

    print("Test 12 réussi : tri chronologique")
    
if __name__ == "__main__":
    test_corpus()
    test_tri_dates()

    print("\nTous les tests du corpus sont réussis.")