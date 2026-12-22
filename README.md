# Projet Python — Moteur de recherche documentaire

Projet réalisé en binôme dans le cadre du Master 1 Informatique à l'Université Lumière Lyon 2 (2026-2027).

Nous avons développé un moteur de recherche permettant de collecter des publications de Hacker News et d'arXiv, de rechercher des documents et de comparer les vocabulaires des deux sources. Le moteur peut aussi être utilisé sur un corpus de discours américains.

## Installation et lancement

Le projet a été testé avec Python 3.10.11. Il faut également disposer de Git et d'une connexion Internet pour installer les dépendances ou effectuer une nouvelle collecte.

```bash
git clone https://github.com/Aid4n4/Projet-python.git
cd Projet-python
```

Créer un environnement virtuel sous Windows :

```powershell
py -3.10 -m venv .venv
.\.venv\Scripts\Activate.ps1
```

Sous Linux ou macOS :

```bash
python3.10 -m venv .venv
source .venv/bin/activate
```

Installer les dépendances :

```bash
python -m pip install -r requirements.txt
python -m pip check
```

Le fichier [requirements.txt](requirements.txt) contient les versions des bibliothèques utilisées. Les principales sont pandas pour les tableaux et les CSV, SciPy pour les matrices creuses, xmltodict pour les réponses XML d'arXiv, tqdm pour les barres de progression et ipywidgets pour les interfaces Jupyter.

### Menu principal

```bash
python main.py
```

Au lancement, on peut charger le corpus existant ou collecter de nouveaux documents en indiquant un mot-clé et le nombre de résultats souhaité par source.

Le menu permet de consulter les informations du corpus, les productions d'un auteur et la taille moyenne de ses documents. On peut aussi afficher les statistiques de mots, effectuer une recherche documentaire, consulter les contextes d'un mot ou utiliser le concordancier (compatible avec les expressions régulières).

L'option de sauvegarde remplace `data/corpus.csv` après confirmation.

### Interfaces Jupyter

```bash
python -m notebook
```

Ouvrir l'un des deux notebooks et exécuter toutes ses cellules :

- [interface_recherche.ipynb](interface_recherche.ipynb) : sélectionner le corpus, saisir les mots-clés et, si nécessaire, filtrer les résultats par auteur, coauteur ou période. La recherche peut se faire sans mot-clé si un filtre est renseigné. Les résultats sont triés par pertinence ou par date croissante.
- [interface_comparaison.ipynb](interface_comparaison.ipynb) : afficher les mots les plus fréquents, les mots communs et les mots spécifiques à Hacker News et arXiv. Il est également possible de comparer les occurrences et les fréquences relatives d'un mot dans les deux sources.

Utiliser de préférence un noyau distinct pour chaque notebook.

## Données

Le corpus de référence, [data/corpus.csv](data/corpus.csv), contient 100 documents collectés avec le mot-clé `cats` (50 par source), pour un total de 226 auteurs et coauteurs.

La collecte se fait via deux API :

- [Hacker News (Algolia)](https://hn.algolia.com/api/v1/search) : titre, texte de la publication, auteur, date, lien, score et nombre de commentaires.
- [arXiv](https://export.arxiv.org/api/query) : titre, résumé, auteur principal, coauteurs, date et lien de l'article.

Le fichier [data/discours_US.csv](data/discours_US.csv), utilisé au TD8, contient des discours de Hillary Clinton et Donald Trump. Les liens présents dans ce fichier renvoient à [The American Presidency Project](https://www.presidency.ucsb.edu/). Lors du chargement, les discours sont découpés en phrases, ce qui donne 33 836 documents dans le moteur.

Les CSV utilisent des tabulations comme séparateurs. Ils sont fournis dans le dépôt, il n'est donc pas nécessaire de refaire la collecte pour lancer les recherches.

## Architecture du projet

```
Projet-python/
├── Author.py                     # Auteurs et productions
├── Document.py                   # Document et ses deux sous-classes
├── DocumentFactory.py            # Création des documents
├── Corpus.py                     # Gestion du corpus et statistiques
├── Collecte.py                   # Requêtes aux API
├── Chargement.py                 # Construction et chargement des corpus
├── SearchEngine.py               # Moteur de recherche
├── AnalyseComparative.py         # Comparaison des vocabulaires
├── main.py                       # Menu principal
├── interface_recherche.ipynb
├── interface_comparaison.ipynb
├── data/
│   ├── corpus.csv
│   └── discours_US.csv
├── tests/
│   ├── __init__.py
│   ├── test_author.py
│   ├── test_document.py
│   ├── test_corpus.py
│   ├── test_search_engine.py
│   ├── test_discours.py
│   └── test_analyse_comparative.py
├── requirements.txt
├── .gitignore
└── README.md
```

### Fonctionnement du moteur

Les documents Hacker News et arXiv héritent de la classe `Document`. Leur création passe par `DocumentFactory` et leurs auteurs sont regroupés dans le corpus, qui utilise le patron Singleton. Les textes peuvent être nettoyés, concaténés et filtrés selon leur longueur.

Pour la recherche, nous utilisons le TF-IDF pour pondérer les mots des documents, puis la similarité cosinus pour classer les résultats. Les matrices sont creuses, ce qui évite de stocker toutes les fréquences nulles. Les normes des documents et leurs dates sont préparées à l'avance plutôt que recalculées à chaque recherche.

Sur le corpus des discours US, nous avons mesuré environ 2 secondes pour construire le moteur et 30 ms pour une recherche classique, sous Python 3.10.11 sur Windows.

### Comparaison et limites

Pour le TD9, nous avons choisi la piste 1 (comparaison des corpus). Les fréquences relatives permettent de tenir compte des différences de taille entre les deux sources. Il faut cependant noter que le programme utilise parfois uniquement le titre des publications Hacker News, tandis qu'il dispose généralement du résumé des publications arXiv.

Le nettoyage et le découpage des phrases reposent sur des règles simples. Les nouvelles collectes dépendent également de la disponibilité des API.

## Tests

Depuis la racine du dépôt, avec l'environnement virtuel activé :

```bash
python -m tests.test_author
python -m tests.test_document
python -m tests.test_corpus
python -m tests.test_search_engine
python -m tests.test_discours
python -m tests.test_analyse_comparative
```

Nous avons vérifié l'installation, les six modules de tests, le menu principal et les deux notebooks depuis un nouveau clone du dépôt sous Windows avec Python 3.10.11.

**Attention :** certains tests utilisent les CSV de référence. Si `data/corpus.csv` est remplacé par un nouveau corpus, les résultats attendus peuvent changer.

## Versions

- [v1](https://github.com/Aid4n4/Projet-python/tree/v1) : TD3 à TD5, collecte et classes de base.
- [v2](https://github.com/Aid4n4/Projet-python/tree/v2) : TD3 à TD7, ajout des statistiques et du moteur de recherche.
- [v3](https://github.com/Aid4n4/Projet-python/tree/v3) : version finale, avec l'interface du TD8 et l'analyse comparative du TD9, les optimisations et la réorganisation du projet.

Les instructions d'installation et de lancement ci-dessus concernent la V3.

## Utilisation de l'intelligence artificielle

ChatGPT a servi à expliquer des notions Python, à identifier et corriger des erreurs, et à harmoniser le style des commentaires. Le fonctionnement du programme a été vérifié en exécutant les tests et les interfaces.

---

## Auteurs

- **Serena Pot** - [@Aid4n4](https://github.com/Aid4n4)
- **Maély Thomas** - [@Nekokimi0](https://github.com/Nekokimi0)
- Université Lumière Lyon 2, 2026-2027