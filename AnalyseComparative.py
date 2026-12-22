from Chargement import charger_corpus_sauvegarde

# TD9, piste 1 : comparer les vocabulaires des deux sources du corpus sauvegardé.
corpus = charger_corpus_sauvegarde()

hacker_news = {}
arxiv = {}

# Séparer les documents selon leur source sans créer de nouveaux objets Corpus.
for id, doc in corpus.id2doc.items():
    if doc.getType() == "Hacker News":
        hacker_news[id] = doc
    elif doc.getType() == "Arxiv":
        arxiv[id] = doc

# Calculer le vocabulaire et les fréquences de chaque sous-corpus.
voc_hacker_news = corpus.construire_vocabulaire(hacker_news)
voc_arxiv = corpus.construire_vocabulaire(arxiv)

df_hacker_news = corpus.calculer_frequences(hacker_news)
df_arxiv = corpus.calculer_frequences(arxiv)

df_hacker_news = df_hacker_news.sort_values(by='Fréquence Mot', ascending=False)
df_arxiv = df_arxiv.sort_values(by='Fréquence Mot', ascending=False)

# Utiliser les ensembles pour calculer intersection et différences.
voc_hacker_news = set(voc_hacker_news)
voc_arxiv = set(voc_arxiv)

mots_communs = sorted(voc_hacker_news.intersection(voc_arxiv))
mots_specifiques_hacker_news = sorted(voc_hacker_news.difference(voc_arxiv))
mots_specifiques_arxiv = sorted(voc_arxiv.difference(voc_hacker_news))

# Normaliser par le total des occurrences pour comparer des corpus de tailles différentes.
total_mots_hacker_news = df_hacker_news["Fréquence Mot"].sum()
total_mots_arxiv = df_arxiv["Fréquence Mot"].sum()

df_hacker_news["Fréquence Relative (%)"] = (df_hacker_news["Fréquence Mot"] / total_mots_hacker_news * 100)
df_arxiv["Fréquence Relative (%)"] = (df_arxiv["Fréquence Mot"] / total_mots_arxiv * 100)

# Retourner les fréquences absolues et relatives du mot ainsi que sa catégorie.
def comparaison_mot(mot):
    if not mot.strip():
        raise ValueError("L'expression ne doit pas être vide.")
    
    # Uniformiser la saisie avant la comparaison.
    mot = mot.strip().lower()

    # La somme d'une sélection vide donne zéro lorsque le mot est absent.
    freq_hacker_news = sum(df_hacker_news[df_hacker_news["Mot"] == mot]["Fréquence Mot"])
    freq_arxiv = sum(df_arxiv[df_arxiv["Mot"] == mot]["Fréquence Mot"])

    freq_relative_hacker_news = sum(df_hacker_news[df_hacker_news["Mot"] == mot]["Fréquence Relative (%)"])
    freq_relative_arxiv = sum(df_arxiv[df_arxiv["Mot"] == mot]["Fréquence Relative (%)"])

    if mot in mots_communs:
        type_mot = "commun"
    elif mot in mots_specifiques_hacker_news:
        type_mot = "hacker news"
    elif mot in mots_specifiques_arxiv:
        type_mot = "arxiv"
    else:
        type_mot = "absent"

    return freq_hacker_news, freq_arxiv, freq_relative_hacker_news, freq_relative_arxiv, type_mot