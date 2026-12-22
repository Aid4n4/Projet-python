from scipy.sparse import csr_matrix
import math
import pandas as pd
from tqdm import tqdm

# TD7 — Moteur de recherche documentaire fondé sur le TF-IDF et la similarité cosinus.
class SearchEngine:

    # Initialiser les structures nécessaires au moteur une seule fois pour le corpus courant.
    def __init__(self, corpus):
        self.corpus = corpus

        # Construire le vocabulaire indexé, les matrices et les fréquences des mots.
        self.vocab = self.construire_vocab()
        self.mat_TF = self.construire_mat_TF()
        self.calculer_frequences()
        self.mat_TFxIDF = self.construire_mat_TFxIDF()

        # Précalculer les normes et les dates afin de les réutiliser à chaque recherche.
        self.normes_docs = self.calculer_normes()
        self.dates_docs = self.preparer_dates()

    # TD7 — Partie 1 : construction du vocabulaire et des matrices TF et TF-IDF.
    # Question 1.1 — Attribuer un identifiant à chaque mot et initialiser ses deux fréquences.
    def construire_vocab(self):
        vocab = {}
        vocabulaire = self.corpus.construire_vocabulaire()

        # Le tri garantit un ordre déterministe des mots dans la matrice.
        vocabulaire = sorted(vocabulaire)

        # id correspond à la colonne du mot ; fm et fd seront calculées à partir de la matrice TF.
        for i, mot in enumerate(vocabulaire):
            vocab[mot] = {"id": i, "fm": 0, "fd": 0}
        return vocab

    # Question 1.2 — Construire la matrice TF contenant les fréquences des mots dans chaque document.
    def construire_mat_TF(self):

        # Chaque cellule non nulle est représentée par son numéro de ligne, de colonne et sa valeur.
        lignes, colonnes, valeurs = [], [], []

        # Chaque ligne correspond à un document ; tqdm affiche la progression de la construction.
        for i, doc in enumerate(tqdm(self.corpus.id2doc.values(), desc="Construction de la matrice TF")):
            texte = self.corpus.nettoyer_texte(doc.texte).split()

            # Compter les occurrences de chaque mot dans le document nettoyé.
            frequence = {}
            for mot in texte:
                if mot in frequence:
                    frequence[mot] += 1
                else:
                    frequence[mot] = 1

            # Enregistrer uniquement les mots présents dans le document pour éviter de stocker les zéros.
            for mot in frequence:
                lignes.append(i)
                colonnes.append(self.vocab[mot]["id"])
                valeurs.append(frequence[mot])

        # La matrice creuse CSR possède une ligne par document et une colonne par mot du vocabulaire.
        mat_TF = csr_matrix((valeurs, (lignes, colonnes)), shape=(len(self.corpus.id2doc), len(self.vocab)))
        return mat_TF

    # Question 1.3 — Calculer la fréquence totale et la fréquence documentaire de chaque mot.
    def calculer_frequences(self):

        # La somme de chaque colonne donne le nombre total d'occurrences ; A1 renvoie un tableau à une dimension.
        fm = self.mat_TF.sum(axis=0).A1

        # Le nombre de cellules non nulles de chaque colonne donne le nombre de documents contenant le mot.
        fd = self.mat_TF.getnnz(axis=0)

        # Reporter ces résultats dans le vocabulaire en utilisant l'identifiant de chaque mot.
        for mot in self.vocab:
            id_mot = self.vocab[mot]["id"]
            self.vocab[mot]["fm"] = int(fm[id_mot])
            self.vocab[mot]["fd"] = int(fd[id_mot])

    # Question 1.4 — Pondérer les fréquences TF par l'inverse de la fréquence documentaire (IDF).
    def construire_mat_TFxIDF(self):
        N = self.corpus.ndoc

        # IDF = log(N / fd), avec N le nombre de documents et fd le nombre de documents contenant le mot.
        # Cette pondération réduit l'importance des mots présents dans une grande partie du corpus.
        idf = []
        for mot in self.vocab:
            idf.append(math.log(N/self.vocab[mot]["fd"]))

        # Multiplier chaque colonne de la matrice TF par le poids IDF correspondant.
        mat_TFxIDF = self.mat_TF.multiply(idf)
        return csr_matrix(mat_TFxIDF)

    # TD7 — Partie 2 : vectorisation des requêtes et classement des documents.
    # Représenter la requête par un vecteur de fréquences utilisant les identifiants du vocabulaire.
    def vecteur(self, mots_clefs):
        mots_clefs = self.corpus.nettoyer_texte(mots_clefs).split()

        # Le vecteur contient une valeur par mot du vocabulaire, initialement nulle.
        vecteur = [0] * len(self.vocab)

        # Ignorer les mots inconnus et compter les occurrences des mots présents dans le vocabulaire.
        for mot in mots_clefs:
            if mot in self.vocab:
                id_mot = self.vocab[mot]["id"]
                vecteur[id_mot] += 1
        return vecteur

    # Calculer les normes euclidiennes des documents pour éviter de les recalculer à chaque requête.
    def calculer_normes(self):

        # Élever les coefficients TF-IDF au carré, puis additionner ceux de chaque ligne.
        sommes = self.mat_TFxIDF.multiply(self.mat_TFxIDF).sum(axis=1).A1

        # La norme de chaque document est la racine carrée de cette somme.
        normes = [math.sqrt(somme) for somme in sommes]
        return normes

    # Rechercher les documents les plus pertinents et appliquer les filtres et le tri ajoutés au TD8.
    def search(self, mots_clefs, n, auteur=None, date_debut=None, date_fin=None, tri_date=False):

        # Vérifier la validité du nombre de résultats et de l'intervalle de dates.
        if n <= 0:
            raise ValueError("Le nombre de documents doit être strictement positif.")

        if date_debut is not None and date_fin is not None and date_debut > date_fin:
            raise ValueError("La date de début doit être inférieure ou égale à la date de fin.")

        # Définir les colonnes du résultat, y compris lorsque la recherche ne retourne aucun document.
        colonnes = ["Score", "Titre", "Auteur", "Date", "URL", "Texte"]

        # Une requête vide est autorisée seulement si un filtre d'auteur ou de date est renseigné.
        requete_vide = not mots_clefs.strip()

        if requete_vide:
            if auteur is None and date_debut is None and date_fin is None:
                return pd.DataFrame(columns=colonnes)

        else:

            # Construire le vecteur de fréquences de la requête et calculer sa norme.
            requete = self.vecteur(mots_clefs)
            norme_requete = math.sqrt(sum(v * v for v in requete))

            # Une norme nulle signifie que la requête ne contient aucun mot connu du vocabulaire.
            if norme_requete == 0:
                return pd.DataFrame(columns=colonnes)

            # Calculer tous les produits scalaires en une opération matricielle, sans boucle sur les documents.
            produit_scalaire = self.mat_TFxIDF.dot(requete)

        # Conserver les identifiants réels des documents : leur position dans la matrice peut être différente.
        documents = list(self.corpus.id2doc.items())

        if auteur is not None:
            if auteur not in self.corpus.authors:
                return pd.DataFrame(columns=colonnes)

            # Récupérer les productions de l'auteur, qu'il soit auteur principal ou coauteur.
            productions = self.corpus.authors[auteur].production

        # Mémoriser les scores et les dates des documents retenus, indexés par leur position dans la matrice.
        scores = {}
        dates = {}

        for i in range(self.corpus.ndoc):
            id_doc, doc = documents[i]

            # Écarter les documents de norme nulle ou ne partageant aucun poids positif avec la requête.
            if not requete_vide:
                norme_doc = self.normes_docs[i]

                if norme_doc <= 0 or produit_scalaire[i] <= 0:
                    continue

            # Vérifier que le document appartient aux productions de l'auteur sélectionné.
            if auteur is not None and id_doc not in productions:
                continue

            # Consulter les dates précalculées lorsque le filtrage ou le classement en a besoin.
            if date_debut is not None or date_fin is not None or tri_date or requete_vide:
                date_doc = self.dates_docs[i]

                # Une date inconnue exclut le document uniquement si une borne de dates est imposée.
                if date_doc is None:
                    if date_debut is not None or date_fin is not None:
                        continue

                # Les documents dont la date est hors de l'intervalle inclusif sont ignorés.
                else:
                    if date_debut is not None and date_doc < date_debut:
                        continue

                    if date_fin is not None and date_doc > date_fin:
                        continue

                dates[i] = date_doc

            # Sans mot-clé, aucun score de pertinence n'est calculé.
            if requete_vide:
                scores[i] = None
            else:

                # Diviser le produit scalaire par le produit des normes pour obtenir la similarité cosinus.
                scores[i] = produit_scalaire[i] / (norme_doc * norme_requete)

        # Trier par date si le tri chronologique est choisi ou si la requête ne contient aucun mot-clé.
        # Les dates inconnues sont placées à la fin ; [:n] limite la quantité de résultats.
        if tri_date or requete_vide:
            meilleurs = sorted(
                scores.items(),
                key=lambda x: (dates[x[0]] is None, dates[x[0]])
            )[:n]

        # Sinon, classer les documents par score de pertinence décroissant.
        else:
            meilleurs = sorted(
                scores.items(),
                key=lambda x: x[1],
                reverse=True
            )[:n]

        # Construire le tableau final en récupérant les informations de chaque document retenu.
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

    # TD8 — Précalculer les dates des documents pour accélérer le filtrage et le tri chronologique.
    def preparer_dates(self):

        # Le dictionnaire met en cache les conversions ; la liste respecte l'ordre des documents dans la matrice.
        dates_converties = {}
        dates_docs = []

        for doc in self.corpus.id2doc.values():

            # Plusieurs documents peuvent partager une même date, notamment les extraits d'un discours.
            if doc.date not in dates_converties:

                # errors='coerce' convertit les dates non interprétables en NaT.
                date = pd.to_datetime(doc.date, errors="coerce")

                # Une date invalide est mémorisée comme None ; date() conserve uniquement le jour calendaire.
                if pd.isna(date):
                    dates_converties[doc.date] = None
                else:
                    dates_converties[doc.date] = date.date()

            # Ajouter la date convertie (éventuellement None) à la position du document.
            dates_docs.append(dates_converties[doc.date])

        return dates_docs