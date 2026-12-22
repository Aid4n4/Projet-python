import math
import AnalyseComparative
from SearchEngine import SearchEngine

def test_analyse_comparative():
    print(len(AnalyseComparative.voc_hacker_news))
    print(len(AnalyseComparative.voc_arxiv))
    assert set(AnalyseComparative.df_hacker_news["Mot"]) == AnalyseComparative.voc_hacker_news
    assert set(AnalyseComparative.df_arxiv["Mot"]) == AnalyseComparative.voc_arxiv

    assert (AnalyseComparative.df_hacker_news["Fréquence Mot"] > 0).all()
    assert (AnalyseComparative.df_arxiv["Fréquence Mot"] > 0).all()

    print("Test 2 réussi")

    assert (AnalyseComparative.df_hacker_news["Fréquence Document"] > 0).all()
    assert (AnalyseComparative.df_arxiv["Fréquence Document"] > 0).all()

    assert AnalyseComparative.df_hacker_news["Fréquence Document"].max() <= len(AnalyseComparative.hacker_news)
    assert AnalyseComparative.df_arxiv["Fréquence Document"].max() <= len(AnalyseComparative.arxiv)

    assert (AnalyseComparative.df_hacker_news["Fréquence Document"] <= AnalyseComparative.df_hacker_news["Fréquence Mot"]).all()
    assert (AnalyseComparative.df_arxiv["Fréquence Document"] <= AnalyseComparative.df_arxiv["Fréquence Mot"]).all()

    print("Test 3 réussi")

    assert AnalyseComparative.df_hacker_news["Fréquence Mot"].is_monotonic_decreasing
    assert AnalyseComparative.df_arxiv["Fréquence Mot"].is_monotonic_decreasing

    assert len(AnalyseComparative.df_hacker_news.head(10)) == 10
    assert len(AnalyseComparative.df_arxiv.head(10)) == 10

    print("Test 4 réussi")

    for mot in AnalyseComparative.mots_communs:
        assert mot in AnalyseComparative.voc_hacker_news
        assert mot in AnalyseComparative.voc_arxiv

    for mot in AnalyseComparative.voc_hacker_news:
        if mot in AnalyseComparative.voc_arxiv:
            assert mot in AnalyseComparative.mots_communs

    print("Test 5 réussi")

    for mot in AnalyseComparative.mots_specifiques_hacker_news:
        assert mot in AnalyseComparative.voc_hacker_news
        assert mot not in AnalyseComparative.voc_arxiv

    for mot in AnalyseComparative.mots_specifiques_arxiv:
        assert mot in AnalyseComparative.voc_arxiv
        assert mot not in AnalyseComparative.voc_hacker_news

    assert len(AnalyseComparative.mots_specifiques_hacker_news[:10]) == 10
    assert len(AnalyseComparative.mots_specifiques_arxiv[:10]) == 10

    # Vérification qu'aucun mot n'a été oublié
    assert len(AnalyseComparative.mots_communs) + len(AnalyseComparative.mots_specifiques_hacker_news) == len(AnalyseComparative.voc_hacker_news)
    assert len(AnalyseComparative.mots_communs) + len(AnalyseComparative.mots_specifiques_arxiv) == len(AnalyseComparative.voc_arxiv)

    print("Test 6 réussi")

    vocabulaire = AnalyseComparative.corpus.construire_vocabulaire()
    df = AnalyseComparative.corpus.calculer_frequences()

    assert set(vocabulaire) == AnalyseComparative.voc_hacker_news.union(AnalyseComparative.voc_arxiv)
    assert set(df["Mot"]) == set(vocabulaire)

    print("Test 7 réussi")

    moteur = SearchEngine(AnalyseComparative.corpus)
    resultats = moteur.search("cats", 5)

    assert len(resultats) == 5
    assert resultats["Score"].is_monotonic_decreasing

    print("Test du moteur de recherche réussi")

    for df in [
        AnalyseComparative.df_hacker_news,
        AnalyseComparative.df_arxiv
    ]:
        total = df["Fréquence Mot"].sum()

        assert math.isclose(
            df["Fréquence Relative (%)"].sum(),
            100
        )

        for _, ligne in df.iterrows():
            frequence_attendue = ligne["Fréquence Mot"] / total * 100

            assert math.isclose(
                ligne["Fréquence Relative (%)"],
                frequence_attendue
            )

    print("Test des fréquences relatives réussi")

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

    mot = AnalyseComparative.mots_specifiques_hacker_news[0]

    fm_hn, fm_arxiv, fr_hn, fr_arxiv, type_mot = (
        AnalyseComparative.comparaison_mot(mot)
    )

    assert fm_hn > 0
    assert fm_arxiv == 0
    assert fr_hn > 0
    assert fr_arxiv == 0
    assert type_mot == "hacker news"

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

    assert AnalyseComparative.comparaison_mot(
        "zzzzzzxqwerty"
    ) == (0, 0, 0, 0, "absent")

    print("Test du mot inexistant réussi")

    mot = AnalyseComparative.mots_communs[0]

    assert AnalyseComparative.comparaison_mot(mot) == (
        AnalyseComparative.comparaison_mot(f"  {mot.upper()}  ")
    )

    print("Test de la normalisation réussi")

    try:
        AnalyseComparative.comparaison_mot("   ")
    except ValueError:
        print("Test du champ vide réussi")
    else:
        raise AssertionError("Une ValueError était attendue")

if __name__ == "__main__":
    test_analyse_comparative()