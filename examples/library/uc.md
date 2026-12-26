# Programma: Biblioteca

Una biblioteca presta libri ai propri soci e sa in ogni momento quali copie sono fuori, chi le
ha e quando devono rientrare.

Versione: 1.1
Versione UC: 0.1
Lingua: italiano

## Intento

Una biblioteca presta libri ai propri soci. Oggi tiene traccia dei prestiti su un registro:
non sa con certezza quali copie siano fuori, scopre i ritardi solo quando qualcuno li
cerca, e i soci dimenticano le scadenze.

Il software serve ai bibliotecari per sapere in ogni momento quali copie sono disponibili,
chi ha in prestito che cosa e da quando, e per applicare in modo uniforme le regole su
limiti, scadenze e multe. Ai soci serve per consultare il catalogo, vedere i propri prestiti
e ricevere un promemoria prima della scadenza.

Fuori perimetro:
- acquisto e catalogazione bibliografica dei libri (si registra solo ciò che serve al prestito)
- prestito tra biblioteche diverse
- pagamento delle multe (il software le calcola; l'incasso avviene al banco)
- prenotazione delle copie
- gestione degli account del personale e modo di accedere al sistema (dipendono dal profilo)

## Lettura

I moduli sono nell'ordine in cui conviene leggerli. Layout e profili non fanno parte del
programma: descrivono l'aspetto e i contesti d'uso.

Moduli:
1. Soci (members.uc.md): chi usa la biblioteca, i soci e il personale.
2. Catalogo (catalog.uc.md): i libri e le loro copie fisiche, con lo stato di ogni copia.
3. Prestiti (loans.uc.md): prestiti, restituzioni, multe, promemoria. È il cuore del programma.
4. Sistemi esterni (external.uc.md): la posta elettronica.
5. Interazione (interaction.uc.md): le schermate di bibliotecari e soci.
6. Funzionalità (features.uc.md): che cosa fa il sistema e che cosa ne ottiene chi lo usa.

Catalogo usa Soci; Prestiti usa Soci, Catalogo e Sistemi esterni;
Interazione usa tutti i precedenti; Funzionalità usa Soci, Catalogo e Prestiti.

Layout noti:
- layouts/classic: sobrio, denso al banco, arioso per i soci; si adatta al telefono

Profili noti:
- profiles/neighborhood.profile.uc.md: una biblioteca di quartiere, costo minimo
- profiles/national-network.profile.uc.md: la rete nazionale delle biblioteche, alta affidabilità

## Regole di progetto

Convenzioni:
- Fuso orario: Europe/Rome
- Valuta: euro
- Arrotondamento importi: al centesimo, metà per eccesso
- Calendario: giorni di calendario
- Testi senza lunghezza dichiarata: al più 200 caratteri
- Confronto testi: senza distinguere maiuscole e minuscole; spazi iniziali e finali ignorati
- Azioni non eseguibili nelle schermate: mostrate come non disponibili
- Uscita con modifiche non salvate: si chiede conferma prima di perderle

Garanzie:
- Nessuna azione confermata va persa.
- Ogni azione su Prestiti e Copie si registra con chi l'ha eseguita e quando.
- Nome, Cognome, Indirizzo email e Telefono del Socio sono dati personali.
