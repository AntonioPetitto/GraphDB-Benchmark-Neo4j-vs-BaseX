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
    
#genera delle persone e i loro documenti
def genera_persona(id_persona):
    pep_valore = random.choice(pep)
    rischio = calcola_rischio(pep_valore)
    
    azionista = {
        "ID_azionista": id_persona,
        "nome": fake.name(),
        "cognome": fake.last_name(),
        "email": fake.email(),
        "telefono": fake.phone_number(),
        "PEP": pep_valore,
        "rischio": rischio,
        "ID_totale": id_persona,
    }

    anni_validità = random.randint(5, 10)
    data_emissione = fake.date_between(start_date='-10y', end_date='today')
    scadenza = data_emissione + timedelta(days=365 * anni_validità)

    documento = {
        "tipo_documento": random.choice(tipo_documento),
        "numero_documento": fake.bothify(text='???-######'),
        "data_emissione": data_emissione,
        "scadenza": scadenza,
        "data_di_nascita": fake.date_of_birth(minimum_age=18, maximum_age=90).strftime('%Y-%m-%d'),
        "nazionalità": fake.country(),
    }

    return {**azionista, **documento}

#genera le aziende
def genera_aziende_e_partecipazioni(num_persone):
    num_aziende = num_persone * 2
    aziende = [{"ID_azienda": i} for i in range(1, num_aziende + 1)]
    partecipazioni = []
    
    for i in range(1, num_persone + 1):
        percentuale = round(random.uniform(1, 50), 2)
        partecipazioni.append({"ID_azienda": i, "ID_totale": i, "percentuale": percentuale})
    
    for i in range(1, num_persone + 1):
        azienda_id = num_persone + i
        percentuale = round(random.uniform(1, 50), 2)
        partecipazioni.append({"ID_azienda": azienda_id, "ID_totale": i, "percentuale": percentuale})
    
    return aziende, partecipazioni


#genera le transazioni
def genera_transazioni(partecipazioni, num_persone):
    transazioni = []
    
    for i, partecipazione in enumerate(partecipazioni, start=1):
        id_totale_finanziato = random.randint(1, num_persone)
        
        transazione = {
            "ID_transazione": i,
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
    num_persone = 1000 #il numero di aziende generato sarà doppio a quello delle persone

    dataset = [genera_persona(i) for i in range(1, num_persone + 1)]
    aziende, partecipazioni = genera_aziende_e_partecipazioni(num_persone)
    transazioni = genera_transazioni(partecipazioni, num_persone)
    
    write_csv(dataset, 'azionisti.csv', fieldnames=[
        "ID_azionista", "nome", "cognome", "email", "telefono", "PEP", "rischio",
        "tipo_documento", "numero_documento", "data_emissione", "scadenza", 
        "data_di_nascita", "nazionalità", "ID_totale"
    ])
    
    write_csv(partecipazioni, 'percentuali.csv', fieldnames=["ID_azienda", "ID_totale", "percentuale"])
    
    write_csv(transazioni, 'transazioni.csv', fieldnames=[
        "ID_transazione", "ID_azienda", "ID_totale", "ID_totale_finanziato", "importo", "verifica_KYC", "data_transazione"
    ])
    
    print(f"Generato {len(aziende)} aziende e {len(partecipazioni)} partecipazioni")