import re
from Corpus import Corpus
from Chargement import creer_corpus
from SearchEngine import SearchEngine

def preparer_corpus():
    while True:
        print("\n1. Charger le corpus existant")
        print("2. Collecter de nouveaux documents")
        print("0. Quitter")

        choix = input("Votre choix : ").strip()

        if choix == "1":
            corpus = Corpus("corpus")
            corpus.load("data/corpus.csv")
            return corpus

        elif choix == "2":
            mot_clef = input("Mot-clé de collecte : ").strip()

            if not mot_clef:
                print("Le mot-clé ne doit pas être vide.")
                continue

            try:
                nb_documents = int(input("Nombre de documents par source : "))

                if nb_documents <= 0:
                    raise ValueError

            except ValueError:
                print("Veuillez saisir un entier strictement positif.")
                continue

            corpus = creer_corpus("Corpus_collecte", mot_clef, nb_documents)
            return corpus

        elif choix == "0":
            return None

        else:
            print("Choix invalide.")

def rechercher_auteur(corpus):
    auteur = input("Veuillez saisir le nom d'un auteur : ").strip()

    if auteur in corpus.authors:
        print(corpus.authors[auteur])
        print(corpus.authors[auteur].taille_moyenne_doc())
    else:
        print("Auteur inexistant.")

def rechercher_documents(moteur):
    mots_clefs = input("Entrez les mots-clés de votre recherche : ").strip()

    if not mots_clefs:
        print("La recherche ne doit pas être vide.")
        return

    try:
        n = int(input("Entrez le nombre de documents souhaité : "))
        resultats = moteur.search(mots_clefs, n)

        if resultats.empty:
            print("Aucun document trouvé.")
        else:
            print(resultats)

    except ValueError as e:
        print(e)

def main():
    corpus = preparer_corpus()

    if corpus is None:
        return

    if corpus.ndoc == 0:
        print("Le corpus ne contient aucun document.")
        return

    moteur = SearchEngine(corpus)

    while True:
        print("\n" + "=" * 50)
        print("MOTEUR DE RECHERCHE DOCUMENTAIRE")
        print("=" * 50)
        print("1. Afficher les informations du corpus")
        print("2. Rechercher un auteur")
        print("3. Afficher les statistiques textuelles")
        print("4. Rechercher des documents")
        print("5. Afficher les contextes d'un mot")
        print("6. Afficher le concordancier")
        print("7. Sauvegarder le corpus")
        print("0. Quitter")
        
        choix = input("\nVotre choix : ").strip()
        print("-" * 50)

        try:
            if choix == "1":
                print(corpus)

            elif choix == "2":
                rechercher_auteur(corpus)

            elif choix == "3":
                n = int(input("Nombre de mots à afficher : "))

                if n <= 0:
                    raise ValueError("Le nombre de mots doit être positif.")

                corpus.stats(n)

            elif choix == "4":
                rechercher_documents(moteur)

            elif choix == "5":
                mot = input("Mot recherché : ")
                n = int(input("Nombre de mots de contexte : "))

                for passage in corpus.search(mot, n):
                    print(passage)

            elif choix == "6":
                mot = input("Expression recherchée : ")
                n = int(input("Nombre de mots de contexte : "))

                print(corpus.concorde(mot, n))

            elif choix == "7":
                sauvegarder_corpus(corpus)

            elif choix == "0":
                print("Fin du programme.")
                break

            else:
                print("Choix invalide.")

        except (ValueError, re.error) as e:
            print(e)

def sauvegarder_corpus(corpus):
    confirmation = input(
        "Remplacer le corpus sauvegardé ? (o/n) : "
    ).strip().lower()

    if confirmation == "o":
        corpus.save("data/corpus.csv")
        print("Corpus sauvegardé avec succès.")
    else:
        print("Sauvegarde annulée.")

if __name__ == "__main__":
    main()