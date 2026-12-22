import urllib.parse as urlp
import urllib.request as urlr
import json
import html
import xmltodict
from DocumentFactory import DocumentFactory

def collecter_hacker_news(mot_clef="cats", nb_documents=50):
    id2doc = {}

    URL = "https://hn.algolia.com/api/v1/search?"
    params = {
        "query": mot_clef,
        "tags": "story",
        "hitsPerPage": nb_documents
    }
    URL += urlp.urlencode(params)

    reponse = urlr.urlopen(URL)
    data = reponse.read()
    data = json.loads(data)

    # Parcours des articles : i est la position, article est un dictionnaire
    for i, article in enumerate(data["hits"]):
        # .get() renvoie None si la clef n'existe pas, au lieu de lever une KeyError
        titre = article.get("title")
        auteur = article.get("author")
        date = article.get("created_at")
        url = article.get("url")
        texte = article.get("story_text")
        score = article.get("points")
        nb_commentaires = article.get("num_comments")
        if texte:
            # Le texte contient du HTML : on remplace les balises <p> par des espaces
            texte = texte.replace("<p>", " ")
            # On convertit les entités HTML en caractères normaux
            texte = html.unescape(texte)
        else:
            # Beaucoup d'articles n'ont pas de texte : on utilise le titre à la place
            texte = titre
        # On crée le Document et on le range dans id2doc (ids à partir de 1)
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

def collecter_arxiv(mot_clef="cats", nb_documents=50, decalage=0):
    id2doc = {}

    URL = "https://export.arxiv.org/api/query?"
    params = {
        "search_query": f"all:{mot_clef}",
        "start": 0,
        "max_results": nb_documents
    }
    URL += urlp.urlencode(params)

    reponse = urlr.urlopen(URL)
    data = reponse.read()
    data = xmltodict.parse(data)

    articles = data["feed"].get("entry")

    if articles is None:
        articles = []
    elif not isinstance(articles, list):
        articles = [articles]

    for i, article in enumerate(articles):
        titre = article.get("title")
        # Le champ "author" a trois formes possibles selon l'article :
        auteurs = article.get("author")
        if auteurs is None:
            auteurs = []
        elif not isinstance(auteurs, list):
            auteurs = [auteurs]
        noms_auteurs = [nom['name'] for nom in auteurs]
        if noms_auteurs:
            auteur = noms_auteurs[0]
            co_auteurs = noms_auteurs[1:]
        else:
            auteur = None
            co_auteurs = []
        date = article.get("published")
        url = article.get("id")
        texte = article.get("summary")
        if texte:
            # Le résumé contient des retours à la ligne : on les remplace par des espaces
            texte = texte.replace("\n", " ")
        else:
            # Pas de résumé : on utilise le titre
            texte = titre
        # Les ids continuent après ceux de Hacker News (decalage + 1, decalage + 2, ...)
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