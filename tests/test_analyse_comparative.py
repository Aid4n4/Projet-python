import math
import AnalyseComparative
from SearchEngine import SearchEngine

# TD9 — Piste 1 : vérifier la cohérence de l'analyse comparative sur le corpus sauvegardé.
def test_analyse_comparative():

    # Afficher la taille des deux vocabulaires avant les vérifications.
    print(len(AnalyseComparative.voc_hacker_news))
    print(len(AnalyseComparative.voc_arxiv))

    # Vérifier que les tableaux contiennent exactement les mots de leurs vocabulaires respectifs.
    assert set(AnalyseComparative.df_hacker_news["Mot"]) == AnalyseComparative.voc_hacker_news
    assert set(AnalyseComparative.df_arxiv["Mot"]) == AnalyseComparative.voc_arxiv

    # Test 2 — Vérifier que tous les mots recensés possèdent une fréquence strictement positive.
    assert (AnalyseComparative.df_hacker_news["Fréquence Mot"] > 0).all()
    assert (AnalyseComparative.df_arxiv["Fréquence Mot"] > 0).all()

    print("Test 2 réussi")

    # Test 3 — Vérifier que chaque mot apparaît dans au moins un document de son corpus.
    assert (AnalyseComparative.df_hacker_news["Fréquence Document"] > 0).all()
    assert (AnalyseComparative.df_arxiv["Fréquence Document"] > 0).all()

    # La fréquence documentaire ne peut pas dépasser le nombre total de documents de la source.
    assert AnalyseComparative.df_hacker_news["Fréquence Document"].max() <= len(AnalyseComparative.hacker_news)
    assert AnalyseComparative.df_arxiv["Fréquence Document"].max() <= len(AnalyseComparative.arxiv)

    # Un mot ne peut pas apparaître dans davantage de documents qu'il ne possède d'occurrences.
    assert (AnalyseComparative.df_hacker_news["Fréquence Document"] <= AnalyseComparative.df_hacker_news["Fréquence Mot"]).all()
    assert (AnalyseComparative.df_arxiv["Fréquence Document"] <= AnalyseComparative.df_arxiv["Fréquence Mot"]).all()

    print("Test 3 réussi")

    # Test 4 — Vérifier le classement par fréquence décroissante et la présence de dix résultats.
    assert AnalyseComparative.df_hacker_news["Fréquence Mot"].is_monotonic_decreasing
    assert AnalyseComparative.df_arxiv["Fréquence Mot"].is_monotonic_decreasing

    assert len(AnalyseComparative.df_hacker_news.head(10)) == 10
    assert len(AnalyseComparative.df_arxiv.head(10)) == 10

    print("Test 4 réussi")

    # Test 5 — Vérifier que les mots communs appartiennent aux deux vocabulaires.
    for mot in AnalyseComparative.mots_communs:
        assert mot in AnalyseComparative.voc_hacker_news
        assert mot in AnalyseComparative.voc_arxiv

    # Vérifier réciproquement que tous les mots présents dans les deux sources sont recensés.
    for mot in AnalyseComparative.voc_hacker_news:
        if mot in AnalyseComparative.voc_arxiv:
            assert mot in AnalyseComparative.mots_communs

    print("Test 5 réussi")

    # Test 6 — Vérifier que chaque mot spécifique appartient uniquement à sa source.
    for mot in AnalyseComparative.mots_specifiques_hacker_news:
        assert mot in AnalyseComparative.voc_hacker_news
        assert mot not in AnalyseComparative.voc_arxiv

    for mot in AnalyseComparative.mots_specifiques_arxiv:
        assert mot in AnalyseComparative.voc_arxiv
        assert mot not in AnalyseComparative.voc_hacker_news

    # Vérifier que les listes disposent d'au moins dix mots spécifiques pour l'affichage.
    assert len(AnalyseComparative.mots_specifiques_hacker_news[:10]) == 10
    assert len(AnalyseComparative.mots_specifiques_arxiv[:10]) == 10

    # Vérifier que les mots communs et spécifiques couvrent intégralement chaque vocabulaire.
    assert len(AnalyseComparative.mots_communs) + len(AnalyseComparative.mots_specifiques_hacker_news) == len(AnalyseComparative.voc_hacker_news)
    assert len(AnalyseComparative.mots_communs) + len(AnalyseComparative.mots_specifiques_arxiv) == len(AnalyseComparative.voc_arxiv)

    print("Test 6 réussi")

    # Test 7 — Comparer le vocabulaire du corpus entier à l'union des deux vocabulaires.
    vocabulaire = AnalyseComparative.corpus.construire_vocabulaire()
    df = AnalyseComparative.corpus.calculer_frequences()

    assert set(vocabulaire) == AnalyseComparative.voc_hacker_news.union(AnalyseComparative.voc_arxiv)
    assert set(df["Mot"]) == set(vocabulaire)

    print("Test 7 réussi")

    # Test de non-régression — Vérifier que le moteur renvoie cinq résultats classés par pertinence.
    moteur = SearchEngine(AnalyseComparative.corpus)
    resultats = moteur.search("cats", 5)

    assert len(resultats) == 5
    assert resultats["Score"].is_monotonic_decreasing

    print("Test du moteur de recherche réussi")

    # Vérifier les fréquences relatives — La somme des pourcentages doit être égale à 100 % pour chaque source.
    for df in [
        AnalyseComparative.df_hacker_news,
        AnalyseComparative.df_arxiv
    ]:
        total = df["Fréquence Mot"].sum()

        # math.isclose tolère les faibles écarts dus aux calculs en virgule flottante.
        assert math.isclose(
            df["Fréquence Relative (%)"].sum(),
            100
        )

        # Vérifier individuellement la formule : nombre d'occurrences du mot / total des mots × 100.
        for _, ligne in df.iterrows():
            frequence_attendue = ligne["Fréquence Mot"] / total * 100

            assert math.isclose(
                ligne["Fréquence Relative (%)"],
                frequence_attendue
            )

    print("Test des fréquences relatives réussi")

    # Comparaison d'un mot commun — Vérifier ses fréquences positives dans les deux sources et sa catégorie.
    mot = AnalyseComparative.mots_communs[0]

    fm_hn, fm_arxiv, fr_hn, fr_arxiv, type_mot = (
        AnalyseComparative.comparaison_mot(mot)
    )

    assert fm_hn > 0
    assert fm_arxiv > 0
    assert fr_hn > 0
    assert fr_arxiv > 0
    assert type_mot == "commun"

    print("Test du mot commun réussi")

    # Comparaison d'un mot spécifique à Hacker News — Les fréquences d'Arxiv doivent être nulles.
    mot = AnalyseComparative.mots_specifiques_hacker_news[0]

    fm_hn, fm_arxiv, fr_hn, fr_arxiv, type_mot = (
        AnalyseComparative.comparaison_mot(mot)
    )

    assert fm_hn > 0
    assert fm_arxiv == 0
    assert fr_hn > 0
    assert fr_arxiv == 0
    assert type_mot == "hacker news"

    # Comparaison d'un mot spécifique à Arxiv — Les fréquences de Hacker News doivent être nulles.
    mot = AnalyseComparative.mots_specifiques_arxiv[0]

    fm_hn, fm_arxiv, fr_hn, fr_arxiv, type_mot = (
        AnalyseComparative.comparaison_mot(mot)
    )

    assert fm_hn == 0
    assert fm_arxiv > 0
    assert fr_hn == 0
    assert fr_arxiv > 0
    assert type_mot == "arxiv"

    print("Tests des mots spécifiques réussis")

    # Vérifier qu'un mot absent des deux corpus produit des fréquences nulles et la catégorie absent.
    assert AnalyseComparative.comparaison_mot(
        "zzzzzzxqwerty"
    ) == (0, 0, 0, 0, "absent")

    print("Test du mot inexistant réussi")

    # Vérifier que les majuscules et les espaces autour du mot ne changent pas le résultat.
    mot = AnalyseComparative.mots_communs[0]

    assert AnalyseComparative.comparaison_mot(mot) == (
        AnalyseComparative.comparaison_mot(f"  {mot.upper()}  ")
    )

    print("Test de la normalisation réussi")

    # Vérifier qu'une saisie composée uniquement d'espaces provoque bien une ValueError.
    try:
        AnalyseComparative.comparaison_mot("   ")
    except ValueError:
        print("Test du champ vide réussi")
    else:
        raise AssertionError("Une ValueError était attendue")

# Exécuter les tests uniquement lorsque le module est lancé directement.
if __name__ == "__main__":
    test_analyse_comparative()