"""Modulo Saluti: l'azione Saluta (Action:Saluta)."""

NAME_MAX_LENGTH = 50
# Il messaggio dell'ingresso vale quando manca o non è valido (linguaggio §6.1).
MSG_NAME = "Scrivi il tuo nome."


class Refused(Exception):
    """Azione rifiutata, senza effetti, con il messaggio da mostrare."""

    def __init__(self, message):
        super().__init__(message)
        self.message = message


def greet(name):
    """Action:Saluta. Chi: un Visitatore (Actor:Visitatore), cioè chiunque: nessun controllo di permesso."""
    # Testo vuoto o di soli spazi = ingresso mancante (linguaggio §6.1).
    if not isinstance(name, str) or name.strip() == "" or len(name) > NAME_MAX_LENGTH:
        raise Refused(MSG_NAME)
    # L-01: il Nome si usa così come è scritto (release.md).
    return "Ciao, {}!".format(name)
