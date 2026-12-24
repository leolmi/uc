# Componenti

Senza layout: per ogni schermata e sua voce. HTML semplice, nessuna libreria grafica (D-05).

| Schermata | Voce | Componente |
|---|---|---|
| (tutte) | conferme | finestra `<dialog>` con "Conferma" e "Annulla" |
| (tutte) | rifiuti | sotto il campo, per i moduli; avviso in basso, per i pulsanti |
| (tutte) | azioni non eseguibili | pulsante tratteggiato; premuto, dice il motivo |
| Settimana | (schermata) | `#/week/<lunedì>`: un riquadro per Corsa, raggruppati per giorno |
| Settimana | avvisi | striscia colorata nel riquadro della Corsa, o in cima alla pagina |
| Settimana | altre settimane, Allenamenti, Gruppo | collegamenti |
| Dettaglio corsa | (schermata) | `#/run/<allenamento>/<data>/<verso>`: un riquadro per Viaggio |
| Dettaglio corsa | Offri auto | modulo con "Numero di posti" |
| Dettaglio corsa | Fissa orario | campo ora e pulsante in ogni Fermata |
| Dettaglio corsa | Fai salire, Rinuncia al passaggio | un pulsante per ciascun proprio Figlio |
| Dettaglio corsa | Fai scendere, Richiedi passaggio | pulsante accanto al Figlio |
| Dettaglio corsa | Ritira auto | pulsante, solo nel proprio Viaggio |
| Allenamenti | (schermata) | `#/practices`: un riquadro per Allenamento |
| Allenamenti | Aggiungi allenamento, Modifica allenamento | modulo: scelta del Giorno, testo, due campi ora; la modifica è richiudibile |
| Allenamenti | Elimina allenamento | pulsante |
| Gruppo | (schermata) | `#/group`: un riquadro per Famiglia |
| Gruppo | Aggiungi figlio, genitore, famiglia | moduli con campi di testo |
| Gruppo | Togli figlio | pulsante accanto a ciascun proprio Figlio |
| Gruppo | collegamento personale (D-03) | riquadro evidenziato con "Copia", mostrato una volta sola |
