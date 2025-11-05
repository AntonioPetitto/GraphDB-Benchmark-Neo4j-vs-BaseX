# GraphDB Benchmark – Neo4j vs BaseX

## Descrizione del Progetto
**GraphDB Benchmark** è un progetto personale di ricerca e sviluppo volto a confrontare le prestazioni di due database con paradigmi differenti:  
- **Neo4j** (database a grafo)
- **BaseX** (database XML nativo)

L’obiettivo principale è **analizzare e misurare le performance dei due DBMS** nella gestione di dati complessi e fortemente correlati, simulando un caso d’uso realistico:  
> “Simplifying UBO (Ultimate Beneficial Owner) identification and verification through graph visualization and analytics.”

Il progetto implementa lo stesso scenario su entrambe le piattaforme, automatizzando gli esperimenti e raccogliendo dati oggettivi sui tempi di esecuzione delle query in differenti condizioni di carico.

---

## Tecnologie Utilizzate
- **Neo4j 5.x** – per la gestione e visualizzazione dei grafi tramite linguaggio **Cypher**
- **BaseX 10.x** – per l’elaborazione di documenti XML e query **XQuery**
- **Python 3.x** – per l’automazione dei test, la generazione dei dataset e la raccolta dei risultati
- **Faker / Mockaroo** – per la generazione automatica dei dataset
- **Pandas & Matplotlib** – per l’analisi statistica e la rappresentazione grafica dei risultati
- **CSV / Excel** – per l’esportazione dei dati sperimentali

---

## Obiettivi
- Confrontare le performance di **Neo4j** e **BaseX** a parità di dataset e query.  
- Analizzare il comportamento dei due DBMS in termini di **scalabilità**, **caching** e **gestione delle correlazioni**.  
- Valutare i tempi medi e i tempi alla prima esecuzione, considerando le ottimizzazioni interne dei database.  
- Documentare le differenze strutturali tra i due approcci (grafo vs XML) in contesti di analisi relazionale complessa.

---

## Dataset
Sono stati definiti **4 dataset di dimensione crescente**, generati automaticamente per simulare diversi livelli di complessità:

| Dataset | Percentuale contenuto | Descrizione |
|----------|----------------------|-------------|
| `dataset_25` | 25% | Dataset ridotto per test preliminari |
| `dataset_50` | 50% | Dataset intermedio per validazione query |
| `dataset_75` | 75% | Dataset avanzato per misure stabili |
| `dataset_100` | 100% | Dataset completo per stress test hardware |

Ogni dataset contiene la stessa struttura informativa, garantendo che le query producano risultati identici su entrambi i DBMS.

---

## Query di Test
Sono state progettate **5 query** con grado di complessità crescente:

1. **Q1 – Lettura singola**: recupero di una singola entità per ID.  
2. **Q2 – Relazione diretta**: ricerca di entità connesse tramite una relazione semplice.  
3. **Q3 – Relazioni multiple**: attraversamento di più livelli di connessione.  
4. **Q4 – Query con filtro**: ricerca condizionata da attributi e vincoli di relazione.  
5. **Q5 – Query complessa (multi-join / multi-relazione)**: analisi di correlazioni tra entità indirette con filtri multipli.

---

## Automazione degli Esperimenti
L’intero processo è stato automatizzato in Python:
- Inserimento dei dataset nei due DBMS  
- Esecuzione di ciascuna query **31 volte** per dataset  
- Raccolta dei tempi di esecuzione (prima esecuzione + media delle 30 successive)  
- Esportazione dei risultati in formato `.csv`  
- Creazione automatica degli **istogrammi comparativi** con intervalli di confidenza al 95%

---

## Analisi dei Risultati
Per ogni query sono stati generati due istogrammi:
1. **Tempi di prima esecuzione** al variare della dimensione del dataset  
2. **Tempi medi** (30 esecuzioni) con intervalli di confidenza al 95%

I risultati mostrano il comportamento dei due DBMS in condizioni controllate e consentono di evidenziare:
- L’efficienza del modello a grafo (Neo4j) nelle query con relazioni complesse  
- Le performance del modello XML (BaseX) nelle query di tipo documentale e analitico  
- L’impatto del caching e della dimensione dei dataset sul tempo medio di risposta  

---

## Conclusioni
Il progetto ha permesso di comprendere come:
- **Neo4j** si comporti in modo eccellente nei contesti fortemente relazionali, dove le operazioni di traversing del grafo sono frequenti.  
- **BaseX**, pur essendo ottimizzato per la gestione di dati strutturati e documentali, mostri limiti nella gestione di correlazioni multiple.  
- L’efficienza del caching influisca significativamente sui tempi medi delle query successive alla prima esecuzione.  

---
