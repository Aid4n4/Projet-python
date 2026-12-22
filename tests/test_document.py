from Document import Document, HackerNewsDocument, ArxivDocument
from DocumentFactory import DocumentFactory

def test_document():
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

    assert doc.compter_mots() == 7
    assert doc.compter_phrases() == 2

    doc.texte = "Bonjour Python"

    assert doc.compter_mots() == 2
    assert doc.compter_phrases() == 1

    doc.texte = ""

    assert doc.compter_mots() == 0
    assert doc.compter_phrases() == 0

    print("Test 2 réussi : comptage des mots et des phrases")

def test_hacker_news():
    doc = HackerNewsDocument(
        "Article Hacker News",
        "Alice",
        "2026-01-01",
        "https://example.com",
        "Python est utile.",
        100,
        20
    )

    assert isinstance(doc, Document)
    assert doc.getType() == "Hacker News"
    assert doc.get_score() == 100
    assert doc.get_nb_commentaires() == 20

    doc.set_score(150)
    doc.set_nb_commentaires(30)

    assert doc.get_score() == 150
    assert doc.get_nb_commentaires() == 30

    assert doc.compter_mots() == 3
    assert doc.compter_phrases() == 1

    print("Test 3 réussi : héritage et accesseurs Hacker News")

def test_arxiv():
    doc = ArxivDocument(
        "Article scientifique",
        "Alice",
        ["Bob", "Julie"],
        "2026-01-01",
        "https://example.com",
        "Machine learning et intelligence artificielle."
    )

    assert isinstance(doc, Document)
    assert doc.getType() == "Arxiv"
    assert doc.auteur == "Alice"
    assert doc.get_co_auteurs() == ["Bob", "Julie"]

    doc.set_co_auteurs(["Emma"])

    assert doc.get_co_auteurs() == ["Emma"]

    assert doc.compter_mots() == 5
    assert doc.compter_phrases() == 1

    print("Test 4 réussi : héritage et accesseurs Arxiv")

def test_factory():
    doc = DocumentFactory.creer_document(
        "Document",
        titre="Test",
        auteur="Alice",
        date="2026-01-01",
        url="https://example.com",
        texte="Bonjour Python"
    )

    assert type(doc) is Document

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

if __name__ == "__main__":
    test_document()
    test_hacker_news()
    test_arxiv()
    test_factory()

    print("\nTous les tests des documents sont réussis.")