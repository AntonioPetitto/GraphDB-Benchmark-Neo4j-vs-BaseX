import csv
import xml.etree.ElementTree as ET
from xml.dom import minidom
import time

# Variabile globale per contare gli elementi XML generati
total_elements = 0

def read_csv(filename):
    """Legge un file CSV e restituisce i dati come lista di dizionari."""
    with open(filename, mode="r", encoding="utf-8") as file:
        return list(csv.DictReader(file))


def create_element_from_dict(tag, value):
    """Crea un elemento XML da un dizionario con un tag e un valore."""
    global total_elements
    total_elements += 1  # Incrementa il contatore di elementi generati
    element = ET.Element(tag)
    element.text = str(value)
    return element


def prettify_xml(element):
    """Rende l'XML più leggibile con rientri e nuove linee."""
    rough_string = ET.tostring(element, "utf-8")
    return minidom.parseString(rough_string).toprettyxml(indent="  ")


def crea_possiede(azienda_elem, azienda, percentuali, aziende_dict, conti_bancari_dict, transazioni_dict, finanziati_dict, visited, id_aziende_possedute, depth=0):
    """Crea ricorsivamente il tag POSSIEDE per ogni azienda."""
    if azienda["ID_azienda"] in visited:
        return  # Evita cicli infiniti
    visited.add(azienda["ID_azienda"])

    possiede_elem = ET.SubElement(azienda_elem, "POSSIEDE")
    sub_percentuali = percentuali.get(azienda["ID_totale"], [])
    if not sub_percentuali:
        print(f"Azienda {azienda['nome']} non possiede altre aziende.")  # Debug: nessuna azienda posseduta
    for sub_percentuale in sub_percentuali:
        sub_azienda = aziende_dict.get(sub_percentuale["ID_azienda"])
        if sub_azienda:
            sub_azienda_elem = ET.SubElement(possiede_elem, "Azienda", attrib={"percentuale": sub_percentuale["percentuale"]})
            sub_azienda_elem.append(create_element_from_dict("ID_azienda", sub_azienda["ID_azienda"]))
            sub_azienda_elem.append(create_element_from_dict("Nome", sub_azienda["nome"]))
            sub_azienda_elem.append(create_element_from_dict("Sede", sub_azienda["sede"]))
            sub_azienda_elem.append(create_element_from_dict("Settore", sub_azienda["settore_azienda"]))

            # Conti bancari e transazioni per l'azienda
            conti_azienda = conti_bancari_dict.get(sub_azienda["ID_totale"], [])
            add_conti_bancari(sub_azienda_elem, conti_azienda, transazioni_dict, finanziati_dict, id_aziende_possedute)

            # Chiamata ricorsiva
            crea_possiede(sub_azienda_elem, sub_azienda, percentuali, aziende_dict, conti_bancari_dict, transazioni_dict, finanziati_dict, visited, id_aziende_possedute, depth + 1)
    print(f"{'  ' * depth}Uscita da crea_possiede per azienda: {azienda['nome']}")



def add_conti_bancari(parent, conti_bancari, transazioni_dict, finanziati_dict, id_aziende_possedute):
    """Aggiunge i conti bancari e le relative transazioni a un nodo XML."""
    
    for conto in conti_bancari:
        conto_elem = ET.SubElement(parent, "CONTO_BANCARIO")
        conto_elem.append(create_element_from_dict("NomeBanca", conto["nome_banca"]))
        conto_elem.append(create_element_from_dict("Nazione", conto["nazione"]))
        conto_elem.append(create_element_from_dict("KYC", conto["KYC"]))
        conto_elem.append(create_element_from_dict("NumeroConto", conto["numero_conto"]))

        # Recupera le transazioni per questo conto
        transazioni = transazioni_dict.get(conto["ID_totale"], [])
        if transazioni:
            transazioni_elem = ET.SubElement(conto_elem, "TRANSAZIONI")

            for transazione in transazioni:
                # Aggiungi solo transazioni per aziende possedute
                if transazione['ID_azienda'] not in id_aziende_possedute:
                    continue  # Salta le transazioni non relative a aziende possedute

                transazione_elem = ET.SubElement(transazioni_elem, "Transazione")
                transazione_elem.append(create_element_from_dict("IDTransazione", transazione["ID_transazione"]))
                transazione_elem.append(create_element_from_dict("Importo", transazione["importo"]))
                transazione_elem.append(create_element_from_dict("VerificaKYC", transazione["verifica_KYC"]))
                transazione_elem.append(create_element_from_dict("DataTransazione", transazione["data_transazione"]))
                transazione_elem.append(create_element_from_dict("ID_azienda", transazione["ID_azienda"]))  # ID_azienda aggiunto

                # Verifica se ID_totale del conto è >= 1000 prima di aggiungere NumeroContoFinanziato
                if int(conto["ID_totale"]) >= 1000:
                    finanziato_da_id = transazione['ID_totale_finanziato']
                    # Cerchiamo direttamente nel dizionario finanziati_dict
                    conto_finanziato = finanziati_dict.get(finanziato_da_id, None)
                    if conto_finanziato:
                        transazione_elem.append(create_element_from_dict('NumeroContoFinanziato', conto_finanziato['numero_conto']))
                    else:
                        # Log di debug per identificare il problema
                        print(f"DEBUG: Conto non trovato per ID_totale_finanziato: {finanziato_da_id}")
                        transazione_elem.append(create_element_from_dict('NumeroContoFinanziato', "Conto non trovato"))



# Pre-processamento: costruisci il dizionario finanziati_dict
def pre_process(finanziati, conti_bancari):
    """Crea un dizionario finanziati_dict per associare direttamente ID_totale_finanziato a NumeroConto"""
    finanziati_dict = {}
    for conto in conti_bancari:
        finanziati_dict[conto["ID_totale"]] = conto
    return finanziati_dict


def create_xml():
    # Carica i dati dai CSV
    azionisti = read_csv("azionisti.csv")
    aziende = read_csv("aziende.csv")
    conti_bancari = read_csv("conti_bancari.csv")
    transazioni = read_csv("transazioni.csv")
    percentuali = read_csv("percentuali_100.csv")

    # Pre-processamento per associare ID_totale_finanziato ai conti
    finanziati_dict = pre_process(conti_bancari, conti_bancari)

    # Organizza i dati in dizionari per accesso rapido
    aziende_dict = {a["ID_azienda"]: a for a in aziende}
    conti_bancari_dict = {}
    transazioni_dict = {}
    percentuali_dict = {}

    for p in percentuali:
        percentuali_dict.setdefault(p["ID_totale"], []).append(p)
    for c in conti_bancari:
        conti_bancari_dict.setdefault(c["ID_totale"], []).append(c)
    for t in transazioni:
        transazioni_dict.setdefault(t["ID_totale"], []).append(t)

    # Pre-elabora le aziende possedute
    id_aziende_possedute = {percentuale['ID_azienda'] for percentuale in percentuali}

    # Crea la radice XML
    root = ET.Element("Root")

    revisore_elem = ET.SubElement(root, 'REVISIONATO_DA')
    revisore_elem.append(create_element_from_dict('Nome', 'GAFI-FATF'))
    revisore_elem.append(create_element_from_dict('Email', 'Contact@fatf-gafi.org'))
    revisore_elem.append(create_element_from_dict('Sede_principale', 'Parigi'))
    revisore_elem.append(create_element_from_dict('Riferimenti_pubblici', 'https://www.fatf-gafi.org/en/home.html'))
    revisore_elem.append(create_element_from_dict('Telefono', '+33 1 45 24 90 90'))

    azionisti_filtrati = [a for a in azionisti if a["ID_totale"] in percentuali_dict]

    for i, azionista in enumerate(azionisti_filtrati, start=1):
        start_time = time.time()
        print(f"Elaborazione azionista {i}/{len(azionisti)}: {azionista['nome']} {azionista['cognome']}")

        azionista_elem = ET.SubElement(revisore_elem, "AZIONISTA", attrib={"rischio": azionista["rischio"]})
        azionista_elem.append(create_element_from_dict("ID_azionista", azionista["ID_azionista"]))
        azionista_elem.append(create_element_from_dict("Nome", azionista["nome"]))
        azionista_elem.append(create_element_from_dict("Cognome", azionista["cognome"]))
        azionista_elem.append(create_element_from_dict("Email", azionista["email"]))
        azionista_elem.append(create_element_from_dict("Telefono", azionista["telefono"]))
        azionista_elem.append(create_element_from_dict("PEP", azionista["PEP"]))

        # Documento
        documento = ET.SubElement(azionista_elem, "DOCUMENTO")
        documento.append(create_element_from_dict("Tipo", azionista["tipo_documento"]))
        documento.append(create_element_from_dict("Numero", azionista["numero_documento"]))
        documento.append(create_element_from_dict("DataEmissione", azionista["data_emissione"]))
        documento.append(create_element_from_dict("Scadenza", azionista["scadenza"]))
        documento.append(create_element_from_dict("DataDiNascita", azionista["data_di_nascita"]))
        documento.append(create_element_from_dict("Nazionalità", azionista["nazionalità"]))

        # Conti bancari e transazioni
        conti_azionista = conti_bancari_dict.get(azionista["ID_totale"], [])
        add_conti_bancari(azionista_elem, conti_azionista, transazioni_dict, finanziati_dict, id_aziende_possedute)

        # Aziende possedute
        possiede_elem = ET.SubElement(azionista_elem, "POSSIEDE")
        for percentuale in percentuali_dict.get(azionista["ID_totale"], []):
            azienda = aziende_dict.get(percentuale["ID_azienda"])
            if azienda:
                azienda_elem = ET.SubElement(possiede_elem, "Azienda", attrib={"percentuale": percentuale["percentuale"]})
                azienda_elem.append(create_element_from_dict("ID_azienda", azienda["ID_azienda"]))
                azienda_elem.append(create_element_from_dict("Nome", azienda["nome"]))
                azienda_elem.append(create_element_from_dict("Sede", azienda["sede"]))
                azienda_elem.append(create_element_from_dict("Settore", azienda["settore_azienda"]))

                # Conti bancari e transazioni per l'azienda
                conti_azienda = conti_bancari_dict.get(azienda["ID_totale"], [])
                add_conti_bancari(azienda_elem, conti_azienda, transazioni_dict, finanziati_dict, id_aziende_possedute)

                # Chiamata ricorsiva
                crea_possiede(azienda_elem, azienda, percentuali_dict, aziende_dict, conti_bancari_dict, transazioni_dict, finanziati_dict, set(), id_aziende_possedute)
        
        end_time = time.time()
        print(f"Tempo impiegato per azionista {i}: {end_time - start_time:.2f} secondi")

    # Salva il file XML
    pretty_xml = prettify_xml(root)
    with open("dataset_100.xml", "w", encoding="utf-8") as f:
        f.write(pretty_xml)
    print(f"XML salvato con successo! Elementi totali generati: {total_elements}")



# Esegui la generazione XML
create_xml()
