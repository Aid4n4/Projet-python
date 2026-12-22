from scipy.sparse import csr_matrix
import math 
import pandas as pd
from tqdm import tqdm

class SearchEngine:
    def __init__(self, corpus):
        self.corpus = corpus
        self.vocab = self.construire_vocab()
        self.mat_TF = self.construire_mat_TF()
        self.calculer_frequences()
        self.mat_TFxIDF = self.construire_mat_TFxIDF()
        self.normes_docs = self.calculer_normes()
        self.dates_docs = self.preparer_dates()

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
        for i, doc in enumerate(tqdm(self.corpus.id2doc.values(), desc="Construction de la matrice TF")):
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
        fm = self.mat_TF.sum(axis=0).A1
        fd = self.mat_TF.getnnz(axis=0)

        for mot in self.vocab:
            id_mot = self.vocab[mot]["id"]
            self.vocab[mot]["fm"] = int(fm[id_mot])
            self.vocab[mot]["fd"] = int(fd[id_mot])

    # Question 1.4
    def construire_mat_TFxIDF(self):
        N = self.corpus.ndoc # nombre de documents
        idf = []
        for mot in self.vocab:
            idf.append(math.log(N/self.vocab[mot]["fd"]))
        mat_TFxIDF = self.mat_TF.multiply(idf)
        return csr_matrix(mat_TFxIDF)

    # PARTIE 2
    def vecteur(self, mots_clefs):
        mots_clefs = self.corpus.nettoyer_texte(mots_clefs).split()
        vecteur = [0] * len(self.vocab)
        for mot in mots_clefs:
            if mot in self.vocab:
                id_mot = self.vocab[mot]["id"]
                vecteur[id_mot] += 1
        return vecteur

    def calculer_normes(self):
        sommes = self.mat_TFxIDF.multiply(self.mat_TFxIDF).sum(axis=1).A1
        normes = [math.sqrt(somme) for somme in sommes]
        return normes

    def search(self, mots_clefs, n, auteur=None, date_debut=None, date_fin=None, tri_date=False):

        if n <= 0:
            raise ValueError("Le nombre de documents doit être strictement positif.")

        if date_debut is not None and date_fin is not None and date_debut > date_fin:
            raise ValueError("La date de début doit être inférieure ou égale à la date de fin.")

        colonnes = ["Score", "Titre", "Auteur", "Date", "URL", "Texte"]

        requete_vide = not mots_clefs.strip()

        if requete_vide:
            if auteur is None and date_debut is None and date_fin is None:
                return pd.DataFrame(columns=colonnes)

        else:
            requete = self.vecteur(mots_clefs)
            norme_requete = math.sqrt(sum(v * v for v in requete))

            if norme_requete == 0:
                return pd.DataFrame(columns=colonnes)

            produit_scalaire = self.mat_TFxIDF.dot(requete)

        documents = list(self.corpus.id2doc.items())

        if auteur is not None:
            if auteur not in self.corpus.authors:
                return pd.DataFrame(columns=colonnes)

            productions = self.corpus.authors[auteur].production
        
        scores = {}
        dates = {}

        for i in range(self.corpus.ndoc):
            id_doc, doc = documents[i]

            # Recherche par similarité si la requête contient des mots-clés
            if not requete_vide:
                norme_doc = self.normes_docs[i]

                if norme_doc <= 0 or produit_scalaire[i] <= 0:
                    continue

            # Filtre par auteur
            if auteur is not None and id_doc not in productions:
                continue

            # Filtres et tri par date
            if date_debut is not None or date_fin is not None or tri_date or requete_vide:
                date_doc = self.dates_docs[i]

                if date_doc is None:
                    if date_debut is not None or date_fin is not None:
                        continue

                else:
                    if date_debut is not None and date_doc < date_debut:
                        continue

                    if date_fin is not None and date_doc > date_fin:
                        continue

                dates[i] = date_doc

            # Calcul du score
            if requete_vide:
                scores[i] = None
            else:
                scores[i] = produit_scalaire[i] / (norme_doc * norme_requete)

        # Classement des documents
        if tri_date or requete_vide:
            meilleurs = sorted(
                scores.items(),
                key=lambda x: (dates[x[0]] is None, dates[x[0]])
            )[:n]
        else:
            meilleurs = sorted(
                scores.items(),
                key=lambda x: x[1],
                reverse=True
            )[:n]

        lignes = []

        for id, score in meilleurs:
            _, doc = documents[id]

            lignes.append({
                "Score": score,
                "Titre": doc.titre,
                "Auteur": doc.auteur,
                "Date": doc.date,
                "URL": doc.url,
                "Texte": doc.texte
            })

        return pd.DataFrame(lignes, columns=colonnes)

    def preparer_dates(self):
        dates_converties = {}
        dates_docs = []

        for doc in self.corpus.id2doc.values():
            if doc.date not in dates_converties:
                date = pd.to_datetime(doc.date, errors="coerce")

                if pd.isna(date):
                    dates_converties[doc.date] = None
                else:
                    dates_converties[doc.date] = date.date()

            dates_docs.append(dates_converties[doc.date])

        return dates_docs