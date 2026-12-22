import pandas as pd              # pour manipuler le corpus sous forme de tableau
from Collecte import collecter_hacker_news, collecter_arxiv
from Author import construire_auteurs        # classe maison représentant un auteur
from Corpus import Corpus        # classe maison représentant l'ensemble du corpus
from SearchEngine import SearchEngine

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

# TD6
# PARTIE 1
# Question 1.1
#print(corpus_test.search("cats", 3)[:5])
#print(corpus_test.concorde("cats", 3).head().to_string())

#print("Search :", len(corpus_test.search("cats", 3)))
#print("Concorde :", len(corpus_test.concorde("cats", 3)))

# PARTIE 2
#corpus_test.stats(5)

# Question 2.1
#texte_test = 'Discover <a href="https://example.com" rel="nofollow">cats</a> and <i>dogs</i>.'

#print("Texte original :", texte_test)
#print("Texte nettoyé :", corpus_test.supprimer_balises(texte_test))

# Question 2.2
#texte_nettoyer = "<p>I have 3 CATS!</p>\nThey are adorable."

#print("Texte original :", texte_nettoyer)
#print("Texte nettoyé :", corpus_test.nettoyer_texte(texte_nettoyer))

# Question 2.3
#vocabulaire = corpus_test.construire_vocabulaire()

#print("Nombre de mots différents :", len(vocabulaire))
#print("Extrait du vocabulaire :", list(vocabulaire.items())[:10])
#print("Présence du mot cats :", "cats" in vocabulaire)

# Question 2.4 et 2.5
#freq = corpus_test.calculer_frequences()

#print(freq.head(10))
#print("Nombre de mots différents :", len(freq))
#print("Nombre total de mots :", freq["Fréquence Mot"].sum())
#print(freq[freq["Mot"] == "cats"])

# TD7
# PARTIE 1
# Question 1.1
moteur = SearchEngine(corpus_test)
vocab = moteur.vocab

print("Nombre de mots différents :", len(vocab))
print("Premiers mots :", list(vocab.items())[:5])
print("Derniers mots :", list(vocab.items())[-5:])
print("Informations sur cats :", vocab["cats"])

# Question 1.2
#print("Dimensions de la matrice :", moteur.mat_TF.shape)
#print("Nombre total de mots :", moteur.mat_TF.sum())
#print("Nombre de cellules non nulles :", moteur.mat_TF.nnz)

id_cats = moteur.vocab["cats"]["id"]

#print("Nombre d'occurrences de cats :", moteur.mat_TF[:, id_cats].sum())
#print("Nombre de documents contenant cats :", moteur.mat_TF[:, id_cats].count_nonzero())

# Question 1.3
#print("cats :", moteur.vocab["cats"])
#print("cat :", moteur.vocab["cat"])
#print("the :", moteur.vocab["the"])

#print("Nombre total de mots :", sum(info["fm"] for info in moteur.vocab.values()))

# Question 1.4
#print(moteur.mat_TF.shape)
#print(moteur.mat_TFxIDF.shape)

#print("TF :")
#print(moteur.mat_TF[:, id_cats].toarray().flatten())

#print("TF-IDF :")
#print(moteur.mat_TFxIDF[:, id_cats].toarray().flatten())

# PARTIE 2
mots_clefs = input("Entrez les mots-clés de votre recherche : ")

try:
    n = int(input("Entrez le nombre de documents souhaité : "))
    resultats = moteur.search(mots_clefs, n)

    if resultats.empty:
        print("Aucun document trouvé.")
    else:
        print(resultats)

except ValueError as e:
    print(e)