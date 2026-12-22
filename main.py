import re
from Chargement import creer_corpus, charger_corpus_sauvegarde
from SearchEngine import SearchEngine

# Préparer le corpus — Proposer le chargement d'un corpus sauvegardé ou une nouvelle collecte.
def preparer_corpus():
    while True:
        print("\n1. Charger le corpus existant")
        print("2. Collecter de nouveaux documents")
        print("0. Quitter")

        # strip() retire les espaces éventuels autour de la saisie.
        choix = input("Votre choix : ").strip()

        # Le chargement du fichier existant évite de solliciter à nouveau les API.
        if choix == "1":
            return charger_corpus_sauvegarde()

        elif choix == "2":
            mot_clef = input("Mot-clé de collecte : ").strip()

            # Une collecte nécessite un mot-clé non vide ; continue ramène au menu initial.
            if not mot_clef:
                print("Le mot-clé ne doit pas être vide.")
                continue

            # Vérifier que le nombre de documents demandé par source est un entier positif.
            try:
                nb_documents = int(input("Nombre de documents par source : "))

                if nb_documents <= 0:
                    raise ValueError

            except ValueError:
                print("Veuillez saisir un entier strictement positif.")
                continue

            # Collecter les documents des deux sources et construire le corpus correspondant.
            corpus = creer_corpus("Corpus_collecte", mot_clef, nb_documents)
            return corpus

        # None indique que l'utilisateur souhaite quitter avant de créer le moteur.
        elif choix == "0":
            return None

        else:
            print("Choix invalide.")

# Rechercher un auteur — Afficher ses productions et la taille moyenne de ses documents.
def rechercher_auteur(corpus):
    auteur = input("Veuillez saisir le nom d'un auteur : ").strip()

    # Le dictionnaire des auteurs associe chaque nom à son objet Author.
    if auteur in corpus.authors:
        print(corpus.authors[auteur])
        print(corpus.authors[auteur].taille_moyenne_doc())
    else:
        print("Auteur inexistant.")

# Rechercher des documents — Transmettre la requête au moteur et afficher ses résultats.
def rechercher_documents(moteur):
    mots_clefs = input("Entrez les mots-clés de votre recherche : ").strip()

    # En l'absence de filtres dans ce menu, la recherche nécessite des mots-clés.
    if not mots_clefs:
        print("La recherche ne doit pas être vide.")
        return

    try:

        # Convertir la saisie en entier avant d'appeler le moteur avec la limite demandée.
        n = int(input("Entrez le nombre de documents souhaité : "))
        resultats = moteur.search(mots_clefs, n)

        # Un DataFrame vide signifie qu'aucun document ne correspond à la requête.
        if resultats.empty:
            print("Aucun document trouvé.")
        else:
            print(resultats)

    # Afficher les erreurs de saisie ou de validation sans interrompre le programme.
    except ValueError as e:
        print(e)

# Menu principal — Donner accès aux fonctionnalités du corpus et du moteur de recherche.
def main():
    corpus = preparer_corpus()

    # Arrêter le programme si l'utilisateur a choisi de quitter le menu initial.
    if corpus is None:
        return

    # Ne pas construire le moteur si aucun document n'a été chargé.
    if corpus.ndoc == 0:
        print("Le corpus ne contient aucun document.")
        return

    # Construire le moteur une seule fois pour réutiliser son vocabulaire et ses matrices.
    moteur = SearchEngine(corpus)

    # Le menu est réaffiché après chaque action jusqu'au choix de quitter.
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

        # Chaque choix appelle la fonctionnalité correspondante.
        try:
            if choix == "1":
                print(corpus)

            elif choix == "2":
                rechercher_auteur(corpus)

            elif choix == "3":
                n = int(input("Nombre de mots à afficher : "))

                if n <= 0:
                    raise ValueError("Le nombre de mots doit être positif.")

                # Afficher le nombre de mots distincts et les n mots les plus fréquents.
                corpus.stats(n)

            elif choix == "4":
                rechercher_documents(moteur)

            elif choix == "5":
                mot = input("Mot recherché : ")
                n = int(input("Nombre de mots de contexte : "))

                # Afficher chaque occurrence avec les mots qui l'entourent.
                for passage in corpus.search(mot, n):
                    print(passage)

            elif choix == "6":
                mot = input("Expression recherchée : ")
                n = int(input("Nombre de mots de contexte : "))

                # Le concordancier présente le motif et ses contextes dans un tableau.
                print(corpus.concorde(mot, n))

            elif choix == "7":
                sauvegarder_corpus(corpus)

            elif choix == "0":
                print("Fin du programme.")
                break

            else:
                print("Choix invalide.")

        # ValueError et re.error permettent de gérer les saisies ou expressions invalides sans quitter le menu.
        except (ValueError, re.error) as e:
            print(e)

# Sauvegarder le corpus — Demander une confirmation avant de remplacer le fichier existant.
def sauvegarder_corpus(corpus):
    confirmation = input(
        "Remplacer le corpus sauvegardé ? (o/n) : "
    ).strip().lower()

    # Seule la réponse o autorise l'écriture du corpus dans le fichier commun.
    if confirmation == "o":
        corpus.save("data/corpus.csv")
        print("Corpus sauvegardé avec succès.")
    else:
        print("Sauvegarde annulée.")

# Lancer le menu uniquement lors de l'exécution directe du fichier, et non lors d'un import.
if __name__ == "__main__":
    main()