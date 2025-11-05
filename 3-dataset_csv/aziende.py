from faker import Faker
import random
import csv

fake = Faker()

settori_azienda = [
    "Tecnologia", "Sanità", "Finanza", "Commercio al dettaglio", 
    "Servizi professionali", "Educazione", "Ingegneria", "Media", 
    "Energia", "Manifattura", "Logistica", "Turismo", "Costruzioni"
]

def genera_azienda(id_azienda, id_azienda_iniziale, id_totale_iniziale):
    ID_totale = id_totale_iniziale + id_azienda - 1

    azienda = {
        "ID_azienda": str(id_azienda + id_azienda_iniziale - 1),
        "nome": fake.company(),  
        "sede": fake.country(),  
        "settore_azienda": random.choice(settori_azienda),
        "email": fake.company_email(),  
        "telefono": fake.phone_number(),  
        "ID_totale": ID_totale
    }

    return azienda

def genera_dataset(id_azienda_iniziale, id_totale_iniziale, num_aziende):
    dataset = []

    for i in range(1, num_aziende + 1):
        azienda = genera_azienda(i, id_azienda_iniziale, id_totale_iniziale)
        dataset.append(azienda)

    return dataset

def write_csv(dataset, filename):
    with open(filename, mode='w', newline='', encoding='utf-8') as f:
        fieldnames = ["ID_azienda", "nome", "sede", "settore_azienda", 
                      "email", "telefono", "ID_totale"]
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(dataset) 

if __name__ == "__main__":

    id_totale_iniziale = 1001
    id_azienda_iniziale = 1
    num_aziende = 14000

    dataset = genera_dataset(id_azienda_iniziale, id_totale_iniziale, num_aziende)

    write_csv(dataset, 'aziende.csv')
    print("Dataset al 100% creato con successo in formato CSV.")
