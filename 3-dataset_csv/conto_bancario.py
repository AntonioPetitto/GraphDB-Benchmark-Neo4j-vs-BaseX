from faker import Faker
import random
import csv
import unicodedata

fake = Faker()

# Funzione per normalizzare il testo rimuovendo caratteri speciali o Unicode
def normalizza_testo(testo):
    return ''.join(
        c for c in unicodedata.normalize('NFKD', testo)
        if not unicodedata.combining(c)
    )

# Funzione per generare un singolo conto bancario con controlli
def genera_conto_bancario(id_totale, id_banca):
    iban = fake.iban()
    if not iban:  # Controllo di sicurezza
        iban = "IBAN_NON_VALIDO"

    conto = {
        "ID_conto": id_banca,
        "nome_banca": normalizza_testo(fake.company()),
        "nazione": normalizza_testo(fake.country()),
        "KYC": random.choice(["Verificato", "Non verificato"]),
        "numero_conto": iban,
        "ID_totale": id_totale,
    }
    return conto

# Funzione per generare un dataset di conti bancari
def genera_dataset_conti(id_totale_iniziale, id_totale_finale, id_banca_iniziale):
    dataset = []
    id_banca_counter = id_banca_iniziale
    for id_totale in range(id_totale_iniziale, id_totale_finale + 1):
        conto = genera_conto_bancario(id_totale, id_banca_counter)
        dataset.append(conto)
        id_banca_counter += 1
    return dataset

# Funzione per scrivere il dataset in un file CSV
def write_csv_conti(dataset, filename):
    with open(filename, mode='w', newline='', encoding='utf-8') as f:
        fieldnames = ["ID_conto", "nome_banca", "nazione", "KYC", "numero_conto", "ID_totale"]
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(dataset)

# Funzione per verificare il contenuto del file CSV
def verifica_csv(filename):
    with open(filename, mode='r', encoding='utf-8') as f:
        reader = csv.DictReader(f)
        for idx, row in enumerate(reader, start=1):
            if not row["numero_conto"]:
                print(f"Errore nella riga {idx}: 'numero_conto' è vuoto")
            if row["KYC"] not in ["Verificato", "Non verificato"]:
                print(f"Errore nella riga {idx}: 'KYC' non valido ({row['KYC']})")
            # Aggiungi altri controlli se necessario

if __name__ == "__main__":
    id_totale_iniziale = 1  # ID totale iniziale (da dove la generazione dell'id_totale incomincia)
    id_totale_finale = 15000  # ID totale finale (somma del numero degli azionisti e aziende)
    id_banca_iniziale = 1  # Da dove la generazione dell'id_banca incomincia

    # Generazione del dataset
    dataset_conti = genera_dataset_conti(id_totale_iniziale, id_totale_finale, id_banca_iniziale)

    # Scrittura del dataset in un file CSV
    filename = 'conti_bancari.csv'
    write_csv_conti(dataset_conti, filename)
    print("Dataset dei conti bancari creato con successo in formato CSV.")

    # Verifica del file CSV generato
    print("Verifica del contenuto del file CSV:")
    verifica_csv(filename)
