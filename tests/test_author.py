from Author import Author, construire_auteurs
from Document import Document, ArxivDocument

# TD4 — Partie 2 : vérifier le fonctionnement de la classe Author.
def test_author():

    # Test 1 — Vérifier qu'un auteur est créé avec son nom et une production vide.
    auteur = Author("Alice")

    assert auteur.name == "Alice"
    assert auteur.ndoc == 0
    assert auteur.production == {}

    print("Test 1 réussi : création d'un auteur")

    # Test 2 — Ajouter deux documents et vérifier les compteurs ainsi que les objets associés aux identifiants.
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

    # Test 3 — Vérifier la moyenne entière des longueurs : (7 + 6) // 2 = 6 caractères.
    assert auteur.taille_moyenne_doc() == (
        "Taille moyenne des documents : 6 caractères"
    )

    print("Test 3 réussi : taille moyenne des documents")

    # Test 4 — Vérifier le message retourné lorsqu'un auteur ne possède aucun document.
    auteur_vide = Author("Bob")

    assert auteur_vide.taille_moyenne_doc() == (
        "Aucun document n'est écrit par cet auteur"
    )

    print("Test 4 réussi : auteur sans document")

    # Test 5 — Vérifier que la représentation textuelle contient le nom de l'auteur et les titres de ses documents.
    assert "Alice" in str(auteur)
    assert "Document 1" in str(auteur)
    assert "Document 2" in str(auteur)

    print("Test 5 réussi : représentation de l'auteur")

# Vérifier la construction du dictionnaire des auteurs à partir des documents du corpus.
def test_construire_auteurs():

    # Test 6 — Créer des documents avec des auteurs principaux et des coauteurs.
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

    # Vérifier que le dictionnaire contient exactement les trois auteurs attendus.
    assert len(auteurs) == 3
    assert set(auteurs) == {"Alice", "Bob", "Julie"}

    # Vérifier le nombre de productions de chaque auteur, en incluant les coauteurs.
    assert auteurs["Alice"].ndoc == 2
    assert auteurs["Bob"].ndoc == 2
    assert auteurs["Julie"].ndoc == 1

    # Vérifier que chaque auteur est associé aux identifiants corrects des documents.
    assert set(auteurs["Alice"].production) == {1, 2}
    assert set(auteurs["Bob"].production) == {2, 3}
    assert set(auteurs["Julie"].production) == {2}

    print("Test 6 réussi : construction des auteurs et coauteurs")

    # Test 7 — Vérifier qu'un document sans auteur ne crée pas d'entrée dans le dictionnaire.
    doc4 = Document(
        "Document sans auteur", None,
        "2026-01-04", "", "Test"
    )

    auteurs = construire_auteurs({1: doc4})

    assert auteurs == {}

    print("Test 7 réussi : document sans auteur")

# Exécuter les deux fonctions de test uniquement lorsque le module est lancé directement.
if __name__ == "__main__":
    test_author()
    test_construire_auteurs()

    print("\nTous les tests des auteurs sont réussis.")