import pandas as pd
import re
from Collecte import collecter_hacker_news, collecter_arxiv
from Author import construire_auteurs
from Document import Document
from Corpus import Corpus

def construire_corpus(nom, id2doc):
    id2aut = construire_auteurs(id2doc)

    corpus = Corpus(nom, id2aut, id2doc)

    # Actualisation des attributs du Singleton
    corpus.nom = nom
    corpus.id2doc = id2doc
    corpus.authors = id2aut
    corpus.ndoc = len(id2doc)
    corpus.naut = len(id2aut)
    corpus.texte_concatene = None

    return corpus

def creer_corpus(nom, mot_clef="cats", nb_documents=50):
    hacker_news = collecter_hacker_news(mot_clef, nb_documents)
    arxiv = collecter_arxiv(mot_clef, nb_documents, decalage=len(hacker_news))

    id2doc = {**hacker_news, **arxiv}

    return construire_corpus(nom, id2doc)

def charger_discours_US(fichier="data/discours_US.csv"):
    discours = pd.read_csv(fichier, sep="\t")

    id2doc = {}

    for index, ligne in discours.iterrows():
        titre = ligne["descr"]
        auteur = ligne["speaker"]
        date = ligne["date"]
        url = ligne["link"]
        texte = ligne["text"]

        phrases = re.split(r"[.!?]+", texte)

        for phrase in phrases:
            phrase = phrase.strip()

            if not phrase:
                continue

            id2doc[len(id2doc)] = Document(titre, auteur, date, url, phrase)

    return construire_corpus("Discours US", id2doc)

def charger_corpus_sauvegarde(fichier="data/corpus.csv"):
    corpus = Corpus("corpus")
    corpus.load(fichier)
    corpus.nom = "corpus"

    return corpus