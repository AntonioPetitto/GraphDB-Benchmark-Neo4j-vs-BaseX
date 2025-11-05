from faker import Faker 
import random
from datetime import timedelta
import csv

#usiamo faker per generare dei dati 
fake = Faker()

#dizionari utili
tipo_documento = ["Passaporto", "Carta d'identità"]
pep = ["si", "no"]

#funzione per calcolare il livello di rischio di un azionista
def calcola_rischio(pep_valore):
    if pep_valore == "si":
        return random.choices(["nero", "grigio", "alto", "medio", "basso"],
                              weights=[30, 30, 20, 15, 5], k=1)[0]
    else:
        return random.choices(["alto", "medio", "basso"], weights=[10, 40, 50], k=1)[0]

#genera le aziende possedute da altre aziende
def genera_aziende_e_partecipazioni(num_aziende, id_azienda_iniziale, id_totale_iniziale_azienda):
    num_aziende_possedute = num_aziende * 2
    aziende = [{"ID_azienda": i + id_azienda_iniziale} for i in range(1, num_aziende_possedute + 1)]
    partecipazioni = []
    
    for i in range(num_aziende):
        percentuale = round(random.uniform(1, 50), 2)
        partecipazioni.append({"ID_azienda": (i + id_azienda_iniziale + 1), "ID_totale": (i + id_totale_iniziale_azienda), "percentuale": percentuale})
    
    for i in range(num_aziende):
        azienda_id = num_aziende + id_azienda_iniziale + i + 1
        percentuale = round(random.uniform(1, 50), 2)
        partecipazioni.append({"ID_azienda": azienda_id, "ID_totale": (i + id_totale_iniziale_azienda), "percentuale": percentuale})
    
    return aziende, partecipazioni

#genera le transazioni
def genera_transazioni(partecipazioni, id_azienda_iniziale, id_totale_iniziale):
    transazioni = []
    
    for i, partecipazione in enumerate(partecipazioni, start=1):
        id_totale_finanziato = random.randint(1, id_totale_iniziale)
        
        transazione = {
            "ID_transazione": i + id_azienda_iniziale,
            "importo": round(random.uniform(10000, 10000000), 2),
            "verifica_KYC": random.choice(["Completata", "Non completata"]),
            "data_transazione": fake.date_time_between(start_date='-5y', end_date='now').strftime('%Y-%m-%d %H:%M:%S'),
            "ID_azienda": partecipazione["ID_azienda"],
            "ID_totale": partecipazione["ID_totale"],
            "ID_totale_finanziato": id_totale_finanziato
        }
        transazioni.append(transazione)
    
    return transazioni

def write_csv(data, filename, fieldnames):
    with open(filename, mode='w', newline='', encoding='utf-8') as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(data) 

if __name__ == "__main__":
    id_totale_iniziale= 3000 #l'ultimo id totale (somma degli azionisti e delle aziende) precedenti a quelle generate 
    id_totale_iniziale_azienda= 1001 #il primo id_totale (somma degli azionisti e delle aziende) che corrisponde al range delle aziende precedenti (ovvero le aziende proprietarie a quelle che verrano generate)
    id_azienda_iniziale= 2000 #l'ultimo id_azienda delle aziende precedenti a quelle generate 
    num_aziende = 2000 #il numero di aziende generate possedute sarà doppio solo a quello delle aziende proprietarie precedenti (non delle propretarie delle propretarie ecc.)

    aziende, partecipazioni = genera_aziende_e_partecipazioni(num_aziende, id_azienda_iniziale, id_totale_iniziale_azienda)
    transazioni = genera_transazioni(partecipazioni, id_azienda_iniziale, id_totale_iniziale)
    
    write_csv(partecipazioni, 'percentuali2.csv', fieldnames=["ID_azienda", "ID_totale", "percentuale"])
    
    write_csv(transazioni, 'transazioni2.csv', fieldnames=[
        "ID_transazione", "ID_azienda", "ID_totale", "ID_totale_finanziato", "importo", "verifica_KYC", "data_transazione"
    ])
    
    print(f"Generato {len(aziende)} aziende e {len(partecipazioni)} partecipazioni")