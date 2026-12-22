import pandas as pd
import re
from Collecte import collecter_hacker_news, collecter_arxiv
from Author import construire_auteurs
from Document import Document
from Corpus import Corpus

# Centraliser la création du corpus et reconstruire l'index des auteurs à partir des documents.
def construire_corpus(nom, id2doc):
    id2aut = construire_auteurs(id2doc)

    corpus = Corpus(nom, id2aut, id2doc)

    # Le Singleton réutilise la même instance de Corpus.
    # Actualiser ses attributs permet de remplacer son contenu lors d'un changement de source.
    corpus.nom = nom
    corpus.id2doc = id2doc
    corpus.authors = id2aut
    corpus.ndoc = len(id2doc)
    corpus.naut = len(id2aut)

    # Invalider le texte concaténé pour que les recherches utilisent le nouveau corpus.
    corpus.texte_concatene = None

    return corpus

# Collecter les documents Hacker News et Arxiv à partir d'un même mot-clé.
def creer_corpus(nom, mot_clef="cats", nb_documents=50):
    hacker_news = collecter_hacker_news(mot_clef, nb_documents)

    # Décaler les identifiants Arxiv après ceux de Hacker News pour éviter les collisions.
    arxiv = collecter_arxiv(mot_clef, nb_documents, decalage=len(hacker_news))

    # Fusionner les documents des deux sources dans un seul dictionnaire.
    id2doc = {**hacker_news, **arxiv}

    return construire_corpus(nom, id2doc)

# TD8 — Partie 1 : construction du corpus des discours américains à partir du fichier CSV.
def charger_discours_US(fichier="data/discours_US.csv"):
    discours = pd.read_csv(fichier, sep="\t")

    id2doc = {}

    # Récupérer le texte et les métadonnées de chaque discours.
    for _, ligne in discours.iterrows():
        titre = ligne["descr"]
        auteur = ligne["speaker"]
        date = ligne["date"]
        url = ligne["link"]
        texte = ligne["text"]

        # Découper le discours sur les points, points d'exclamation et points d'interrogation.
        phrases = re.split(r"[.!?]+", texte)

        for phrase in phrases:
            phrase = phrase.strip()

            # Ignorer les segments vides obtenus lors du découpage.
            if not phrase:
                continue

            # Chaque phrase devient un document unique qui conserve les métadonnées du discours.
            id2doc[len(id2doc)] = Document(titre, auteur, date, url, phrase)

    return construire_corpus("Discours US", id2doc)

# Charger le corpus sauvegardé sans effectuer de nouvelles requêtes aux API.
def charger_corpus_sauvegarde(fichier="data/corpus.csv"):
    corpus = Corpus("corpus")
    corpus.load(fichier)

    # Réinitialiser le nom du corpus, car le Singleton peut avoir été utilisé pour une autre source.
    corpus.nom = "corpus"

    return corpus