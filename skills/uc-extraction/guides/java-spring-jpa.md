# Guida: Java con Spring e JPA

Vale per Spring / Spring Boot (anche versioni vecchie), JPA (Hibernate, EclipseLink), JAX-RS.
Inventario: `scripts/inv_java.py` → `java.json`, `java.md`.

## Dove sta ogni strato

| Strato | Dove cercare |
|---|---|
| 1. Dati e regole | Classi `@Entity`/`@Embeddable` (tabella, campi, relazioni, `@Version`); validazioni `@NotNull`, `@Size`, `@Pattern`; controlli `if … throw` nei servizi |
| 2. Comportamento | Classi `@Service` e i loro metodi pubblici; `@Transactional` (confini delle azioni); `@Scheduled`, `@EventListener`, listener JMS/Kafka (reazioni) |
| 3. Verso l'esterno | `@RestController`, `@Controller`, risorse JAX-RS (`@Path`); client HTTP (`RestTemplate`, `WebClient`, `HttpClient`), invio posta, code |
| 4. Verso l'interno | Sicurezza: `@PreAuthorize`, `@Secured`, configurazioni `HttpSecurity`; servizi che calcolano menu e permessi |
| Profilo | `application*.properties`/`.yml` per ambiente, profili Spring (`@Profile`) |

## Insidie note

- **Moduli dichiarati come dipendenze ma assenti dai sorgenti.** Leggere tutti i `pom.xml` /
  `build.gradle`: ogni dipendenza con lo stesso `groupId` del progetto deve essere presente.
  Se manca, i suoi endpoint e la sua logica mancano: annotarlo in `origin.md` e cercare i
  sorgenti prima di estrarre gli strati che ne dipendono.
- **Endpoint chiamati dal frontend ma non esposti da nessun sorgente**: confrontare i
  percorsi dell'inventario del frontend con quelli di `java.md` (lo fa `api-comparison.md`).
  Ogni percorso senza corrispondenza è un segnale del punto precedente. Se il frontend era
  sviluppato contro un servizio simulato, il suo contratto e le sue risposte colmano la forma dei
  dati, non il comportamento (SKILL.md, "Fonti aggiuntive").
- **Entità generate da strumenti** (NetBeans, Eclipse): `@NamedQuery` per ogni colonna, campi
  `BigDecimal` per gli ID. Le query generate sono accidentali (A-03); quelle scritte a mano
  vanno lette.
- **Provider di autenticazione multipli** (di prova, di produzione, per cliente): sono varianti
  di profilo (C-53, A-09).
- **Codice di test** dentro `src/test`: separato dall'inventario, fonte di esempi (A-08).
