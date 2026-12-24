"""Modulo Saluti: l'azione Saluta (Action:Saluta)."""

NAME_MAX_LENGTH = 50
# Il messaggio dell'ingresso vale quando manca o non è valido (linguaggio §6.1).
MSG_NAME = "Scrivi il tuo nome, al più 50 caratteri."


class Refused(Exception):
    """Azione rifiutata, senza effetti, con il messaggio da mostrare."""

    def __init__(self, message):
        super().__init__(message)
        self.message = message


def greet(name):
    """Action:Saluta. Chi: un Visitatore (Actor:Visitatore), cioè chiunque: nessun controllo di permesso."""
    if not isinstance(name, str):
        raise Refused(MSG_NAME)
    # Un testo inserito vale senza spazi iniziali e finali; vuoto = ingresso mancante (linguaggio §6.1).
    name = name.strip()
    if name == "" or len(name) > NAME_MAX_LENGTH:
        raise Refused(MSG_NAME)
    return "Ciao, {}!".format(name)
