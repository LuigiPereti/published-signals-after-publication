# I segnali pubblicati, dopo la pubblicazione: protocollo

Ricerca su dati storici, non consulenza: nulla di ciò che segue è un consiglio di investimento.

Scritto l'8 dicembre 2026, prima di scaricare i dati e prima di qualsiasi conto, da un modello di intelligenza artificiale
(Claude, di Anthropic, modello `claude-opus-5-5`), su richiesta e sotto la direzione di una persona che pubblica
con lo pseudonimo Luigi Pereti.

È un lavoro a sé. Nasce da uno studio preregistrato su semplici regole sistematiche di investimento, dello stesso autore,
di cui segue il metodo: regole e criteri scritti prima, una sola esecuzione, ogni esecuzione sui dati veri annotata in un registro.
Quello studio conta otto prove e 37 righe di registro; questa è la nona prova fatta dallo stesso ricercatore, e va letta sapendolo.

## Domanda

Centinaia di articoli accademici hanno indicato caratteristiche delle azioni ("segnali") che in passato hanno previsto i rendimenti.
Dopo che questi segnali sono stati pubblicati, hanno continuato a rendere?

## Dati

[Open Source Asset Pricing](https://www.openassetpricing.com/data/) (Chen e Zimmermann, 2022), versione di ottobre 2026
(`Data-Release-2026.10`), dall'archivio pubblico su Hugging Face `OpenSourceAP/CrossSection`. Licenza CC BY 4.0, nessuna iscrizione.
Il progetto rifà i segnali degli articoli originali sulle azioni statunitensi e, per ciascuno, calcola il rendimento mensile
di un portafoglio che compra le azioni favorite dal segnale e vende allo scoperto le sfavorite ("lungo e corto"),
costruito come nell'articolo originale.

File usati:

| File | Contenuto |
|---|---|
| `SignalDoc.csv` | Una riga per segnale: categoria, articolo, anno di pubblicazione, periodo studiato dall'articolo |
| `Portfolios/Full Sets OP/PredictorLSretWide.parquet` | Rendimento mensile lungo e corto dei segnali, una colonna per segnale, in percentuale |
| `Portfolios/Full Sets OP/PlaceboPortsFull.parquet` | Lo stesso per i "placebo" (righe con `port` uguale a `LS`) |
| `Portfolios/Full Sets Alt/PredictorAltPorts_LiqScreen_ME_gt_NYSE20pct.parquet` | I segnali rifatti sulle sole società grandi (righe con `port` uguale a `LS`) |

Di ogni file scaricato si annota nel registro l'impronta SHA-256. I dati non vengono ripubblicati.

Dalla documentazione, letta prima di scrivere: i segnali ("Predictor") sono 212, pubblicati fra il 1973 e il 2016; i placebo sono 114,
cioè segnali che gli articoli originali non davano per chiaramente validi; la maggior parte dei dati arriva a dicembre 2025;
i segnali basati sui dati delle opzioni si fermano a dicembre 2022 e pochi altri si fermano prima.

## Finestra

Da gennaio 2017 a dicembre 2025: 108 mesi. È fissata dai dati, non scelta: il 2017 è il primo anno in cui tutti i segnali
sono già stati pubblicati, e dicembre 2025 è l'ultimo mese disponibile.

## Quali segnali entrano

- **Segnali**: le righe di `SignalDoc.csv` con `Cat.Signal` uguale a `Predictor` e anno di pubblicazione (`Year`) non oltre il 2016.
- **Placebo**: le righe con `Cat.Signal` uguale a `Placebo` e anno di pubblicazione non oltre il 2016.
- **Completi**: entrano nei conti principali solo i segnali (e i placebo) con un rendimento in tutti i 108 mesi della finestra.
  Gli altri sono elencati per nome e mostrati a parte, sui mesi che hanno; non vengono sostituiti.
- Il conto si fa comunque, qualunque sia il numero di segnali completi: il numero viene dichiarato.

## Misure

Tutti i rendimenti sono quelli dell'archivio, in percentuale al mese, **al lordo dei costi**. Un portafoglio lungo e corto
si finanzia da sé, quindi il suo rendimento è già un rendimento in eccesso: non si sottrae il tasso privo di rischio.

1. **Il paniere dei segnali.** Ogni mese, la media semplice dei rendimenti di tutti i segnali completi. È una serie di 108 mesi.
   Di questa serie: rendimento medio, volatilità, indice di Sharpe annualizzato (media diviso deviazione standard, per radice di 12),
   perdita massima. Intervallo al 95% dello Sharpe con ricampionamento circolare a blocchi di 12 mesi, 2.000 ripetizioni, seme 0:
   lo stesso metodo dello studio.
2. **Quanto resta.** Per ogni segnale completo, il rendimento medio nel periodo studiato dal suo articolo
   (da gennaio di `SampleStartYear` a dicembre di `SampleEndYear`, sui dati rifatti e non sul numero dichiarato dagli autori)
   e il rendimento medio nella finestra. Il rapporto è la media sui segnali dei rendimenti nella finestra, divisa per la media
   sui segnali dei rendimenti nel periodo studiato: rapporto fra medie, non media dei rapporti, perché i rapporti dei singoli
   segnali esplodono quando il denominatore è piccolo. Entrano nel rapporto solo i segnali con almeno 60 mesi di dati
   nel periodo studiato; gli altri sono elencati. Intervallo al 95% del rapporto: stesso ricampionamento, applicato ai mesi
   della finestra, tenendo fermo il denominatore.
3. **Il controllo.** Il paniere dei placebo completi, costruito allo stesso modo, nella stessa finestra. Differenza di Sharpe
   fra paniere dei segnali e paniere dei placebo, con intervallo al 95% da ricampionamento appaiato (gli stessi mesi per entrambi).

## Criteri, scritti prima

**Esito principale**, sul paniere dei segnali nella finestra, con le stesse tre classi dello studio:

- **CONFERMATO**: lo Sharpe è positivo e l'intervallo al 95% esclude lo zero.
- **DEBOLE**: lo Sharpe è positivo ma l'intervallo include lo zero.
- **NON CONFERMATO**: lo Sharpe è zero o negativo.

**Seconda lettura, quanto resta**:

- **RESTA PIÙ DELLA METÀ**: il rapporto è almeno 0,5.
- **RESTA MENO DELLA METÀ**: il rapporto è fra 0 e 0,5.
- **NON RESTA NULLA**: il rapporto è zero o negativo.

**Terza lettura, il controllo**:

- **LA PUBBLICAZIONE DISTINGUE**: lo Sharpe del paniere dei segnali supera quello dei placebo e l'intervallo della differenza esclude lo zero.
- **NON DISTINGUE**: in ogni altro caso.

Solo l'esito principale è il verdetto. Le altre due letture servono a interpretarlo.

## Confronti descrittivi, senza verdetto

- Il rendimento medio dei segnali in quattro periodi: quello studiato dall'articolo; fra la fine di quel periodo e l'anno
  di pubblicazione compreso; dall'anno dopo la pubblicazione al 2016; la finestra 2017–2025.
- La quota di segnali completi con rendimento medio positivo nella finestra.
- Il paniere per tipo di dati usati (`Cat.Data`) e separatamente per i segnali che l'archivio classifica come chiari (`1_clear`) e probabili (`2_likely`).
- Lo Sharpe del paniere in tre sottoperiodi: 2017–2019, 2020–2022, 2023–2025.
- Il paniere rifatto sulle sole società grandi (capitalizzazione sopra il ventesimo percentile della borsa di New York),
  come indicazione di quanto del risultato dipenda dalle azioni piccole e costose da trattare.
- I segnali incompleti, sui mesi che hanno.

## Che cosa questa prova non può dire

- **Non conta i costi.** I dati gratuiti non permettono di calcolarli: servirebbero i dati sulle singole azioni. Ogni risultato
  positivo è quindi un tetto, non una stima di guadagno. Qualunque sia l'esito, non se ne potrà concludere che i segnali siano
  redditizi dopo i costi.
- **Non è una strategia rifacibile da un privato.** Sono portafogli teorici di centinaia di azioni americane, con vendite allo scoperto.
- **Il paniere pesa tutti i segnali allo stesso modo**, senza correggere per la loro volatilità: i segnali più volatili contano di più.
  È la scelta più semplice, e non viene cambiata a risultati visti.
- **Molti segnali si somigliano.** 212 segnali non sono 212 scommesse indipendenti: l'ampiezza dell'intervallo lo misura sui mesi, non sui segnali.
- **I dati vengono rivisti** a ogni versione dell'archivio (26 segnali su 212 in quest'ultima). Il conto vale per la versione di ottobre 2026.

## Che cosa so già, e che cosa ho già visto

- **La letteratura.** Il modello che scrive conosce gli studi sull'argomento: in media, dopo la pubblicazione, i rendimenti
  dei segnali si riducono (McLean e Pontiff, 2016, stimano una riduzione intorno alla metà o più); altri studi trovano che,
  contati i costi, resta poco. Conosce anche, a grandi linee, la storia dei mercati fino alla metà del 2026.
  L'attesa scritta qui sotto non è quindi cieca.
- **Che cosa non so.** Il risultato di questo conto, sui 108 mesi dal 2017 al 2025 e su questa versione dei dati, non lo conosco.
- **Numeri già visti.** Leggendo la documentazione ho visto l'anteprima che la pagina dell'archivio mostra da sé: per ogni segnale
  il rendimento mensile minimo e massimo dell'intera storia, e alcuni valori del 1926. Dall'elenco dei segnali ho letto
  le colonne, i conteggi per categoria e per anno, e per due segnali il rendimento dichiarato dagli articoli originali.
  Nessuno di questi numeri riguarda le medie nella finestra.

## Attesa, dichiarata prima

- Esito principale: **DEBOLE** o **CONFERMATO**, con il primo un po' più probabile. Mi aspetto uno Sharpe del paniere positivo,
  fra 0,3 e 1, e 108 mesi bastano a escludere lo zero solo sopra 0,7 circa.
- Quanto resta: **RESTA MENO DELLA METÀ**, con un rapporto intorno a un terzo.
- Controllo: **NON DISTINGUE**. Mi aspetto che i segnali facciano meglio dei placebo, ma non abbastanza da escludere il caso in 108 mesi.

## Esecuzione

- Prima dei dati veri, il programma viene provato su dati finti.
- Sui dati veri si esegue **una volta sola**. Ogni esecuzione aggiunge righe a `registro.jsonl`, che non si riscrive.
- Dopo l'esecuzione le regole non si cambiano. L'esito viene aggiunto in fondo a questo documento, senza toccare ciò che precede.

## Esito

Eseguita una sola volta l'8 dicembre 2026. Quattro righe nel registro, con le impronte SHA-256 dei quattro file.

Prima dell'esecuzione: la prova a vuoto è stata ripetuta su file finti nel formato vero, con numeri identici a quella fatta sui file di testo.
Poi, sui file veri, un controllo della sola struttura (nomi delle colonne, date, sigle), senza leggere i rendimenti: tutto conforme
alla documentazione, 212 segnali e 114 placebo, dati da gennaio 1926 a dicembre 2025. Nessun incidente da dichiarare.

Segnali completi nella finestra: **195 su 212**. Placebo completi: 110 su 114.

| Paniere, 2017–2025, lordo | Rendimento annuo | Volatilità | Sharpe | Intervallo al 95% | Perdita massima |
|---|---|---|---|---|---|
| Segnali (195) | +3,3% | 2,6% | +1,25 | [+0,45, +1,95] | −2,9% |
| Placebo (110) | +1,7% | 1,8% | +0,93 | [+0,27, +1,81] | −4,3% |

**Esito principale: CONFERMATO.** Lo Sharpe del paniere dei segnali è positivo e l'intervallo esclude lo zero.

**Seconda lettura: RESTA MENO DELLA METÀ.** Rendimento medio mensile dei segnali: 0,683% nel periodo studiato dagli articoli,
0,278% nella finestra. Rapporto 0,41, intervallo al 95% [0,11, 0,75]. Nel rapporto entrano 191 segnali; 4 sono esclusi
perché hanno meno di 60 mesi di dati nel periodo studiato.

**Terza lettura: NON DISTINGUE.** Differenza di Sharpe fra segnali e placebo: +0,32, intervallo al 95% [−0,38, +0,81].

Confronti descrittivi:

| Periodo | Rendimento medio mensile dei segnali | Segnali |
|---|---|---|
| Studiato dall'articolo | +0,683% | 195 |
| Dalla fine di quel periodo all'anno di pubblicazione | +0,425% | 195 |
| Dopo la pubblicazione, fino al 2016 | +0,332% | 191 |
| Finestra 2017–2025 | +0,273% | 195 |

| | Sharpe del paniere |
|---|---|
| 2017–2019 | +0,22 |
| 2020–2022 | +2,18 |
| 2023–2025 | +0,92 |
| Sole società grandi (192 segnali) | +0,64, intervallo [−0,43, +1,44], rendimento +1,9% |
| Gli stessi 192 segnali su tutte le società | +1,20, intervallo [+0,37, +1,92] |
| Dati contabili (99 segnali) | +1,00 |
| Prezzi (42) | +1,04 |
| Analisti (18) | +0,34 |
| Eventi (8) | +0,94 |
| Partecipazioni istituzionali (6) | +0,77 |
| Scambi (12) | −0,07 |
| Altri (10) | −0,14 |
| Classificati "chiari" dall'archivio (155) | +1,06 |
| Classificati "probabili" (40) | +0,86 |

Segnali con rendimento medio positivo nella finestra: 68% di 195.

Segnali incompleti, esclusi dai conti principali: 17. Cinque non hanno alcun dato nella finestra (Activism1, Activism2, Governance,
PatentsRD, ProbInformedTrading). Sette, basati sui dati delle opzioni, hanno 73 mesi su 108, con rendimenti medi fra +0,08% e +0,77%
al mese. Due (OptionVolume1 e 2) hanno 105 mesi, con −0,22% e −0,20%. Tre (PriceDelayRsq, PriceDelaySlope, PriceDelayTstat)
hanno 104 mesi, con rendimenti fra −0,45% e −0,60%. Placebo incompleti: DelayAcct, DelayNonAcct, IdioVolQF, ReturnSkewQF.

### Lettura

- **I segnali pubblicati non sono spariti, ma si sono ridotti a circa due quinti.** Il calo è graduale e comincia prima della pubblicazione:
  da 0,68% al mese nel periodo studiato a 0,43% subito dopo, a 0,33% dopo la pubblicazione, a 0,27% negli ultimi nove anni.
  Il primo scalino, che precede la pubblicazione, misura quanto del risultato originale era adattato a quei dati.
  L'intervallo del rapporto è largo: da un decimo a tre quarti.
- **"Confermato" vale meno di quanto sembra.** Uno Sharpe di 1,25 viene da un rendimento del 3,3% l'anno con una volatilità del 2,6%:
  la volatilità è bassa perché si mediano 195 portafogli, e il rendimento è al lordo dei costi. Come scritto prima dell'esecuzione,
  è un tetto e non una stima di guadagno.
- **Sulle società grandi il risultato non si distingue dallo zero** (0,64, con un intervallo da −0,43 a +1,44). Buona parte di ciò che resta
  sta quindi nelle azioni piccole, che sono le più costose da trattare. È il dato che più pesa contro una lettura ottimistica.
- **Il risultato dipende molto da tre anni.** Lo Sharpe è 0,22 nel 2017–2019, 2,18 nel 2020–2022 e 0,92 nel 2023–2025.
- **I placebo hanno reso quasi quanto i segnali.** Anche il loro Sharpe esclude lo zero (0,93). Ci sono due spiegazioni che questa prova
  non separa. La prima: l'archivio stesso avverte che molti placebo sono varianti di segnali validi, quindi non sono un vero gruppo
  di controllo. La seconda: in questi anni è salito qualcosa di comune a tutti, e l'essere stati dichiarati validi da un articolo
  non ha aggiunto molto. In entrambi i casi il controllo non dimostra che la selezione fatta dagli articoli conti.
- **I segnali esclusi non cambiano il quadro in modo evidente**: fra i dodici con dati parziali, sette hanno rendimenti positivi e cinque negativi.

### Attese e risultato

- Esito principale: avevo indicato DEBOLE come un po' più probabile e uno Sharpe fra 0,3 e 1. È uscito CONFERMATO con 1,25: ero troppo pessimista.
- Quanto resta: avevo indicato circa un terzo. È uscito 0,41: attesa rispettata.
- Controllo: avevo indicato NON DISTINGUE. Attesa rispettata, ma mi aspettavo placebo più deboli di così.

### Conclusione

Al lordo dei costi, la conoscenza pubblicata ha continuato a valere qualcosa anche dal 2017 al 2025, quando tutti i segnali erano già pubblicati:
circa due quinti del rendimento originale. Questa prova non dice se resti qualcosa dopo i costi, e i due indizi che ha,
il risultato debole sulle società grandi e la dipendenza dal 2020–2022, consigliano prudenza. Le regole non vengono cambiate
e la prova non viene ripetuta.
