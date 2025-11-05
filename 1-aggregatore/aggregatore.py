import pandas as pd

# Carica il file CSV
file_path_1 = "transazioni.csv"  # Sostituisci con il percorso del tuo file
file_path_2 = "transazioni2.csv"  # Sostituisci con il percorso del tuo file
file_path_3 = "transazioni3.csv"  # Sostituisci con il percorso del tuo file

df_1 = pd.read_csv(file_path_1)
df_2 = pd.read_csv(file_path_2)
df_3 = pd.read_csv(file_path_3)

final_subset_100 = pd.concat([df_1, df_2, df_3], ignore_index=True)

final_subset_100.to_csv("transazioni.csv", index=False)

print("File uniti correttamente!")