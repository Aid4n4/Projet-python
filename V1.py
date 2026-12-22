import pandas as pd              # pour manipuler le corpus sous forme de tableau
from Collecte import collecter_hacker_news, collecter_arxiv
from Author import construire_auteurs        # classe maison représentant un auteur
from Corpus import Corpus        # classe maison représentant l'ensemble du corpus

# PARTIE 1
# Question 1.1
hacker_news = collecter_hacker_news()
arxiv = collecter_arxiv(decalage=len(hacker_news))

id2doc = {**hacker_news, **arxiv}

# Vérifications : taille totale, premier et dernier document
print("Nombre de documents :", len(id2doc))
print("Premier document :", id2doc[1])
print("Dernier document :", id2doc[len(id2doc)])

# PARTIE 2
# Question 2.1
identifiant = []
texte = []
origine = []

for id, doc in id2doc.items():
    identifiant.append(id)
    texte.append(doc.texte)

    if doc.getType() == "Hacker News":
        origine.append("hackernews")
    elif doc.getType() == "Arxiv":
        origine.append("arxiv")

df = pd.DataFrame({
    "id": identifiant,
    "texte": texte,
    "origine": origine
})

# Question 2.2
# Sauvegarde en CSV avec tabulation comme séparateur (les textes contiennent des virgules)
# index=False : on n'écrit pas l'index de pandas dans le fichier
df.to_csv("data/corpus.csv", sep='\t', index=False)

# Question 2.3
# Rechargement du fichier : on vérifie que la sauvegarde est lisible
df = pd.read_csv("data/corpus.csv", sep='\t')
#print(df)

# PARTIE 3
# Question 3.1
# df.shape = (nombre de lignes, nombre de colonnes) ; [0] = nombre de documents
print(f"Le nombre de documents du corpus est de : {df.shape[0]}")

# Question 3.2
# Pour chaque texte : nombre de mots et de phrases
for i, ligne in enumerate(df["texte"]):
    mots = 0
    phrases = 0
    if "." in ligne:
        # On découpe le texte en phrases en coupant à chaque point
        ligne = ligne.split(".")
        for phrase in ligne:
            # strip() ignore les morceaux vides (ex. ce qui suit le dernier point)
            if phrase.strip():
                phrases += 1
                # split() sans argument découpe sur les espaces : on obtient la liste des mots
                phrase = phrase.split()
                mots += len(phrase)
        print(f"Document {i+1} : {mots} mots, {phrases} phrases")
    else:
        # Pas de point : on considère que le texte est une seule phrase
        ligne = ligne.split()
        mots += len(ligne)
        phrases += 1
        print(f"Document {i+1} : {mots} mots, {phrases} phrase")

# Question 3.3
# On ne garde que les documents d'au moins 20 caractères (masque booléen sur la colonne texte)
df = df[df["texte"].str.len() >= 20]
#print(df.shape[0])

# Question 3.4
# Concaténation de tous les textes en une seule chaîne, séparés par un espace
corpus = " ".join(df["texte"])
#print(corpus)

# TD4
# PARTIE 2
# Question 2.3
# Dictionnaire : nom d'un auteur -> objet Author (qui regroupe ses documents)
id2aut = construire_auteurs(id2doc)

# Question 2.4
# Interaction avec l'utilisateur : on demande un nom d'auteur
auteur = input("Veuillez saisir le nom d'un auteur : ")
if auteur in id2aut:
    # Affiche le nombre de documents de l'auteur et la taille moyenne de ses documents
    print(f"Nombre de documents : {id2aut[auteur].ndoc}\n{id2aut[auteur].taille_moyenne_doc()}")
else:
    print("Auteur inexistant")

# PARTIE 3
# Question 3.4
# Création du corpus à partir des auteurs et des documents
corpus_test = Corpus('Corpus_test', id2aut, id2doc)
print(corpus_test)
corpus_test.save()

corpus_test.load("data/Corpus_test.csv")
print(corpus_test)
