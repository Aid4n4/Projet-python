from Collecte import collecter_hacker_news, collecter_arxiv
from Author import construire_auteurs
from Corpus import Corpus

from Collecte import collecter_hacker_news, collecter_arxiv
from Author import construire_auteurs
from Corpus import Corpus


def creer_corpus(nom, mot_clef="cats", nb_documents=50):
    hacker_news = collecter_hacker_news(mot_clef, nb_documents)
    arxiv = collecter_arxiv(mot_clef, nb_documents, decalage=len(hacker_news))

    id2doc = {**hacker_news, **arxiv}
    id2aut = construire_auteurs(id2doc)

    corpus = Corpus(nom, id2aut, id2doc)

    # Actualisation des attributs en cas d'existence du Singleton
    corpus.nom = nom
    corpus.id2doc = id2doc
    corpus.authors = id2aut
    corpus.ndoc = len(id2doc)
    corpus.naut = len(id2aut)
    corpus.texte_concatene = None

    return corpus