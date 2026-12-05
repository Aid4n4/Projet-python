from scipy.sparse import csr_matrix
import math 
import pandas as pd

class SearchEngine:
    def __init__(self, corpus):
        self.corpus = corpus
        self.vocab = self.construire_vocab()
        self.mat_TF = self.construire_mat_TF()
        self.calculer_frequences()

    # TD7
    # PARTIE 1
    # Question 1.1
    def construire_vocab(self):
        vocab = {}
        vocabulaire = self.corpus.construire_vocabulaire()
        vocabulaire = sorted(vocabulaire)
        for i, mot in enumerate(vocabulaire):
            vocab[mot] = {"id": i, "fm": 0, "fd": 0}
        return vocab

    # Question 1.2
    def construire_mat_TF(self):
        lignes, colonnes, valeurs = [], [], []
        for i, doc in enumerate(self.corpus.id2doc.values()):
            texte = self.corpus.nettoyer_texte(doc.texte).split()
            frequence = {}
            for mot in texte:
                if mot in frequence:
                    frequence[mot] += 1 
                else:
                    frequence[mot] = 1
            for mot in frequence:
                lignes.append(i)
                colonnes.append(self.vocab[mot]["id"])
                valeurs.append(frequence[mot])
        mat_TF = csr_matrix((valeurs, (lignes, colonnes)), shape=(len(self.corpus.id2doc), len(self.vocab)))
        return mat_TF

    # Question 1.3
    def calculer_frequences(self):
        for mot in self.vocab:
            id_mot = self.vocab[mot]["id"]
            self.vocab[mot]["fm"] = int(self.mat_TF[:, id_mot].sum())
            self.vocab[mot]["fd"] = self.mat_TF[:, id_mot].nnz

    # Question 1.4
    def construire_mat_TFxIDF(self):
        N = len(self.corpus.id2doc) #nombre de documents

        #fd de chaque mot, rangé par id de colonne
        fd_par_id = {}
        for mot, infos in self.vocab.items():
            fd_par_id[infos["id"]] = infos["fd"]

        coo = self.mat_TF.tocoo()
        lignes, colonnes, valeurs = [], [], []
        for i, j, tf in zip(coo.row, coo.col, coo.data):
            idf = math.log(N / fd_par_id[j]) #IDF du mot de la colonne j
            lignes.append(i)
            colonnes.append(j)
            valeurs.append(tf * idf) 

        return csr_matrix((valeurs, (lignes, colonnes)), shape=self.mat_TF.shape)

    
    # Partie 2
    # Question 2.1
    def vecteur_requete(self, mots_clefs):
        mots = self.corpus.nettoyer_texte(mots_clefs).split()
        requete = {}            #id du mot -> nombre d'occurrences dans la requête
        for mot in mots:
            if mot in self.vocab:       #on ignore les mots inconnus
                j = self.vocab[mot]["id"]
                requete[j] = requete.get(j, 0) + 1
        return requete

    #Question 2.2
    def search(self, mots_clefs, n):
        requete = self.vecteur_requete(mots_clefs)
        norme_requete = math.sqrt(sum(v * v for v in requete.values()))

        produits = {} #numéro de document -> produit scalaire avec la requête
        normes2 = {} #numéro de document -> somme du carré et de ses valeurs
        coo = self.mat_TFxIDF.tocoo()
        for i, j, v in zip(coo.row, coo.col, coo.data):
            normes2[i] = normes2.get(i, 0) + v * v
            if j in requete:
                produits[i] = produits.get(i, 0) + v * requete[j]

        scores = {}
        for i, produit in produits.items():
            if normes2[i] > 0:
                scores[i] = produit / (math.sqrt(normes2[i]) * norme_requete)

        #Tri décroissant sur le score, on garde les n meilleurs
        meilleurs = sorted(scores.items(), key=lambda x: x[1], reverse=True)[:n]

        documents = list(self.corpus.id2doc.values()) #même ordre que les lignes de la matrice
        lignes = []
        for i, score in meilleurs:
            doc = documents[i]
            lignes.append({"score": score, "titre": doc.titre, "auteur": doc.auteur, "date": doc.date, "url": doc.url})
        return pd.DataFrame(lignes)


        
