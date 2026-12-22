# TD4 — Partie 1 : représentation des documents du corpus.
class Document:

    # Question 1.1 — Initialiser les attributs communs à tous les documents.
    def __init__(self, titre, auteur, date, url, texte):
        self.titre = titre
        self.auteur = auteur
        self.date = date
        self.url = url
        self.texte = texte

        # getType() renvoie le type correspondant à la classe réelle de l'objet.
        self.type = self.getType()

    # Question 1.2 — Afficher les informations du document, à raison d'un champ par ligne.
    def afficher(self):
        print(f"Titre : {self.titre}\nAuteur : {self.auteur}\nDate : {self.date}\nUrl : {self.url}\nTexte : {self.texte}\n")

    # Fournir une représentation courte du document, utilisée par str() et print().
    def __str__(self):
        return f"Titre : {self.titre}"

    # Renvoyer le type du document ; les classes filles redéfinissent cette méthode.
    def getType(self):
        return "Document"

    # TD3 — Compter les mots en découpant chaque segment de texte sur les espaces.
    # Les segments sont séparés par des points et leurs nombres de mots sont additionnés.
    def compter_mots(self):
        return sum(len(phrase.split()) for phrase in self.texte.split("."))

    # TD3 — Compter les phrases en ne conservant que les segments non vides séparés par des points.
    # strip() permet d'ignorer les segments ne contenant que des espaces.
    def compter_phrases(self):
        return sum(1 for phrase in self.texte.split(".") if phrase.strip())

# TD5 — Partie 1 : spécialisation des documents issus de Hacker News.
# Question 1.1 — Créer une classe fille de Document contenant le score et le nombre de commentaires.
class HackerNewsDocument(Document):

    # Initialiser les attributs communs avec le constructeur de la classe mère.
    def __init__(self, titre, auteur, date, url, texte, score, nb_commentaires):
        super().__init__(titre, auteur, date, url, texte)

        # Ajouter les deux attributs spécifiques aux publications Hacker News.
        self.score = score
        self.nb_commentaires = nb_commentaires

    # Les accesseurs permettent de récupérer les valeurs des attributs spécifiques.
    def get_score(self):
        return self.score

    def get_nb_commentaires(self):
        return self.nb_commentaires

    # Redéfinir le type pour distinguer les documents Hacker News des autres documents.
    def getType(self):
        return "Hacker News"

    # Les mutateurs permettent de modifier le score et le nombre de commentaires.
    def set_score(self, score):
        self.score = score

    def set_nb_commentaires(self, nb_commentaires):
        self.nb_commentaires = nb_commentaires

    # Réutiliser l'affichage de la classe mère et y ajouter les informations propres à Hacker News.
    def afficher(self):
        super().afficher()
        print(f"Score : {self.score}\nNombre de commentaires : {self.nb_commentaires}\n")

    # Renvoyer une représentation courte incluant les attributs spécifiques du document.
    def __str__(self):
        return f"Titre : {self.titre}, Score : {self.score}, Nombre de commentaires : {self.nb_commentaires}"

# TD5 — Partie 2 : spécialisation des documents scientifiques issus d'Arxiv.
# Question 2.1 — Créer une classe fille de Document contenant la liste des coauteurs.
class ArxivDocument(Document):

    # Initialiser les attributs communs avec le constructeur de la classe mère.
    def __init__(self, titre, auteur, co_auteurs, date, url, texte):
        super().__init__(titre, auteur, date, url, texte)

        # Conserver les noms des coauteurs dans un attribut distinct de l'auteur principal.
        self.co_auteurs = co_auteurs

    # Renvoyer la liste des coauteurs du document.
    def get_co_auteurs(self):
        return self.co_auteurs

    # Redéfinir le type pour identifier les documents issus d'Arxiv.
    def getType(self):
        return "Arxiv"

    # Remplacer la liste des coauteurs par celle passée en paramètre.
    def set_co_auteurs(self, co_auteurs):
        self.co_auteurs = co_auteurs

    # Réutiliser l'affichage de la classe mère et afficher les coauteurs séparés par des virgules.
    def afficher(self):
        super().afficher()
        print(f"Co-auteurs : {', '.join(self.co_auteurs)}\n")

    # Renvoyer une représentation courte contenant le titre et les noms des coauteurs.
    def __str__(self):
        return f"Titre : {self.titre}, Co-auteurs : {', '.join(self.co_auteurs)}"