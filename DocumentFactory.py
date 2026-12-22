from Document import Document, HackerNewsDocument, ArxivDocument

# Patron de conception Factory — Centraliser la création des documents selon leur type.
class DocumentFactory:

    # La méthode statique peut être appelée directement sur la classe, sans créer d'instance.
    # **kwargs regroupe les arguments nommés nécessaires au constructeur du document.
    @staticmethod
    def creer_document(type_document, **kwargs):

        # Le type demandé détermine la classe à instancier.
        if type_document == "HackerNews":
            return HackerNewsDocument(**kwargs)

        elif type_document == "Arxiv":
            return ArxivDocument(**kwargs)

        # Si aucun type spécifique n'est reconnu, on crée un document générique.
        else:
            return Document(**kwargs)