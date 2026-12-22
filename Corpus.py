import pandas as pd               # pour sauvegarder/charger le corpus sous forme de tableau (CSV)
from Document import Document, HackerNewsDocument, ArxivDocument     # pour recréer des objets Document lors du chargement
from Author import construire_auteurs        # pour recréer des objets Author lors du chargement
import re

# PARTIE 3
# Classe qui représente l'ensemble des documents et des auteurs
class Corpus:
    _instance = None
    
    def __new__(cls, *args, **kwargs):
        if cls._instance is None:
            cls._instance = super().__new__(cls)
        return cls._instance

    def __init__(self, nom, authors=None, id2doc=None):
        if not hasattr(self, '_initialise'):
            self.nom = nom
            self.authors = authors if authors is not None else {}
            self.id2doc = id2doc if id2doc is not None else {}
            self.ndoc = len(self.id2doc)
            self.naut = len(self.authors)
            self._initialise = True
            self.texte_concatene = None

    # Question 3.2
    # Affiche les ndoc premiers documents triés par date croissante
    def afficher_par_date(self, ndoc):
    # Conversion des dates, une seule fois par date distincte
        dates_converties = {}

        def cle_date(doc):
            if doc.date not in dates_converties:
                date_doc = pd.to_datetime(
                    doc.date,
                    errors="coerce",
                    utc=True
                )

                if pd.isna(date_doc):
                    dates_converties[doc.date] = None
                else:
                    dates_converties[doc.date] = date_doc

            date_doc = dates_converties[doc.date]

            # Les dates invalides sont placées à la fin
            return date_doc is None, date_doc

        # Tri selon les dates converties plutôt que leur texte
        documents = sorted(
            self.id2doc.values(),
            key=cle_date
        )

        for i, doc in enumerate(documents[:ndoc]):
            print(f"{i+1} - [{doc.getType()}] {doc}")

    # Même principe, mais trié par ordre alphabétique des titres
    def afficher_par_titre(self, ndoc):
        documents = sorted(self.id2doc.values(), key=lambda doc: doc.titre)
        for i, doc in enumerate(documents[:ndoc]):
            print(f"{i+1} - [{doc.getType()}] {doc}")

    # Représentation du corpus, utilisée par print(corpus)
    # (Corpus n'a pas de __str__, Python se rabat donc sur __repr__)
    def __repr__(self):
        return f"Nom : {self.nom}\nNombre de documents : {self.ndoc}\nNombre d'auteurs : {self.naut}"

    def construire_dataframe(self):
        identifiant = []
        texte = []
        origine = []

        for id, doc in self.id2doc.items():
            identifiant.append(id)
            texte.append(doc.texte)

            if doc.getType() == "Hacker News":
                origine.append("hackernews")
            elif doc.getType() == "Arxiv":
                origine.append("arxiv")
            else:
                origine.append(doc.getType())

        return pd.DataFrame({
            "id": identifiant,
            "texte": texte,
            "origine": origine
        })

    def filtrer_documents(self, taille_min=20):
        documents = {}

        for id, doc in self.id2doc.items():
            if len(doc.texte) >= taille_min:
                documents[id] = doc

        return documents      

    # Question 3.3
    # Sauvegarde le corpus dans un fichier CSV
    def save(self, fichier=None):
        # On construit une liste de dictionnaires : un dictionnaire par document
        donnees = []
        for id, doc in self.id2doc.items():
            ligne = {
                "id": id,
                "titre": doc.titre,
                "auteur": doc.auteur,
                "date": doc.date,
                "url": doc.url,
                "texte": doc.texte,
                "type": doc.getType()
            }
            if isinstance(doc, HackerNewsDocument):
                ligne["score"] = doc.score
                ligne["nb_commentaires"] = doc.nb_commentaires
            elif isinstance(doc, ArxivDocument):
                ligne["co_auteurs"] = ','.join(doc.co_auteurs)
            donnees.append(ligne)
        # Chaque dictionnaire devient une ligne du DataFrame, chaque clef une colonne
        df = pd.DataFrame(donnees)
        # Séparateur tabulation (comme dans le script principal), sans écrire l'index de pandas
        if fichier is None:
            fichier = f"data/{self.nom}.csv"

        df.to_csv(fichier, sep='\t', index=False)

    # Recharge un corpus depuis un fichier CSV créé par save()
    def load(self, fichier):
        df = pd.read_csv(fichier, sep='\t')
        # Reconstruction du dictionnaire id -> Document
        id2doc = {}
        # iterrows() parcourt le DataFrame ligne par ligne ; "_" est l'index, qu'on n'utilise pas
        for _, ligne in df.iterrows():
            id = int(ligne['id'])   # pandas peut renvoyer un type numpy : on convertit en int Python
            titre = ligne['titre']
            auteur = ligne['auteur']
            date = ligne['date']
            url = ligne['url']
            texte = ligne['texte']
            # Vérifier si le document est un document Hacker News ou arXiv
            if ligne['type'] == "Hacker News":
                id2doc[id] = HackerNewsDocument(titre, auteur, date, url, texte, int(ligne['score']), int(ligne['nb_commentaires']))
            elif ligne['type'] == "Arxiv":
                co_auteurs = [] if pd.isna(ligne['co_auteurs']) else ligne['co_auteurs'].split(',')
                id2doc[id] = ArxivDocument(titre, auteur, co_auteurs, date, url, texte)
            else:
                id2doc[id] = Document(titre, auteur, date, url, texte)

        # Reconstruction du dictionnaire des auteurs
        authors = construire_auteurs(id2doc)

        # On met à jour l'objet courant avec les données chargées
        self.id2doc = id2doc
        self.authors = authors
        # Les compteurs doivent être recalculés, sinon ils garderaient les anciennes valeurs
        self.ndoc = len(self.id2doc)
        self.naut = len(self.authors)
        self.texte_concatene = None

    # TD6
    # PARTIE 1
    # Question 1.1
    def concatener_texte(self):
        if self.texte_concatene is None:
            self.texte_concatene = " ".join(doc.texte for doc in self.id2doc.values())

    def search(self, mot_clef, nb_mots=5):
        if not mot_clef.strip():
            raise ValueError("Le mot-clé ne doit pas être vide.")
        if nb_mots < 0:
            raise ValueError("Le nombre de mots doit être positif ou nul.")

        self.concatener_texte()
        mot_clef = re.escape(mot_clef)
        passages = []

        mots = list(re.finditer(r"\w+", self.texte_concatene))
        correspondances = re.finditer(rf"(?<!\w){mot_clef}(?!\w)", self.texte_concatene, re.IGNORECASE)

        gauche = 0
        droite = 0

        for match in correspondances:
            while gauche < len(mots) and mots[gauche].end() <= match.start():
                gauche += 1

            while droite < len(mots) and mots[droite].start() < match.end():
                droite += 1

            mots_gauche = mots[max(0, gauche - nb_mots):gauche]
            mots_droit = mots[droite:droite + nb_mots]

            contexte_gauche = " ".join(mot.group() for mot in mots_gauche)
            contexte_droit = " ".join(mot.group() for mot in mots_droit)

            motif = match.group()
            passage = f"{contexte_gauche} {motif} {contexte_droit}"
            passages.append(passage.strip())

        return passages

    # Question 1.2
    def concorde(self, mot_clef, nb_mots):
        if not mot_clef.strip():
            raise ValueError("L'expression ne doit pas être vide.")
        if nb_mots < 0:
            raise ValueError("Le nombre de mots doit être positif ou nul.")

        self.concatener_texte()

        gauche, motif, droite = [], [], []

        mots = list(re.finditer(r"\w+", self.texte_concatene))
        correspondances = re.finditer(rf"\b(?:{mot_clef})\b", self.texte_concatene, re.IGNORECASE)

        i_gauche = 0
        i_droite = 0

        for match in correspondances:
            while i_gauche < len(mots) and mots[i_gauche].end() <= match.start():
                i_gauche += 1

            while i_droite < len(mots) and mots[i_droite].start() < match.end():
                i_droite += 1

            mots_gauche = mots[max(0, i_gauche - nb_mots):i_gauche]
            mots_droit = mots[i_droite:i_droite + nb_mots]

            contexte_gauche = " ".join(mot.group() for mot in mots_gauche)
            contexte_droit = " ".join(mot.group() for mot in mots_droit)

            gauche.append(contexte_gauche)
            motif.append(match.group())
            droite.append(contexte_droit)

        return pd.DataFrame({"contexte gauche": gauche, "motif trouvé": motif, "contexte droit": droite})

    # PARTIE 2
    def stats(self, n):
        df = self.calculer_frequences()
        print(f'Nombre de mots différents : {len(df)}')
        df = df.sort_values(by='Fréquence Mot', ascending=False)
        print(df.head(n))

    # Question 2.1
    def supprimer_balises(self, texte):
        return re.sub(r"<[^>]*>", " ", texte)

    # Question 2.2
    def nettoyer_texte(self, texte):
        texte = self.supprimer_balises(texte).lower()
        texte = texte.replace("\n", " ")
        texte = re.sub(r"[^\w\s]|\d", " ", texte)
        texte = re.sub(r"\s+", " ", texte)
        return texte.strip()

    # Question 2.3
    def construire_vocabulaire(self, documents=None):
        ensemble = set()
        if documents is None:
            documents = self.id2doc
        for doc in documents.values():
            texte = self.nettoyer_texte(doc.texte).split()
            ensemble.update(texte)
        vocabulaire = {mot: 0 for mot in ensemble}
        return vocabulaire

    # Question 2.4 et 2.5
    def calculer_frequences(self, documents=None):
        frequence = {}
        if documents is None:
            documents = self.id2doc
        for doc in documents.values():
            texte = self.nettoyer_texte(doc.texte).split()
            mots_uniques = set(texte)
            for mot in texte:
                if mot in frequence:
                    frequence[mot][0] += 1 
                else:
                    frequence[mot] = [1, 0]
            for mot in mots_uniques:
                frequence[mot][1] += 1
        df = pd.DataFrame({"Mot":frequence.keys(), "Fréquence Mot":[valeur[0] for valeur in frequence.values()], "Fréquence Document":[valeur[1] for valeur in frequence.values()]})
        return df    