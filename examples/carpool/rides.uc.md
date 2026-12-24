# Modulo: Viaggi

Chi guida, chi sale su quale auto e a che ora. È il cuore del programma.

Usa: Famiglie, Allenamenti.

Regole:
- La Chiusura di una Corsa è, nella Data della Corsa, l'Inizio dell'Allenamento se il Verso è andata, la Fine dell'Allenamento se il Verso è ritorno.
- Una Corsa è aperta quando adesso è prima della Chiusura della Corsa.
- Una Corsa è annullata quando esiste un Annullamento dell'Allenamento della Corsa con Data la Data della Corsa.
- Un Figlio è da portare in una Corsa quando la Corsa non è annullata e il Figlio non ha un Esonero per la Corsa.
- Un Figlio è senza passaggio in una Corsa quando è da portare nella Corsa e non ha una Fermata in un Viaggio della Corsa.
- Una Corsa è coperta quando la somma dei Numeri di posti dei Viaggi della Corsa è almeno il numero dei Figli da portare nella Corsa.
- Il Numero di turni di una Famiglia è il numero dei Viaggi il cui Autista è un Genitore della Famiglia e la cui Corsa ha la Data nel periodo dal 28° giorno prima di oggi a oggi.

# Concetto: Viaggio

L'auto di un genitore che fa una corsa.

Ha:
- una Corsa
- un Autista (Genitore)
- un Numero di posti (numero intero da 1 a 8), altrimenti "Indica quanti figli puoi portare, da 1 a 8."

Identificato da: Autista, Corsa.

Regole:
- La Disponibilità di un Viaggio è il Numero di posti meno il numero delle Fermate del Viaggio.
- Un Genitore non può essere Autista di due Viaggi della stessa Corsa, altrimenti "Guidi già in questa corsa."
- I dati di un Allenamento con almeno un Viaggio in una Corsa aperta non possono cambiare, altrimenti "Ci sono già viaggi organizzati per questo allenamento."
- Un Allenamento con almeno un Viaggio in una Corsa aperta non può essere eliminato, altrimenti "Ci sono già viaggi organizzati per questo allenamento."

Proprietà:
- Il numero delle Fermate di un Viaggio non supera mai il Numero di posti del Viaggio.
- Una Corsa annullata non ha mai Viaggi.

## Esempi

### Un allenamento con viaggi organizzati non si elimina
Dato: come in "Primo genitore che si offre", e inoltre:
- un Viaggio per l'andata del 2027-01-12 con Autista "Carla" e Numero di posti 3
Quando: il Genitore "Dario" esegue Elimina allenamento con Allenamento "Palestra Nord".
Allora: rifiutata con "Ci sono già viaggi organizzati per questo allenamento."

### Un allenamento con viaggi organizzati non si modifica
Dato: come in "Un allenamento con viaggi organizzati non si elimina".
Quando: il Genitore "Dario" esegue Modifica allenamento con Allenamento "Palestra Nord", Giorno martedì, Luogo "Palestra Nord", Inizio 18:00 e Fine 19:30.
Allora: rifiutata con "Ci sono già viaggi organizzati per questo allenamento."

# Concetto: Fermata

Il punto in cui un figlio sale, all'andata, o scende, al ritorno.

Ha:
- un Viaggio
- un Figlio
- un Orario (ora), facoltativo

Identificato da: Figlio, Viaggio.

Proprietà:
- Un Figlio non ha mai due Fermate in Viaggi della stessa Corsa.

# Concetto: Esonero

Dice che in una corsa un figlio non ha bisogno del passaggio: non va all'allenamento, oppure lo
accompagna la famiglia per conto proprio.

Ha:
- un Figlio
- una Corsa

Identificato da: Figlio, Corsa.

Regole:
- Un Figlio non può avere due Esoneri per la stessa Corsa, altrimenti "Hai già indicato che il passaggio non serve."

# Valore: Corsa

L'andata o il ritorno di un allenamento in un giorno preciso.

Ha:
- un Allenamento
- una Data (data)
- un Verso (uno tra: andata, ritorno)

# Azione: Offri auto

Chi: un Genitore.

Richiede:
- una Corsa
- un Numero di posti (numero intero da 1 a 8), altrimenti "Indica quanti figli puoi portare, da 1 a 8."

Quando:
- il giorno della settimana della Data della Corsa è il Giorno dell'Allenamento, altrimenti "In questa data l'allenamento non c'è."
- la Corsa non è annullata, altrimenti "L'allenamento di questo giorno è annullato."
- la Corsa è aperta, altrimenti "Questa corsa è già chiusa."
- la Data della Corsa è al più 28 giorni dopo oggi, altrimenti "Si organizzano solo le prossime 4 settimane."
- la Corsa non è coperta, altrimenti "I posti bastano già per tutti."
- il Numero di posti è almeno il numero dei Figli senza passaggio nella Corsa della Famiglia del Genitore che esegue, altrimenti "I posti devono bastare almeno per i tuoi figli."

Effetto:
- si crea un Viaggio con Corsa la Corsa, Autista il Genitore che esegue, Numero di posti il Numero di posti
- per ogni Figlio senza passaggio nella Corsa della Famiglia del Genitore che esegue si crea una Fermata con Viaggio il Viaggio creato, Figlio il Figlio

Restituisce: il Viaggio creato.

## Esempi

### Primo genitore che si offre
Dato:
- adesso è 2027-01-10 12:00
- un Allenamento "Palestra Nord" con Giorno martedì, Inizio 17:30 e Fine 19:00
- un Genitore "Carla" e un Figlio "Luca" della Famiglia "Rossi"
- un Genitore "Dario" e un Figlio "Sara" della Famiglia "Bianchi"
- un Genitore "Elena" e un Figlio "Pietro" della Famiglia "Verdi"
- un Genitore "Fabio" e un Figlio "Marta" della Famiglia "Neri"
Quando: il Genitore "Carla" esegue Offri auto con Corsa l'andata del 2027-01-12 di "Palestra Nord" e Numero di posti 3.
Allora:
- esiste un Viaggio con Autista "Carla" e Numero di posti 3
- il Viaggio di "Carla" ha una Fermata del Figlio "Luca", senza Orario
- i Figli "Sara", "Pietro" e "Marta" sono senza passaggio nella Corsa

### Offerta dopo quella di Dario
Dato: come in "Primo genitore che si offre", e inoltre:
- un Viaggio per l'andata del 2027-01-12 con Autista "Dario", Numero di posti <Posti di Dario> e una Fermata del Figlio "Sara"
Quando: il Genitore "Carla" esegue Offri auto con Corsa l'andata del <Data> di "Palestra Nord" e Numero di posti <Posti>.

| Posti di Dario | Data | Posti | Allora |
|---:|---|---:|---|
| 3 | 2027-01-12 | 1 | esiste un Viaggio con Autista "Carla" e Numero di posti 1 |
| 4 | 2027-01-12 | 3 | rifiutata con "I posti bastano già per tutti." |
| 3 | 2027-01-12 | 0 | rifiutata con "Indica quanti figli puoi portare, da 1 a 8." |
| 3 | 2027-01-05 | 3 | rifiutata con "Questa corsa è già chiusa." |
| 3 | 2027-02-09 | 3 | rifiutata con "Si organizzano solo le prossime 4 settimane." |
| 3 | 2027-01-13 | 3 | rifiutata con "In questa data l'allenamento non c'è." |

### Posti che non bastano per i propri figli
Dato: come in "Primo genitore che si offre", e inoltre:
- un Figlio "Giulia" della Famiglia "Rossi"
Quando: il Genitore "Carla" esegue Offri auto con Corsa l'andata del 2027-01-12 di "Palestra Nord" e Numero di posti 1.
Allora: rifiutata con "I posti devono bastare almeno per i tuoi figli."

### Offerta per un allenamento annullato
Dato: come in "Primo genitore che si offre", e inoltre:
- un Annullamento di "Palestra Nord" con Data 2027-01-12
Quando: il Genitore "Carla" esegue Offri auto con Corsa l'andata del 2027-01-12 di "Palestra Nord" e Numero di posti 3.
Allora: rifiutata con "L'allenamento di questo giorno è annullato."

### Due auto dello stesso genitore
Dato: come in "Primo genitore che si offre", e inoltre:
- un Viaggio per l'andata del 2027-01-12 con Autista "Carla", Numero di posti 3 e una Fermata del Figlio "Luca"
Quando: il Genitore "Carla" esegue Offri auto con Corsa l'andata del 2027-01-12 di "Palestra Nord" e Numero di posti 1.
Allora: rifiutata con "Guidi già in questa corsa."

# Azione: Cambia posti

Chi guida corregge i posti offerti senza lasciare a piedi chi è già a bordo.

Chi: un Genitore.

Richiede:
- un Viaggio
- un Numero di posti (numero intero da 1 a 8), altrimenti "Indica quanti figli puoi portare, da 1 a 8."

Quando:
- l'Autista del Viaggio è il Genitore che esegue, altrimenti "Puoi cambiare solo la tua auto."
- la Corsa del Viaggio è aperta, altrimenti "Questa corsa è già chiusa."
- il Numero di posti è almeno il numero delle Fermate del Viaggio, altrimenti "Ci sono già più figli a bordo."

Effetto:
- il Numero di posti del Viaggio diventa il Numero di posti

## Esempi

### Posti corretti
Dato: come in "Auto piena".
Quando: il Genitore "Carla" esegue Cambia posti con il Viaggio di "Carla" e Numero di posti <Posti>.

| Posti | Allora |
|---:|---|
| 3 | la Disponibilità del Viaggio di "Carla" è 1 |
| 2 | la Disponibilità del Viaggio di "Carla" è 0 |
| 1 | rifiutata con "Ci sono già più figli a bordo." |
| 0 | rifiutata con "Indica quanti figli puoi portare, da 1 a 8." |

### Posti dell'auto di un altro
Dato: come in "Auto piena".
Quando: il Genitore "Dario" esegue Cambia posti con il Viaggio di "Carla" e Numero di posti 3.
Allora: rifiutata con "Puoi cambiare solo la tua auto."

### Posti cambiati a corsa chiusa
Dato: come in "Auto piena", e inoltre:
- adesso è 2027-01-12 17:30
Quando: il Genitore "Carla" esegue Cambia posti con il Viaggio di "Carla" e Numero di posti 3.
Allora: rifiutata con "Questa corsa è già chiusa."

# Azione: Ritira auto

I figli che erano sull'auto tornano senza passaggio.

Chi: un Genitore.

Richiede:
- un Viaggio

Quando:
- l'Autista del Viaggio è il Genitore che esegue, altrimenti "Puoi ritirare solo la tua auto."
- la Corsa del Viaggio è aperta, altrimenti "Questa corsa è già chiusa."

Effetto:
- per ogni Fermata del Viaggio si elimina la Fermata
- si elimina il Viaggio

## Esempi

### Chi guida non può più
Dato: come in "Primo genitore che si offre", e inoltre:
- un Viaggio per l'andata del 2027-01-12 con Autista "Carla", Numero di posti 4 e le Fermate dei Figli "Luca" e "Sara"
Quando: il Genitore "Carla" esegue Ritira auto con il Viaggio di "Carla".
Allora:
- non esiste un Viaggio con Autista "Carla"
- i Figli "Luca" e "Sara" sono senza passaggio nella Corsa

### Auto di un altro genitore
Dato: come in "Chi guida non può più".
Quando: il Genitore "Dario" esegue Ritira auto con il Viaggio di "Carla".
Allora: rifiutata con "Puoi ritirare solo la tua auto."

### Ritiro a corsa chiusa
Dato: come in "Chi guida non può più", e inoltre:
- adesso è 2027-01-12 17:30
Quando: il Genitore "Carla" esegue Ritira auto con il Viaggio di "Carla".
Allora: rifiutata con "Questa corsa è già chiusa."

# Azione: Fai salire

Chi: un Genitore.

Richiede:
- un Viaggio
- un Figlio

Quando:
- la Famiglia del Figlio è la Famiglia del Genitore che esegue, altrimenti "Puoi decidere solo per i tuoi figli."
- la Corsa del Viaggio è aperta, altrimenti "Questa corsa è già chiusa."
- il Figlio è da portare nella Corsa del Viaggio, altrimenti "Hai indicato che il passaggio non serve."
- il Figlio è senza passaggio nella Corsa del Viaggio, altrimenti "Tuo figlio è già su un'auto."
- la Disponibilità del Viaggio è almeno 1, altrimenti "Su quest'auto non ci sono più posti."

Effetto:
- si crea una Fermata con Viaggio il Viaggio, Figlio il Figlio

Restituisce: la Fermata creata.

## Esempi

### Sara sale con Carla
Dato: come in "Primo genitore che si offre", e inoltre:
- un Viaggio per l'andata del 2027-01-12 con Autista "Carla", Numero di posti 2 e una Fermata del Figlio "Luca"
Quando: il Genitore "Dario" esegue Fai salire con il Viaggio di "Carla" e Figlio "Sara".
Allora:
- il Viaggio di "Carla" ha una Fermata del Figlio "Sara", senza Orario
- la Disponibilità del Viaggio di "Carla" è 0

### Auto piena
Dato: come in "Sara sale con Carla", e inoltre:
- una Fermata del Figlio "Sara" nel Viaggio di "Carla"
Quando: il Genitore "Elena" esegue Fai salire con il Viaggio di "Carla" e Figlio "Pietro".
Allora: rifiutata con "Su quest'auto non ci sono più posti."

### Figlio già su un'auto
Dato: come in "Auto piena".
Quando: il Genitore "Dario" esegue Fai salire con il Viaggio di "Carla" e Figlio "Sara".
Allora: rifiutata con "Tuo figlio è già su un'auto."

### Figlio che non ha bisogno del passaggio
Dato: come in "Sara sale con Carla", e inoltre:
- un Esonero del Figlio "Sara" per l'andata del 2027-01-12
Quando: il Genitore "Dario" esegue Fai salire con il Viaggio di "Carla" e Figlio "Sara".
Allora: rifiutata con "Hai indicato che il passaggio non serve."

### Figlio di un'altra famiglia da far salire
Dato: come in "Sara sale con Carla".
Quando: il Genitore "Elena" esegue Fai salire con il Viaggio di "Carla" e Figlio "Sara".
Allora: rifiutata con "Puoi decidere solo per i tuoi figli."

### Salita a corsa chiusa
Dato: come in "Sara sale con Carla", e inoltre:
- adesso è 2027-01-12 17:30
Quando: il Genitore "Dario" esegue Fai salire con il Viaggio di "Carla" e Figlio "Sara".
Allora: rifiutata con "Questa corsa è già chiusa."

# Azione: Fai scendere

Il figlio lascia l'auto e torna senza passaggio.

Chi: un Genitore.

Richiede:
- una Fermata

Quando:
- la Famiglia del Figlio della Fermata è la Famiglia del Genitore che esegue, altrimenti "Puoi decidere solo per i tuoi figli."
- la Corsa del Viaggio della Fermata è aperta, altrimenti "Questa corsa è già chiusa."

Effetto:
- si elimina la Fermata

## Esempi

### Sara lascia l'auto di Carla
Dato: come in "Auto piena".
Quando: il Genitore "Dario" esegue Fai scendere con la Fermata del Figlio "Sara".
Allora:
- il Figlio "Sara" è senza passaggio nella Corsa
- la Disponibilità del Viaggio di "Carla" è 1

### Figlio di un'altra famiglia da far scendere
Dato: come in "Auto piena".
Quando: il Genitore "Elena" esegue Fai scendere con la Fermata del Figlio "Sara".
Allora: rifiutata con "Puoi decidere solo per i tuoi figli."

### Discesa a corsa chiusa
Dato: come in "Auto piena", e inoltre:
- adesso è 2027-01-12 17:30
Quando: il Genitore "Dario" esegue Fai scendere con la Fermata del Figlio "Sara".
Allora: rifiutata con "Questa corsa è già chiusa."

# Azione: Fissa orario

Chi guida dice a che ora passa a prendere il figlio, o a che ora lo riporta a casa.

Chi: un Genitore.

Richiede:
- una Fermata
- un Orario (ora)

Quando:
- l'Autista del Viaggio della Fermata è il Genitore che esegue, altrimenti "Gli orari li fissa chi guida."
- la Corsa del Viaggio della Fermata è aperta, altrimenti "Questa corsa è già chiusa."
- il Verso della Corsa è ritorno o l'Orario è prima dell'Inizio dell'Allenamento, altrimenti "All'andata si passa prima dell'inizio dell'allenamento."
- il Verso della Corsa è andata o l'Orario è dopo la Fine dell'Allenamento, altrimenti "Al ritorno si arriva dopo la fine dell'allenamento."

Effetto:
- l'Orario della Fermata diventa l'Orario

## Esempi

### Orari dell'andata
Dato: come in "Auto piena".
Quando: il Genitore "Carla" esegue Fissa orario con la Fermata del Figlio "Sara" e Orario <Orario>.

| Orario | Allora |
|---|---|
| 17:05 | l'Orario della Fermata del Figlio "Sara" è 17:05 |
| 17:30 | rifiutata con "All'andata si passa prima dell'inizio dell'allenamento." |

### Orari del ritorno
Dato: come in "Primo genitore che si offre", e inoltre:
- un Viaggio per il ritorno del 2027-01-12 con Autista "Dario", Numero di posti 4 e le Fermate dei Figli "Sara" e "Luca"
Quando: il Genitore "Dario" esegue Fissa orario con la Fermata del Figlio "Luca" e Orario <Orario>.

| Orario | Allora |
|---|---|
| 19:20 | l'Orario della Fermata del Figlio "Luca" è 19:20 |
| 19:00 | rifiutata con "Al ritorno si arriva dopo la fine dell'allenamento." |

### Orario fissato da chi non guida
Dato: come in "Auto piena".
Quando: il Genitore "Dario" esegue Fissa orario con la Fermata del Figlio "Sara" e Orario 17:05.
Allora: rifiutata con "Gli orari li fissa chi guida."

### Orario a corsa chiusa
Dato: come in "Auto piena", e inoltre:
- adesso è 2027-01-12 17:30
Quando: il Genitore "Carla" esegue Fissa orario con la Fermata del Figlio "Sara" e Orario 17:05.
Allora: rifiutata con "Questa corsa è già chiusa."

# Azione: Rinuncia al passaggio

Chi: un Genitore.

Richiede:
- un Figlio
- una Corsa

Quando:
- la Famiglia del Figlio è la Famiglia del Genitore che esegue, altrimenti "Puoi decidere solo per i tuoi figli."
- il giorno della settimana della Data della Corsa è il Giorno dell'Allenamento, altrimenti "In questa data l'allenamento non c'è."
- la Corsa non è annullata, altrimenti "L'allenamento di questo giorno è annullato."
- la Corsa è aperta, altrimenti "Questa corsa è già chiusa."
- la Data della Corsa è al più 28 giorni dopo oggi, altrimenti "Si organizzano solo le prossime 4 settimane."

Effetto:
- si crea un Esonero con Figlio il Figlio, Corsa la Corsa
- per ogni Fermata del Figlio in un Viaggio della Corsa si elimina la Fermata

## Esempi

### Al ritorno lo prendo io
Dato: come in "Orari del ritorno".
Quando: il Genitore "Carla" esegue Rinuncia al passaggio con Figlio "Luca" e Corsa il ritorno del 2027-01-12 di "Palestra Nord".
Allora:
- il Figlio "Luca" non è da portare nella Corsa
- il Viaggio di "Dario" non ha una Fermata del Figlio "Luca"

### Rinunce non accettate
Dato: come in "Primo genitore che si offre".
Quando: il Genitore "Carla" esegue Rinuncia al passaggio con Figlio <Figlio> e Corsa l'andata del <Data> di "Palestra Nord".

| Figlio | Data | Allora |
|---|---|---|
| "Sara" | 2027-01-12 | rifiutata con "Puoi decidere solo per i tuoi figli." |
| "Luca" | 2027-01-13 | rifiutata con "In questa data l'allenamento non c'è." |
| "Luca" | 2027-01-05 | rifiutata con "Questa corsa è già chiusa." |
| "Luca" | 2027-02-09 | rifiutata con "Si organizzano solo le prossime 4 settimane." |

### Rinuncia ripetuta
Dato: come in "Primo genitore che si offre", e inoltre:
- un Esonero del Figlio "Luca" per l'andata del 2027-01-12
Quando: il Genitore "Carla" esegue Rinuncia al passaggio con Figlio "Luca" e Corsa l'andata del 2027-01-12 di "Palestra Nord".
Allora: rifiutata con "Hai già indicato che il passaggio non serve."

### Rinuncia per un allenamento annullato
Dato: come in "Offerta per un allenamento annullato".
Quando: il Genitore "Carla" esegue Rinuncia al passaggio con Figlio "Luca" e Corsa l'andata del 2027-01-12 di "Palestra Nord".
Allora: rifiutata con "L'allenamento di questo giorno è annullato."

# Azione: Richiedi passaggio

Annulla una rinuncia: il figlio torna da portare.

Chi: un Genitore.

Richiede:
- un Esonero

Quando:
- la Famiglia del Figlio dell'Esonero è la Famiglia del Genitore che esegue, altrimenti "Puoi decidere solo per i tuoi figli."
- la Corsa dell'Esonero è aperta, altrimenti "Questa corsa è già chiusa."

Effetto:
- si elimina l'Esonero

## Esempi

### Il passaggio serve di nuovo
Dato: come in "Rinuncia ripetuta".
Quando: il Genitore "Carla" esegue Richiedi passaggio con l'Esonero del Figlio "Luca".
Allora: il Figlio "Luca" è senza passaggio nella Corsa

### Richiesta per il figlio di un altro
Dato: come in "Rinuncia ripetuta".
Quando: il Genitore "Dario" esegue Richiedi passaggio con l'Esonero del Figlio "Luca".
Allora: rifiutata con "Puoi decidere solo per i tuoi figli."

### Richiesta a corsa chiusa
Dato: come in "Rinuncia ripetuta", e inoltre:
- adesso è 2027-01-12 17:30
Quando: il Genitore "Carla" esegue Richiedi passaggio con l'Esonero del Figlio "Luca".
Allora: rifiutata con "Questa corsa è già chiusa."

# Reazione: Figlio tolto

Un figlio che lascia la squadra lascia anche le auto su cui doveva salire.

Quando: si elimina un Figlio.

Effetto:
- per ogni Fermata del Figlio si elimina la Fermata
- per ogni Esonero del Figlio si elimina l'Esonero

## Esempi

### Il posto di un figlio tolto si libera
Dato: come in "Auto piena".
Quando: il Genitore "Dario" esegue Togli figlio con Figlio "Sara".
Allora: la Disponibilità del Viaggio di "Carla" è 1

# Reazione: Allenamento eliminato

Quando: si elimina un Allenamento.

Effetto:
- per ogni Fermata di un Viaggio di una Corsa dell'Allenamento si elimina la Fermata
- per ogni Viaggio di una Corsa dell'Allenamento si elimina il Viaggio
- per ogni Esonero di una Corsa dell'Allenamento si elimina l'Esonero

## Esempi

### I viaggi passati si eliminano con l'allenamento
Dato: come in "Primo genitore che si offre", e inoltre:
- un Viaggio per l'andata del 2027-01-05 con Autista "Carla" e Numero di posti 3
Quando: il Genitore "Carla" esegue Elimina allenamento con Allenamento "Palestra Nord".
Allora: non esiste nessun Viaggio

# Reazione: Allenamento annullato

Le auto già offerte per quel giorno si tolgono. Le rinunce restano: valgono se l'allenamento si
ripristina.

Quando: si crea un Annullamento.

Effetto:
- per ogni Fermata di un Viaggio di una Corsa dell'Allenamento dell'Annullamento con Data la Data dell'Annullamento si elimina la Fermata
- per ogni Viaggio di una Corsa dell'Allenamento dell'Annullamento con Data la Data dell'Annullamento si elimina il Viaggio

## Esempi

### Le auto di un giorno annullato si tolgono
Dato: come in "Auto piena", e inoltre:
- un Viaggio per l'andata del 2027-01-19 con Autista "Dario" e Numero di posti 3
Quando: il Genitore "Elena" esegue Annulla allenamento con Allenamento "Palestra Nord" e Data 2027-01-12.
Allora:
- non esiste un Viaggio con Autista "Carla"
- esiste un Viaggio con Autista "Dario"

# Interrogazione: Settimana

Chi: un Genitore.

Riceve: un Lunedì (data).
Elenca: le Corse degli Allenamenti con Data dal Lunedì indicato alla domenica seguente, inclusa.
Ordinati per: Data, dal meno recente; poi Inizio dell'Allenamento, dal meno recente; poi Verso, prima andata.
Per ognuno:
- la Data, il Verso
- il Luogo, l'Inizio e la Fine dell'Allenamento
- "annullato" se la Corsa è annullata
- il numero dei Viaggi della Corsa
- i Viaggi della Corsa: Autista, Disponibilità, Fermate con il Figlio e l'Orario
- i Figli senza passaggio nella Corsa
- i Figli con un Esonero per la Corsa

## Esempi

### Una settimana
Dato: come in "Auto piena".
Quando: il Genitore "Elena" esegue Settimana con Lunedì 2027-01-11.
Allora:

| Data | Verso | Numero dei Viaggi | Figli senza passaggio |
|---|---|---:|---|
| 2027-01-12 | andata | 1 | "Pietro", "Marta" |
| 2027-01-12 | ritorno | 0 | "Luca", "Sara", "Pietro", "Marta" |

### Una settimana con l'allenamento annullato
Dato: come in "Offerta per un allenamento annullato".
Quando: il Genitore "Elena" esegue Settimana con Lunedì 2027-01-11.
Allora:

| Data | Verso | Annullato | Numero dei Viaggi | Figli senza passaggio |
|---|---|---|---:|---|
| 2027-01-12 | andata | annullato | 0 | |
| 2027-01-12 | ritorno | annullato | 0 | |

# Interrogazione: Turni

Quante corse ha guidato ogni famiglia nelle ultime 4 settimane, oggi escluso. Informa soltanto:
nessuno è obbligato a guidare.

Chi: un Genitore.

Elenca: le Famiglie.
Ordinati per: Numero di turni, dal minore; poi Nome, alfabetico.
Per ognuno:
- il Nome della Famiglia
- il Numero di turni della Famiglia

## Esempi

### Turni delle ultime 4 settimane
Contano le corse di tutti i genitori della famiglia, non quelle future né le più vecchie.

Dato: come in "Primo genitore che si offre", e inoltre:
- un Genitore "Enrico" della Famiglia "Rossi"
- un Viaggio per l'andata del 2027-01-05 con Autista "Carla" e Numero di posti 3
- un Viaggio per il ritorno del 2026-12-15 con Autista "Enrico" e Numero di posti 3
- un Viaggio per l'andata del 2026-12-15 con Autista "Elena" e Numero di posti 3
- un Viaggio per l'andata del 2026-12-08 con Autista "Dario" e Numero di posti 3
- un Viaggio per il ritorno del 2027-01-12 con Autista "Dario" e Numero di posti 3
Quando: il Genitore "Fabio" esegue Turni.
Allora:

| Nome | Numero di turni |
|---|---:|
| "Bianchi" | 0 |
| "Neri" | 0 |
| "Verdi" | 1 |
| "Rossi" | 2 |
