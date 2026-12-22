import pandas as pd
from Document import Document, HackerNewsDocument, ArxivDocument
from Author import construire_auteurs
import re

# TD4 — Partie 3 : représentation, gestion et sauvegarde du corpus.
class Corpus:
    _instance = None

    # Le Singleton crée une instance uniquement si aucune instance n'existe déjà.
    # Les appels suivants à Corpus() renvoient cette même instance.
    def __new__(cls, *args, **kwargs):
        if cls._instance is None:
            cls._instance = super().__new__(cls)
        return cls._instance

    # Question 3.1 — Initialiser le nom du corpus, ses documents et ses auteurs.
    # L'attribut _initialise empêche de réinitialiser le Singleton lors des appels suivants.
    def __init__(self, nom, authors=None, id2doc=None):
        if not hasattr(self, '_initialise'):
            self.nom = nom
            self.authors = authors if authors is not None else {}
            self.id2doc = id2doc if id2doc is not None else {}

            # Les compteurs correspondent aux tailles des dictionnaires.
            self.ndoc = len(self.id2doc)
            self.naut = len(self.authors)
            self._initialise = True

            # Le texte complet est calculé uniquement lorsqu'une recherche en a besoin.
            self.texte_concatene = None

    # Question 3.2 — Afficher les ndoc premiers documents par date croissante ou par titre.
    def afficher_par_date(self, ndoc):

        # Ce dictionnaire évite de convertir plusieurs fois une même date.
        dates_converties = {}

        # La fonction de tri convertit les dates en objets temporels, y compris les dates non ISO.
        def cle_date(doc):
            if doc.date not in dates_converties:

                # utc=True uniformise les fuseaux horaires ; errors="coerce" remplace les dates invalides par NaT.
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

            # Le premier élément du tuple place les dates invalides après les dates valides.
            return date_doc is None, date_doc

        # sorted utilise les dates converties pour obtenir un véritable ordre chronologique.
        documents = sorted(
            self.id2doc.values(),
            key=cle_date
        )

        # Le découpage conserve au maximum ndoc documents et enumerate numérote leur affichage.
        for i, doc in enumerate(documents[:ndoc]):
            print(f"{i+1} - [{doc.getType()}] {doc}")

    # Trier les documents selon leur titre et afficher les ndoc premiers.
    def afficher_par_titre(self, ndoc):
        documents = sorted(self.id2doc.values(), key=lambda doc: doc.titre)
        for i, doc in enumerate(documents[:ndoc]):
            print(f"{i+1} - [{doc.getType()}] {doc}")

    # Fournir une représentation textuelle du corpus, utilisée notamment par print(corpus).
    def __repr__(self):
        return f"Nom : {self.nom}\nNombre de documents : {self.ndoc}\nNombre d'auteurs : {self.naut}"

    # TD3 — Construire un tableau simplifié contenant les identifiants, les textes et leur source.
    def construire_dataframe(self):
        identifiant = []
        texte = []
        origine = []

        # Les trois listes sont alimentées dans le même ordre pour conserver une ligne par document.
        for id, doc in self.id2doc.items():
            identifiant.append(id)
            texte.append(doc.texte)

            # Le type du document détermine la valeur de la colonne origine.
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

    # TD3 — Sélectionner les documents dont le texte contient au moins taille_min caractères.
    def filtrer_documents(self, taille_min=20):

        # Le résultat est un nouveau dictionnaire ; le corpus initial reste inchangé.
        documents = {}

        for id, doc in self.id2doc.items():
            if len(doc.texte) >= taille_min:
                documents[id] = doc

        return documents

    # Question 3.3 — Sauvegarder et recharger le corpus au format CSV.
    def save(self, fichier=None):

        # Chaque document est représenté par un dictionnaire contenant ses attributs communs.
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

            # On ajoute les attributs propres aux sous-classes afin de les conserver dans le CSV.
            if isinstance(doc, HackerNewsDocument):
                ligne["score"] = doc.score
                ligne["nb_commentaires"] = doc.nb_commentaires
            elif isinstance(doc, ArxivDocument):
                ligne["co_auteurs"] = ','.join(doc.co_auteurs)
            donnees.append(ligne)

        # Chaque dictionnaire devient une ligne du tableau et chaque clé devient une colonne.
        df = pd.DataFrame(donnees)

        # Si aucun chemin n'est fourni, le fichier prend le nom du corpus dans le dossier data/.
        if fichier is None:
            fichier = f"data/{self.nom}.csv"

        # Les colonnes sont séparées par des tabulations ; l'index pandas n'est pas sauvegardé.
        df.to_csv(fichier, sep='\t', index=False)

    # Reconstituer les documents et les auteurs à partir d'un fichier produit par save().
    def load(self, fichier):
        df = pd.read_csv(fichier, sep='\t')

        # Le dictionnaire associe chaque identifiant à son objet Document reconstruit.
        id2doc = {}

        # iterrows() fournit chaque ligne du tableau ; l'index pandas (noté _) n'est pas utilisé.
        for _, ligne in df.iterrows():

            # L'identifiant est converti en entier Python avant la reconstruction du document.
            id = int(ligne['id'])
            titre = ligne['titre']
            auteur = ligne['auteur']
            date = ligne['date']
            url = ligne['url']
            texte = ligne['texte']

            # Le champ type permet de recréer la sous-classe appropriée et ses attributs spécifiques.
            if ligne['type'] == "Hacker News":
                id2doc[id] = HackerNewsDocument(titre, auteur, date, url, texte, int(ligne['score']), int(ligne['nb_commentaires']))
            elif ligne['type'] == "Arxiv":

                # Une valeur manquante correspond à une liste vide ; sinon les noms sont séparés par des virgules.
                co_auteurs = [] if pd.isna(ligne['co_auteurs']) else ligne['co_auteurs'].split(',')
                id2doc[id] = ArxivDocument(titre, auteur, co_auteurs, date, url, texte)
            else:
                id2doc[id] = Document(titre, auteur, date, url, texte)

        # Les auteurs et coauteurs sont reconstruits à partir des documents chargés.
        authors = construire_auteurs(id2doc)

        # Les nouvelles données remplacent celles de l'instance courante du corpus.
        self.id2doc = id2doc
        self.authors = authors

        # Les compteurs sont recalculés après le remplacement des dictionnaires.
        self.ndoc = len(self.id2doc)
        self.naut = len(self.authors)

        # Le cache est invalidé pour que les recherches utilisent les nouveaux textes.
        self.texte_concatene = None

    # TD6 — Partie 1 : recherche de mots-clés et construction d'un concordancier.
    # Question 1.1 — Concaténer les textes et rechercher les contextes d'un mot-clé.
    # La concaténation est conservée en mémoire pour éviter de la répéter à chaque recherche.
    def concatener_texte(self):
        if self.texte_concatene is None:
            self.texte_concatene = " ".join(doc.texte for doc in self.id2doc.values())

    # Rechercher les occurrences littérales du mot-clé et retourner les mots qui les entourent.
    def search(self, mot_clef, nb_mots=5):
        if not mot_clef.strip():
            raise ValueError("Le mot-clé ne doit pas être vide.")
        if nb_mots < 0:
            raise ValueError("Le nombre de mots doit être positif ou nul.")

        # re.escape neutralise les caractères spéciaux afin de rechercher le motif littéralement.
        self.concatener_texte()
        mot_clef = re.escape(mot_clef)
        passages = []

        # finditer fournit les positions de chaque mot et de chaque occurrence du motif.
        # Les assertions autour du motif évitent les correspondances à l'intérieur d'un autre mot.
        mots = list(re.finditer(r"\w+", self.texte_concatene))
        correspondances = re.finditer(rf"(?<!\w){mot_clef}(?!\w)", self.texte_concatene, re.IGNORECASE)

        gauche = 0
        droite = 0

        # Les indices avancent jusqu'aux limites de chaque occurrence.
        # Ils ne repartent pas de zéro, ce qui évite de parcourir plusieurs fois les mêmes mots.
        for match in correspondances:
            while gauche < len(mots) and mots[gauche].end() <= match.start():
                gauche += 1

            while droite < len(mots) and mots[droite].start() < match.end():
                droite += 1

            # On conserve au maximum nb_mots de chaque côté ; max évite un indice négatif à gauche.
            mots_gauche = mots[max(0, gauche - nb_mots):gauche]
            mots_droit = mots[droite:droite + nb_mots]

            # group() extrait le texte des correspondances, puis join reconstitue les contextes.
            contexte_gauche = " ".join(mot.group() for mot in mots_gauche)
            contexte_droit = " ".join(mot.group() for mot in mots_droit)

            motif = match.group()
            passage = f"{contexte_gauche} {motif} {contexte_droit}"
            passages.append(passage.strip())

        return passages

    # Question 1.2 — Construire un concordancier à partir d'une expression régulière (ex. cats|dogs).
    def concorde(self, mot_clef, nb_mots):
        if not mot_clef.strip():
            raise ValueError("L'expression ne doit pas être vide.")
        if nb_mots < 0:
            raise ValueError("Le nombre de mots doit être positif ou nul.")

        self.concatener_texte()

        # Ces trois listes correspondent aux colonnes du concordancier.
        gauche, motif, droite = [], [], []

        mots = list(re.finditer(r"\w+", self.texte_concatene))
        correspondances = re.finditer(rf"\b(?:{mot_clef})\b", self.texte_concatene, re.IGNORECASE)

        # Contrairement à search(), le motif peut contenir des opérateurs d'expressions régulières.
        # Les indices permettent de récupérer les contextes sans reparcourir le texte depuis le début.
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

        # Chaque occurrence devient une ligne avec son contexte gauche, le motif et son contexte droit.
        return pd.DataFrame({"contexte gauche": gauche, "motif trouvé": motif, "contexte droit": droite})

    # TD6 — Partie 2 : nettoyage des textes, vocabulaire et statistiques lexicales.
    # Afficher le nombre de mots distincts et les n mots les plus fréquents.
    def stats(self, n):
        df = self.calculer_frequences()
        print(f'Nombre de mots différents : {len(df)}')
        df = df.sort_values(by='Fréquence Mot', ascending=False)
        print(df.head(n))

    # Question 2.1 — Remplacer les balises HTML par des espaces pour ne pas coller les mots.
    def supprimer_balises(self, texte):
        return re.sub(r"<[^>]*>", " ", texte)

    # Question 2.2 — Nettoyer le texte afin de rendre les comparaisons lexicales cohérentes.
    def nettoyer_texte(self, texte):

        # Les balises sont supprimées et les lettres converties en minuscules.
        texte = self.supprimer_balises(texte).lower()
        texte = texte.replace("\n", " ")

        # Les chiffres et les caractères autres que les caractères de mot ou les espaces sont remplacés.
        texte = re.sub(r"[^\w\s]|\d", " ", texte)

        # Les suites d'espaces sont réduites à un seul espace ; strip retire les espaces aux extrémités.
        texte = re.sub(r"\s+", " ", texte)
        return texte.strip()

    # Question 2.3 — Construire le vocabulaire en ne conservant qu'une occurrence de chaque mot.
    # Le paramètre documents permet également d'analyser un sous-corpus pour le TD9.
    def construire_vocabulaire(self, documents=None):
        ensemble = set()
        if documents is None:
            documents = self.id2doc
        for doc in documents.values():
            texte = self.nettoyer_texte(doc.texte).split()

            # Un ensemble ne conserve pas les doublons : update ajoute uniquement les nouveaux mots.
            ensemble.update(texte)

        # Chaque mot du vocabulaire devient une clé associée à une fréquence initiale de zéro.
        vocabulaire = {mot: 0 for mot in ensemble}
        return vocabulaire

    # Questions 2.4 et 2.5 — Calculer la fréquence des mots et leur fréquence documentaire.
    # Comme pour le vocabulaire, le paramètre documents permet d'étudier un sous-corpus.
    def calculer_frequences(self, documents=None):
        frequence = {}
        if documents is None:
            documents = self.id2doc
        for doc in documents.values():
            texte = self.nettoyer_texte(doc.texte).split()

            # Le set conserve les mots distincts du document pour ne le comptabiliser qu'une fois par mot.
            mots_uniques = set(texte)

            # La première valeur compte toutes les occurrences du mot, même répétées.
            for mot in texte:
                if mot in frequence:
                    frequence[mot][0] += 1
                else:
                    frequence[mot] = [1, 0]

            # La seconde valeur compte le nombre de documents qui contiennent le mot.
            for mot in mots_uniques:
                frequence[mot][1] += 1

        # Le tableau rassemble les mots et leurs deux fréquences.
        df = pd.DataFrame({"Mot":frequence.keys(), "Fréquence Mot":[valeur[0] for valeur in frequence.values()], "Fréquence Document":[valeur[1] for valeur in frequence.values()]})
        return df