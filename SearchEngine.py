from scipy.sparse import csr_matrix
import numpy as np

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
