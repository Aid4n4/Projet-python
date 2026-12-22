from Author import Author, construire_auteurs
from Document import Document, ArxivDocument

def test_author():
    auteur = Author("Alice")

    assert auteur.name == "Alice"
    assert auteur.ndoc == 0
    assert auteur.production == {}

    print("Test 1 réussi : création d'un auteur")

    doc1 = Document(
        "Document 1", "Alice", "2026-01-01",
        "", "Bonjour"
    )

    doc2 = Document(
        "Document 2", "Alice", "2026-01-02",
        "", "Python"
    )

    auteur.add(1, doc1)
    auteur.add(2, doc2)

    assert auteur.ndoc == 2
    assert len(auteur.production) == 2
    assert auteur.production[1] is doc1
    assert auteur.production[2] is doc2

    print("Test 2 réussi : ajout de documents")

    assert auteur.taille_moyenne_doc() == (
        "Taille moyenne des documents : 6 caractères"
    )

    print("Test 3 réussi : taille moyenne des documents")

    auteur_vide = Author("Bob")

    assert auteur_vide.taille_moyenne_doc() == (
        "Aucun document n'est écrit par cet auteur"
    )

    print("Test 4 réussi : auteur sans document")

    assert "Alice" in str(auteur)
    assert "Document 1" in str(auteur)
    assert "Document 2" in str(auteur)

    print("Test 5 réussi : représentation de l'auteur")

def test_construire_auteurs():
    doc1 = Document(
        "Document 1", "Alice", "2026-01-01",
        "", "Bonjour"
    )

    doc2 = ArxivDocument(
        "Document 2", "Alice", ["Bob", "Julie"],
        "2026-01-02", "", "Machine learning"
    )

    doc3 = Document(
        "Document 3", "Bob", "2026-01-03",
        "", "Python"
    )

    id2doc = {
        1: doc1,
        2: doc2,
        3: doc3
    }

    auteurs = construire_auteurs(id2doc)

    assert len(auteurs) == 3
    assert set(auteurs) == {"Alice", "Bob", "Julie"}

    assert auteurs["Alice"].ndoc == 2
    assert auteurs["Bob"].ndoc == 2
    assert auteurs["Julie"].ndoc == 1

    assert set(auteurs["Alice"].production) == {1, 2}
    assert set(auteurs["Bob"].production) == {2, 3}
    assert set(auteurs["Julie"].production) == {2}

    print("Test 6 réussi : construction des auteurs et coauteurs")

    doc4 = Document(
        "Document sans auteur", None,
        "2026-01-04", "", "Test"
    )

    auteurs = construire_auteurs({1: doc4})

    assert auteurs == {}

    print("Test 7 réussi : document sans auteur")

if __name__ == "__main__":
    test_author()
    test_construire_auteurs()

    print("\nTous les tests des auteurs sont réussis.")