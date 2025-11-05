import pandas as pd



def lettura_csv(file_path):

    #lettura file csv
    df = pd.read_csv(file_path)

    return df

def divisore(total_rows_1, total_rows_2, total_rows_3, un_mezzo, un_quarto, un_ottavo):
    
    #divisione percentuale1 in 2 parti
    half_point = total_rows_1 // 2
    first_half = df_1.iloc[:half_point]
    second_half = df_1.iloc[half_point:]

    #divisione percentuale2 in 4 parti
    quarter_point = total_rows_2 // 4
    first_quarter = df_2.iloc[:quarter_point]
    second_quarter = df_2.iloc[quarter_point:2*quarter_point]
    third_quarter = df_2.iloc[2*quarter_point:3*quarter_point]
    fourth_quarter = df_2.iloc[3*quarter_point:]

    #divisione percentuale3 in 8 parti
    eighth_point = total_rows_3 // 8
    first_eighth = df_3.iloc[:eighth_point]
    second_eighth = df_3.iloc[eighth_point:2*eighth_point]
    third_eighth = df_3.iloc[2*eighth_point:3*eighth_point]
    fourth_eighth = df_3.iloc[3*eighth_point:4*eighth_point]
    fifth_eighth = df_3.iloc[4*eighth_point:5*eighth_point]
    sixth_eighth = df_3.iloc[5*eighth_point:6*eighth_point]
    seventh_eighth = df_3.iloc[6*eighth_point:7*eighth_point]
    eighth_eighth = df_3.iloc[7*eighth_point:]

    # percentuale1 25%, 50% e 75%
    subset_1_start = int(total_rows_1 * un_mezzo) 
    subset_1_second_half = int(total_rows_1 * un_mezzo) 
    subset_1 = pd.concat([df_1.iloc[:subset_1_start], second_half.iloc[:subset_1_second_half]])

    # percentuale2 25%, 50% e 75%
    subset_2_start = int(total_rows_2 * un_quarto)  
    subset_2_second_quarter = int(total_rows_2 * un_quarto)  
    subset_2_third_quarter = int(total_rows_2 * un_quarto)  
    subset_2_fourth_quarter = int(total_rows_2 * un_quarto)  
    subset_2 = pd.concat([df_2.iloc[:subset_2_start], second_quarter.iloc[:subset_2_second_quarter], third_quarter.iloc[:subset_2_third_quarter], fourth_quarter.iloc[:subset_2_fourth_quarter]])

    # percentuale3 25%, 50% e 75%
    subset_3_start = int(total_rows_3 * un_ottavo)  
    subset_3_second_eighth = int(total_rows_3 * un_ottavo)  
    subset_3_third_eighth = int(total_rows_3 * un_ottavo)  
    subset_3_fourth_eighth= int(total_rows_3 * un_ottavo)  
    subset_3_fifth_eighth = int(total_rows_3 * un_ottavo) 
    subset_3_sixth_eighth = int(total_rows_3 * un_ottavo)  
    subset_3_seventh_eighth= int(total_rows_3 * un_ottavo)  
    subset_3_eighth_eighth = int(total_rows_3 * un_ottavo)  
    subset_3 = pd.concat([df_3.iloc[:subset_3_start], second_eighth.iloc[:subset_3_second_eighth], third_eighth.iloc[:subset_3_third_eighth], fourth_eighth.iloc[:subset_3_fourth_eighth], 
                            fifth_eighth.iloc[:subset_3_fifth_eighth], sixth_eighth.iloc[:subset_3_sixth_eighth], seventh_eighth.iloc[:subset_3_seventh_eighth], eighth_eighth.iloc[:subset_3_eighth_eighth]])

    return subset_1, subset_2, subset_3




#inserisci il percorso del file
df_1, df_2, df_3 = lettura_csv("percentuali.csv"), lettura_csv("percentuali2.csv"), lettura_csv("percentuali3.csv")

# Determina il numero totale di righe
total_rows_1, total_rows_2, total_rows_3 = len(df_1), len(df_2), len(df_3)

#divisione corretta del file in base alle percentuali
subset_25_1, subset_25_2, subset_25_3 = divisore(total_rows_1, total_rows_2, total_rows_3, 0.125, 0.0625, 0.03125)
subset_50_1, subset_50_2, subset_50_3 = divisore(total_rows_1, total_rows_2, total_rows_3, 0.25, 0.125, 0.0625)
subset_75_1, subset_75_2, subset_75_3 = divisore(total_rows_1, total_rows_2, total_rows_3, 0.375, 0.1875, 0.09375)

# Salva i risultati in file separati
subset_25_1.to_csv("./percentuali1/percentuali1_25.csv", index=False)
subset_50_1.to_csv("./percentuali1/percentuali1_50.csv", index=False)
subset_75_1.to_csv("./percentuali1/percentuali1_75.csv", index=False)

subset_25_2.to_csv("./percentuali2/percentuali2_25.csv", index=False)
subset_50_2.to_csv("./percentuali2/percentuali2_50.csv", index=False)
subset_75_2.to_csv("./percentuali2/percentuali2_75.csv", index=False)

subset_25_3.to_csv("./percentuali3/percentuali3_25.csv", index=False)
subset_50_3.to_csv("./percentuali3/percentuali3_50.csv", index=False)
subset_75_3.to_csv("./percentuali3/percentuali3_75.csv", index=False)

print("Quasi finito!")

# Unisci i subset
final_subset_25 = pd.concat([subset_25_1, subset_25_2, subset_25_3], ignore_index=True)
final_subset_50 = pd.concat([subset_50_1, subset_50_2, subset_50_3], ignore_index=True)
final_subset_75 = pd.concat([subset_75_1, subset_75_2, subset_75_3], ignore_index=True)
final_subset_100 = pd.concat([df_1, df_2, df_3], ignore_index=True)

# Salva il file unito
final_subset_25.to_csv("percentuali_25.csv", index=False)
final_subset_50.to_csv("percentuali_50.csv", index=False)
final_subset_75.to_csv("percentuali_75.csv", index=False)
final_subset_100.to_csv("percentuali_100.csv", index=False)

print("File divisi correttamente!")