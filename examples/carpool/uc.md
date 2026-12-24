# Programma: Passaggi

Un gruppo di famiglie organizza da sé, settimana per settimana, i passaggi in auto dei figli
agli allenamenti.

Versione: 0.2
Versione UC: 0.1
Lingua: italiano

## Intento

Alcune famiglie della stessa zona hanno i figli nella stessa squadra. Ogni settimana, negli
stessi giorni e orari, qualcuno deve portarli all'allenamento e qualcuno riportarli a casa.
Oggi ci si accorda a voce o per messaggi: non è chiaro chi guida, chi è rimasto senza
passaggio e a che ora bisogna farsi trovare pronti, e si finisce per muovere più auto del
necessario.

Passaggi mostra la settimana del gruppo: gli allenamenti, chi guida all'andata, chi al
ritorno, chi sale su quale auto e a che ora. I genitori si offrono di guidare; il programma fa
vedere chi è ancora senza passaggio e quante auto si usano, così ne bastano il meno possibile.

Fuori perimetro:
- proporre o assegnare i turni al posto dei genitori
- calcolare percorsi, distanze e orari di passaggio
- dividere le spese dei viaggi
- gestire più di un gruppo
- inviare avvisi e messaggi ai genitori
- modo di accedere al sistema (dipende dal profilo)
- togliere famiglie e genitori dal gruppo

## Lettura

Moduli:
1. Famiglie (families.uc.md): chi fa parte del gruppo, genitori e figli.
2. Allenamenti (practices.uc.md): giorni, luoghi e orari, uguali ogni settimana, e i giorni in cui saltano.
3. Viaggi (rides.uc.md): chi guida, chi sale e a che ora. È il cuore del programma.
4. Interazione (interaction.uc.md): le schermate dei genitori.
5. Funzionalità (features.uc.md): che cosa fa il programma e che cosa ne ottiene un genitore.

Allenamenti usa Famiglie; Viaggi usa Famiglie e Allenamenti; Interazione usa tutti i
precedenti; Funzionalità usa Famiglie, Allenamenti e Viaggi.

Profili noti:
- profiles/small-team.profile.uc.md: un piccolo gruppo, in rete, ognuno con il proprio accesso

## Regole di progetto

Convenzioni:
- Fuso orario: Europe/Rome
- Testi senza lunghezza dichiarata: al più 200 caratteri
- Confronto testi: senza distinguere maiuscole e minuscole; spazi iniziali e finali ignorati
- Calendario: giorni di calendario
- Azioni non eseguibili nelle schermate: mostrate come non disponibili
- Uscita con modifiche non salvate: si chiede conferma prima di perderle
