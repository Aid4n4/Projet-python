from Document import Document, HackerNewsDocument, ArxivDocument
from DocumentFactory import DocumentFactory

# TD4 — Partie 1 : vérifier la classe Document et les méthodes de comptage ajoutées à partir du TD3.
def test_document():

    # Test 1 — Créer un document fictif et vérifier ses attributs, son type et sa représentation textuelle.
    doc = Document(
        "Titre test",
        "Auteur test",
        "2026-01-01",
        "https://example.com",
        "Bonjour tout le monde. Python est génial."
    )

    assert doc.titre == "Titre test"
    assert doc.auteur == "Auteur test"
    assert doc.date == "2026-01-01"
    assert doc.url == "https://example.com"
    assert doc.getType() == "Document"
    assert str(doc) == "Titre : Titre test"

    print("Test 1 réussi : création d'un document")

    # Test 2 — Vérifier le nombre de mots et de phrases dans un texte composé de deux phrases.
    assert doc.compter_mots() == 7
    assert doc.compter_phrases() == 2

    # Vérifier qu'un texte sans point est comptabilisé comme une seule phrase.
    doc.texte = "Bonjour Python"

    assert doc.compter_mots() == 2
    assert doc.compter_phrases() == 1

    # Vérifier qu'un texte vide ne contient ni mot ni phrase.
    doc.texte = ""

    assert doc.compter_mots() == 0
    assert doc.compter_phrases() == 0

    print("Test 2 réussi : comptage des mots et des phrases")

# TD5 — Partie 1 : vérifier les attributs et méthodes spécifiques à HackerNewsDocument.
def test_hacker_news():

    # Test 3 — Créer une publication Hacker News avec un score et un nombre de commentaires connus.
    doc = HackerNewsDocument(
        "Article Hacker News",
        "Alice",
        "2026-01-01",
        "https://example.com",
        "Python est utile.",
        100,
        20
    )

    # Vérifier l'héritage de Document, le type spécifique et les valeurs retournées par les accesseurs.
    assert isinstance(doc, Document)
    assert doc.getType() == "Hacker News"
    assert doc.get_score() == 100
    assert doc.get_nb_commentaires() == 20

    # Vérifier que les mutateurs mettent à jour les deux attributs spécifiques.
    doc.set_score(150)
    doc.set_nb_commentaires(30)

    assert doc.get_score() == 150
    assert doc.get_nb_commentaires() == 30

    # Vérifier que les méthodes de comptage héritées de Document restent utilisables.
    assert doc.compter_mots() == 3
    assert doc.compter_phrases() == 1

    print("Test 3 réussi : héritage et accesseurs Hacker News")

# TD5 — Partie 2 : vérifier les attributs et méthodes spécifiques à ArxivDocument.
def test_arxiv():

    # Test 4 — Créer un article scientifique contenant un auteur principal et deux coauteurs.
    doc = ArxivDocument(
        "Article scientifique",
        "Alice",
        ["Bob", "Julie"],
        "2026-01-01",
        "https://example.com",
        "Machine learning et intelligence artificielle."
    )

    assert isinstance(doc, Document)

    # Vérifier que le type et les auteurs sont correctement enregistrés.
    assert doc.getType() == "Arxiv"
    assert doc.auteur == "Alice"
    assert doc.get_co_auteurs() == ["Bob", "Julie"]

    # Vérifier que le mutateur remplace la liste des coauteurs.
    doc.set_co_auteurs(["Emma"])

    assert doc.get_co_auteurs() == ["Emma"]

    # Vérifier les méthodes de comptage héritées de la classe mère.
    assert doc.compter_mots() == 5
    assert doc.compter_phrases() == 1

    print("Test 4 réussi : héritage et accesseurs Arxiv")

# Vérifier que le patron Factory sélectionne le constructeur correspondant au type demandé.
def test_factory():

    # Test 5 — Vérifier la création d'un document générique à partir des arguments nommés.
    doc = DocumentFactory.creer_document(
        "Document",
        titre="Test",
        auteur="Alice",
        date="2026-01-01",
        url="https://example.com",
        texte="Bonjour Python"
    )

    assert type(doc) is Document

    # Vérifier que le type HackerNews produit exactement une instance de HackerNewsDocument.
    doc_hn = DocumentFactory.creer_document(
        "HackerNews",
        titre="Article Hacker News",
        auteur="Alice",
        date="2026-01-01",
        url="https://example.com",
        texte="Bonjour Python",
        score=100,
        nb_commentaires=20
    )

    assert type(doc_hn) is HackerNewsDocument

    # Vérifier que le type Arxiv produit exactement une instance de ArxivDocument.
    doc_arxiv = DocumentFactory.creer_document(
        "Arxiv",
        titre="Article Arxiv",
        auteur="Alice",
        co_auteurs=["Bob"],
        date="2026-01-01",
        url="https://example.com",
        texte="Bonjour Python"
    )

    assert type(doc_arxiv) is ArxivDocument

    print("Test 5 réussi : DocumentFactory")

# Exécuter les quatre fonctions de test uniquement lorsque le module est lancé directement.
if __name__ == "__main__":
    test_document()
    test_hacker_news()
    test_arxiv()
    test_factory()

    print("\nTous les tests des documents sont réussis.")