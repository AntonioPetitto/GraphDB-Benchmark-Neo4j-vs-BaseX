from py2neo import Graph
import time
import csv
from scipy.stats import t
import numpy as np

percentages = [25, 50, 75, 100]

def calculate_confidence_interval(data):
    data = np.array(data[1:])  # Ignora il primo tempo (prima esecuzione)
    avg_exec_time = np.mean(data)
    std_dev = np.std(data, ddof=1)
    n = len(data)

    # Calcola l'intervallo di confidenza al 95%
    t_value = t.ppf(0.975, df=n-1)  # Trova il valore critico t per il 95% di confidenza
    error_margin = t_value * (std_dev / np.sqrt(n))

    confidence_interval = (avg_exec_time - error_margin, avg_exec_time + error_margin)

    return avg_exec_time, confidence_interval

queries = [
    # Query 1: Trovare tutte le persone che sono politicamente esposte (PEP).
    """
    MATCH (a:Azionista) 
    WHERE a.PEP = true RETURN a.Name AS AzionistaPoliticamenteEsposto
    """,


    # Query 2: Trovare tutte le persone, i loro documenti e le aziende che possiedono percentuali superiori al 40%.
    """
    MATCH (d:Documento)<-[HA_DOCUMENTO]-(ubo:Azionista)-[p:POSSIEDE]->(a:Azienda)
    WHERE p.percentuale > 40
    WITH ubo.Name AS Azionista, properties(d) AS Documento, a.Name AS Azienda, p.percentuale AS Percentuale
    RETURN Azionista, Documento, Azienda, Percentuale
    ORDER BY Azionista
    """,


    # Query 3: Trova tutti gli UBO, ed i loro documenti, revisionati dalla FATF con rischio superiore a “basso”, i cui conti bancari risultano non verificati dalle procedure KYC e l'ìmportototale è maggiore di 100000.
    """
    MATCH (d:Documento)<-[HA_DOCUMENTO]-(ubo:Azionista)-[r:REVISIONATO_DA]->(f:FATF)
    MATCH (c:Conto_Bancario)-[a:ASSOCIATO_A]->(ubo:Azionista)-[e:ESEGUE]->(t:Transazione)-[r2:RIGUARDA]->(a2:Azienda)
    WHERE (r.rischio = "medio" OR r.rischio = "alto" OR r.rischio = "grigio" OR r.rischio = "nero") AND c.KYC = false
    WITH ubo.Name AS Azionista, properties(d) AS Documento, r.rischio AS LivelloRischio, COLLECT(DISTINCT a2.Name) AS AziendeARischio, ROUND(SUM(t.Importo), 2) AS ImportoTotale
    WHERE ImportoTotale > 100000
    RETURN Azionista, Documento, LivelloRischio, AziendeARischio, ImportoTotale
    ORDER BY Azionista
    """,

    # Query 4: Calcolare la media della percentuale di possesso diretto degli UBO su tutte le sue aziende i loro documenti e l’importo totale delle loro transazioni e le aziende possedute indirettamente.
    """
    MATCH (d:Documento)<-[HA_DOCUMENTO]-(ubo:Azionista)-[p:POSSIEDE]->(a:Azienda)-[p2:POSSIEDE*]->(a2:Azienda)
    MATCH (ubo:Azionista)-[e:ESEGUE]->(t:Transazione)
    WITH ubo.Name AS Azionista, properties(d) AS Documento, ROUND (AVG(p.percentuale), 2)  AS MediaPercentuali, ROUND(SUM(t.Importo), 2) AS ImportoTotale, COLLECT(DISTINCT a2.Name) AS AziendeIndirette
    RETURN Azionista, Documento, MediaPercentuali, ImportoTotale, AziendeIndirette
    ORDER BY Azionista
    """,
]

def automate_queries():
    first_exec_times = []
    avg_exec_times = []
    query_results = []

    for percentage in percentages:
        print(f"Dimensioni dataset: {percentage}%")

        db_name = f"ubo{percentage}"
        
        # Riavvia la connessione ogni volta che cambia il database
        print("Riavvio della connessione al database...")
        graph = Graph(f"bolt://localhost:7687", auth=("neo4j", "12345678"), name=db_name)

        for query_num, query in enumerate(queries):
            print(f"Query {query_num + 1}")

            exec_times_query = []

            for i in range(31):
                start = time.time()
                result = graph.run(query).data()
                end = time.time()
                total_time = (end - start) * 1000
                exec_times_query.append(total_time)

                if i == 0:
                    first_exec_time = total_time
                    query_results.append({
                        "Dataset": f'{percentage}%',
                        "Query": f"Query {query_num + 1}",
                        "Result": result
                    })

                print(f"Risultati query {query_num + 1}:\n{result}")

            avg_exec_time, confidence_interval = calculate_confidence_interval(exec_times_query)

            print(f"Tempo di esecuzione medio (ms): {avg_exec_time}")
            print(f"Tempo della prima esecuzione (ms): {first_exec_time}")
            print(f"Intervallo di confidenza al 95%: {confidence_interval}")

            first_exec_times.append({
                "Dataset": f'{percentage}%',
                "Query": f"Query {query_num + 1}",
                "Millisecondi": first_exec_time
            })

            avg_exec_times.append({
                "Dataset": f'{percentage}%',
                "Query": f"Query {query_num + 1}",
                "Millisecondi": avg_exec_time,
                "Media": avg_exec_time,
                "Intervallo di Confidenza (Min, Max)": f"({confidence_interval[0]}, {confidence_interval[1]})"
            })

            print("-" * 40)

    # Salva i risultati della prima esecuzione
    csv_file_first = "./Risultati_Neo4j/first_execution_times.csv"
    with open(csv_file_first, 'w', newline='', encoding='utf-8') as csvfile:
        fieldnames = ['Dataset', 'Query', 'Millisecondi']
        writer = csv.DictWriter(csvfile, fieldnames=fieldnames)
        writer.writeheader()

        for data in first_exec_times:
            writer.writerow(data)

    # Salva i risultati delle 30 esecuzioni medie
    csv_file_avg = "./Risultati_Neo4j/average_execution_times.csv"
    with open(csv_file_avg, 'w', newline='', encoding='utf-8') as csvfile:
        fieldnames = ['Dataset', 'Query', 'Millisecondi', 'Media', 'Intervallo di Confidenza (Min, Max)']
        writer = csv.DictWriter(csvfile, fieldnames=fieldnames)
        writer.writeheader()

        for data in avg_exec_times:
            writer.writerow(data)

    # Salva l'output delle query
    csv_file_results = "./Risultati_Neo4j/query_results.csv"
    with open(csv_file_results, 'w', newline='', encoding='utf-8') as csvfile:
        fieldnames = ['Dataset', 'Query', 'Result']
        writer = csv.DictWriter(csvfile, fieldnames=fieldnames)
        writer.writeheader()

        for data in query_results:
            writer.writerow(data)

if __name__ == "__main__":
    automate_queries()
