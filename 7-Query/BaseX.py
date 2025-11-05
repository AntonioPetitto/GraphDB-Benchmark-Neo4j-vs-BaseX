import time
import csv
import numpy as np
from scipy.stats import t
from BaseXClient import BaseXClient

# Parametri di connessione per BaseX
host = "localhost"
port = 1984
username = "admin"
password = "12345678"

def calculate_confidence_interval(data):
    """Calcola l'intervallo di confidenza al 95%."""
    data = np.array(data[1:])  # Ignora il primo tempo (prima esecuzione)
    avg_exec_time = np.mean(data)
    std_dev = np.std(data, ddof=1)
    n = len(data)

    # Calcola l'intervallo di confidenza
    t_value = t.ppf(0.975, df=n-1)  # Trova il valore critico t per il 95% di confidenza
    error_margin = t_value * (std_dev / np.sqrt(n))

    return avg_exec_time, (avg_exec_time - error_margin, avg_exec_time + error_margin)


def run_query(session, query, description):
    """Esegue la query su BaseX e restituisce il tempo di esecuzione."""
    start_time = time.time()
    try:
        result = session.execute(f"XQUERY {query}")
        end_time = time.time()
        time_taken = (end_time - start_time) * 1000  # Tempo in millisecondi
        return result, time_taken
    except Exception as e:
        print(f"Error executing query: {e}")
        return None, None


def write_results_to_csv(results, file_name, fieldnames):
    """Scrive i risultati nel file CSV specificato."""
    with open(file_name, 'w', newline='', encoding='utf-8') as csvfile:
        writer = csv.DictWriter(csvfile, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(results)


def automate_queries():
    """Automatizza l'esecuzione delle query su più database."""
    percentages = [25, 50, 75, 100]
    queries = [
        # Definizione delle query da eseguire
        (1, """
            for $azionista in .//AZIONISTA
            where $azionista/PEP = "si"
            return <AzionistaPoliticamenteEsposto>
            {$azionista/Nome }
            </AzionistaPoliticamenteEsposto>
        """, "Azionisti politicamente esposti"),

        (2, """
            for $azionista in .//AZIONISTA
                let $documento := $azionista/DOCUMENTO
            return <Azionista>
                {$azionista/Nome }
                {
                    for $doc in $documento 
                    return <Documento>
                        {$doc/Tipo}
                        {$doc/Numero}
                        {$doc/DataEmissione}
                        {$doc/Scadenza}
                    </Documento>
                }
                {
                for $azienda in $azionista/POSSIEDE/Azienda
                    where $azienda/Percentuale > 40
                return <Azienda>
                    {$azienda/ID_azienda }
                    {$azienda/Nome }
                </Azienda>
                }
            </Azionista>
        """, "Azionisti, Documenti e possedimenti superiori al 40%"),

        (3, """
            for $azionista in .//AZIONISTA
                where ($azionista/@rischio = "medio" or @rischio = "alto" or $azionista/@rischio = "grigio" or $azionista/@rischio = "nero")
            let $documento := $azionista/DOCUMENTO
            for $conto in $azionista/CONTO_BANCARIO
                where $conto/KYC = "Non verificato"
            let $transazioni := $conto/TRANSAZIONI/Transazione
            let $aziende := distinct-values($transazioni/ID_azienda)
            let $importoTotale := sum($transazioni/Importo)
                where $importoTotale > 100000
            return
            <UBO>
                <Azionista>{ $azionista/Nome }</Azionista>
                <Documento>{ $documento/Tipo }{ $documento/Numero }</Documento>
                <LivelloRischio>{ $azionista/@rischio }</LivelloRischio>
                <AziendeARischio>
                    { for $azienda in $aziende return <Azienda>{ $azienda }</Azienda> }
                </AziendeARischio>
                <ImportoTotale>{ $importoTotale }</ImportoTotale>
            </UBO>
        """, "Ubo con rischio superiore a medio, transazioni e conto non verificato."),

        (4, """
            for $azionista in .//AZIONISTA 
            let $documento := $azionista/DOCUMENTO
            let $percentuali := $azionista/POSSIEDE/Azienda/@percentuale
            let $mediaPercentuali := if (count($percentuali) > 0) then round(avg($percentuali) * 100) div 100 
            let $transazioni := $azionista/CONTO_BANCARIO/TRANSAZIONI/Transazione
            let $importoTotale := if (count($transazioni) > 0) then round(sum($transazioni/Importo) * 100) div 100 
            let $aziendeIndirette := 
                for $azienda in $azionista//POSSIEDE/Azienda
                let $nomeAzienda := data($azienda/Nome)
                return $nomeAzienda
            return <Azionista>
                { $azionista/Nome }
                { $azionista/Cognome }
                <Documento>
                    { $documento/Tipo }
                    { $documento/Numero }
                    { $documento/DataEmissione }
                    { $documento/Scadenza }
                    { $documento/DataDiNascita }
                    { $documento/Nazionalità }
                </Documento>
                <MediaPercentuali>{ $mediaPercentuali }</MediaPercentuali>
                <ImportoTotale>{ $importoTotale }</ImportoTotale>
                <AziendeIndirette>
                    { for $azienda in $aziendeIndirette return <Azienda>{ $azienda }</Azienda> }
                </AziendeIndirette>
            </Azionista>
        """, "Media percentuali possesso UBO e importo totale speso")
    ]

    first_exec_times = []
    avg_exec_times = []
    query_results = []
    query_exec_times = []  # List to store detailed execution times

    for percentage in percentages:
        db_name = f"ubo{percentage}"
        print(f"Esecuzione per il dataset: {percentage}%")

        # Crea la sessione BaseX
        session = BaseXClient.Session(host, port, username, password)
        try:
            session.execute(f"OPEN {db_name}")

            for query_id, query, description in queries:
                print(f"Esecuzione della Query {query_id}: {description}")
                exec_times_query = []

                # Esegui la query 31 volte
                for i in range(31):
                    result, exec_time = run_query(session, query, description)
                    exec_times_query.append(exec_time)

                    # Salva il risultato della prima esecuzione
                    if i == 0:
                        query_results.append({
                            "Dataset": f'{percentage}%',
                            "Query": f"Query {query_id}",
                            "Result": result,
                            "Execution Time (ms)": exec_time
                        })

                    # Log each execution time
                    query_exec_times.append({
                        "Dataset": f'{percentage}%',
                        "Query": f"Query {query_id}",
                        "Execution Number": i+1,
                        "Execution Time (ms)": exec_time
                    })

                # Calcola la media e l'intervallo di confidenza
                avg_exec_time, confidence_interval = calculate_confidence_interval(exec_times_query)

                first_exec_times.append({
                    "Dataset": f'{percentage}%',
                    "Query": f"Query {query_id}",
                    "Millisecondi": exec_times_query[0]
                })

                avg_exec_times.append({
                    "Dataset": f'{percentage}%',
                    "Query": f"Query {query_id}",
                    "Millisecondi": avg_exec_time,
                    "Media": avg_exec_time,
                    "Intervallo di Confidenza (Min, Max)": f"({confidence_interval[0]}, {confidence_interval[1]})"
                })

                print(f"Tempo medio di esecuzione (ms): {avg_exec_time}")
                print(f"Intervallo di confidenza al 95%: {confidence_interval}")
                print("-" * 40)

        finally:
            session.close()

    # Scrivi i risultati nei file CSV
    write_results_to_csv(first_exec_times, './Risultati_BaseX/first_exec_times.csv', ['Dataset', 'Query', 'Millisecondi'])
    write_results_to_csv(avg_exec_times, './Risultati_BaseX/avg_exec_times.csv', ['Dataset', 'Query', 'Millisecondi', 'Media', 'Intervallo di Confidenza (Min, Max)'])
    write_results_to_csv(query_results, './Risultati_BaseX/query_results.csv', ['Dataset', 'Query', 'Result', 'Execution Time (ms)'])
    write_results_to_csv(query_exec_times, './Risultati_BaseX/query_exec_times.csv', ['Dataset', 'Query', 'Execution Number', 'Execution Time (ms)'])


if __name__ == "__main__":
    automate_queries()
