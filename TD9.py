from Corpus import Corpus

corpus = Corpus("corpus")

corpus.load("Corpus_test.csv")

hacker_news = {}
arxiv = {}

for id, doc in corpus.id2doc.items():
    if doc.getType() == "Hacker News":
        hacker_news[id] = doc
    elif doc.getType() == "Arxiv":
        arxiv[id] = doc

voc_hacker_news = corpus.construire_vocabulaire(hacker_news)
voc_arxiv = corpus.construire_vocabulaire(arxiv)

df_hacker_news = corpus.calculer_frequences(hacker_news)
df_arxiv = corpus.calculer_frequences(arxiv)

df_hacker_news = df_hacker_news.sort_values(by='Fréquence Mot', ascending=False)
df_arxiv = df_arxiv.sort_values(by='Fréquence Mot', ascending=False)

voc_hacker_news = set(voc_hacker_news)
voc_arxiv = set(voc_arxiv)

mots_communs = sorted(voc_hacker_news.intersection(voc_arxiv))
mots_specifiques_hacker_news = sorted(voc_hacker_news.difference(voc_arxiv))
mots_specifiques_arxiv = sorted(voc_arxiv.difference(voc_hacker_news))
