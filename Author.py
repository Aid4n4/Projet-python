import pandas as pd
from Document import ArxivDocument

# TD4 — Partie 2 : représentation d'un auteur et de ses productions.
class Author:

    # Question 2.1 — Un auteur est identifié par son nom.
    # Ses documents sont stockés dans un dictionnaire indexé par leur identifiant.
    def __init__(self, name):
        self.name = name
        self.ndoc = 0
        self.production = {}

    # Question 2.2 — Associer un document à l'auteur et incrémenter son compteur.
    def add(self, id, doc):
        self.ndoc += 1
        self.production[id] = doc

    # Fournir une représentation lisible de l'auteur avec les titres de ses productions.
    def __str__(self):
        titres = ', '.join([doc.titre for doc in self.production.values()])
        return f"Auteur(s) : {self.name}\nNombre de documents : {self.ndoc}\nProductions : {titres}"

    # Question 2.4 — Calculer la longueur moyenne des textes, en caractères.
    def taille_moyenne_doc(self):

        # Vérifier que l'auteur possède au moins un document pour éviter une division par zéro.
        if self.ndoc:
            somme = sum(len(doc.texte) for doc in self.production.values())

            # La division entière conserve uniquement la partie entière de la moyenne.
            return f"Taille moyenne des documents : {somme//self.ndoc} caractères"
        else:
            return f"Aucun document n'est écrit par cet auteur"

# Construire un index qui associe chaque nom d'auteur à son objet Author.
# Cet index permet de retrouver tous ses documents, y compris ceux dont il est coauteur.
def construire_auteurs(id2doc):
    id2aut = {}

    for id, document in id2doc.items():
        auteurs = []

        # Ignorer les auteurs principaux absents, vides ou représentés par NaN dans le CSV.
        if not pd.isna(document.auteur) and document.auteur:
            auteurs.append(document.auteur)

        # Pour Arxiv, ajouter les coauteurs afin que le document figure dans leurs productions.
        if isinstance(document, ArxivDocument):
            auteurs.extend(document.co_auteurs)

        # Réutiliser l'objet Author s'il existe déjà ; sinon le créer.
        # Chaque auteur est ainsi associé à l'ensemble de ses documents.
        for auteur in auteurs:
            if auteur in id2aut:
                id2aut[auteur].add(id, document)
            else:
                id2aut[auteur] = Author(auteur)
                id2aut[auteur].add(id, document)

    return id2aut