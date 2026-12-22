import urllib.parse as urlp
import urllib.request as urlr
import json
import html
import xmltodict
from DocumentFactory import DocumentFactory

# TD3 — Partie 1 : collecte des documents issus de Hacker News et Arxiv.
# Interroger l'API Hacker News et convertir sa réponse JSON en objets HackerNewsDocument.
def collecter_hacker_news(mot_clef="cats", nb_documents=50):
    id2doc = {}

    # Limiter la recherche aux publications correspondant au mot-clé et au nombre demandé.
    URL = "https://hn.algolia.com/api/v1/search?"
    params = {
        "query": mot_clef,
        "tags": "story",
        "hitsPerPage": nb_documents
    }
    URL += urlp.urlencode(params)

    # Effectuer une requête HTTP et décoder la réponse JSON en structure Python.
    reponse = urlr.urlopen(URL)
    data = reponse.read()
    data = json.loads(data)

    # Récupérer les métadonnées des publications.
    # get() renvoie None si un champ est absent, plutôt que de déclencher une KeyError.
    for i, article in enumerate(data["hits"]):
        titre = article.get("title")
        auteur = article.get("author")
        date = article.get("created_at")
        url = article.get("url")
        texte = article.get("story_text")
        score = article.get("points")
        nb_commentaires = article.get("num_comments")

        # Remplacer les balises de paragraphe et décoder les entités HTML.
        # Si la publication ne contient pas de texte, utiliser son titre.
        if texte:
            texte = texte.replace("<p>", " ")
            texte = html.unescape(texte)
        else:
            texte = titre

        # Utiliser la Factory pour créer le document avec ses attributs spécifiques.
        # Les identifiants des documents Hacker News commencent à 1.
        id2doc[i+1] = DocumentFactory.creer_document(
            "HackerNews",
            titre=titre,
            auteur=auteur,
            date=date,
            url=url,
            texte=texte,
            score=score,
            nb_commentaires=nb_commentaires
        )

    return id2doc

# Interroger l'API Arxiv et convertir sa réponse XML en objets ArxivDocument.
def collecter_arxiv(mot_clef="cats", nb_documents=50, decalage=0):
    id2doc = {}

    # Rechercher le mot-clé dans tous les champs et limiter le nombre de résultats.
    URL = "https://export.arxiv.org/api/query?"
    params = {
        "search_query": f"all:{mot_clef}",
        "start": 0,
        "max_results": nb_documents
    }
    URL += urlp.urlencode(params)

    # Convertir la réponse XML en dictionnaire Python.
    reponse = urlr.urlopen(URL)
    data = reponse.read()
    data = xmltodict.parse(data)

    articles = data["feed"].get("entry")

    # Transformer les réponses vides ou ne contenant qu'un seul article en listes.
    # Le parcours des résultats reste ainsi identique quel que soit leur nombre.
    if articles is None:
        articles = []
    elif not isinstance(articles, list):
        articles = [articles]

    for i, article in enumerate(articles):
        titre = article.get("title")

        # Le champ author peut être absent, contenir un dictionnaire ou une liste de dictionnaires.
        # Normaliser ce champ en liste avant d'extraire les noms.
        auteurs = article.get("author")
        if auteurs is None:
            auteurs = []
        elif not isinstance(auteurs, list):
            auteurs = [auteurs]
        noms_auteurs = [nom['name'] for nom in auteurs]

        # Distinguer le premier auteur des coauteurs pour la construction de l'index des auteurs.
        if noms_auteurs:
            auteur = noms_auteurs[0]
            co_auteurs = noms_auteurs[1:]
        else:
            auteur = None
            co_auteurs = []

        date = article.get("published")
        url = article.get("id")
        texte = article.get("summary")

        # Remplacer les retours à la ligne du résumé par des espaces.
        # Si le résumé est absent, conserver le titre comme contenu textuel.
        if texte:
            texte = texte.replace("\n", " ")
        else:
            texte = titre

        # Le décalage évite les collisions avec les identifiants des documents Hacker News.
        id2doc[i + decalage + 1] = DocumentFactory.creer_document(
            "Arxiv",
            titre=titre,
            auteur=auteur,
            co_auteurs=co_auteurs,
            date=date,
            url=url,
            texte=texte
        )

    return id2doc