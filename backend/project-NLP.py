import spacy
import pandas as pd
import itertools
import stanza
# from sympy import print
from transformers import BertTokenizer
from transformers import pipeline


# nlp = spacy.load("xx_ent_wiki_sm")
# doc = nlp("Arga menatap Nala yang sedang duduk termenung di perpustakaan, sementara Alep sibuk merapikan buku.")
# print(doc)
# print("--- TOKOH YANG DITEMUKAN ---")
# for entitas in doc.ents:
#     if entitas.label_ == "PER" or entitas.label_ == "PERSON":
#         print(f"- Tokoh: {entitas.text}")
# stanza.download('id')
# nlp_stanza = stanza.Pipeline('id')
# doc = nlp_stanza("Arga: Aku udah sampai rumah, Sun.")
# print(doc)
# print(doc.entities)
# print("--- TOKOH YANG DITEMUKAN ---")
# for entitas in doc.ents:
#     if entitas.label_ == "PER" or entitas.label_ == "PERSON":
#         print(f"👤 {entitas.text}")

# with open("Novel Arga.docx", "r") as file:
#     text = file.read()
# print(text)    


# 1. Kita panggil pipeline khusus NER
# Kita pakai model khusus bahasa Indonesia dan menambahkan trik "aggregation"
ner_indo = pipeline(
    "ner", 
    model="cahya/bert-base-indonesian-NER", 
    aggregation_strategy="simple"
)

text = "Arga menatap Nala yang sedang duduk termenung di perpustakaan, sementara Alep sibuk merapikan buku."

# 2. Mesin otomatis memotong teks sekaligus menebak entitasnya
hasil = ner_indo(text)

print("--- HASIL RAW DARI MESIN ---")
print(hasil) # Kita print hasil mentahnya agar kamu bisa melihat struktur datanya

print("\n--- TOKOH YANG DITEMUKAN ---")
for entitas in hasil:
    # Karena kita pakai aggregation_strategy, namanya berubah dari 'entity' menjadi 'entity_group'
    if entitas['entity_group'] == "PER": 
        print(f"- Tokoh: {entitas['word']}")


# 1. Kita buat list semua karakter di novelmu
daftar_tokoh = ["Arga", "Nala", "Alep", "Waskita","Sunny","rani"]

# 2. Simulasi 3 paragraf/kalimat dalam novel
paragraf_novel = [
    "Arga menatap Nala yang sedang duduk termenung di perpustakaan.",
    "Sementara itu, Alep sibuk merapikan buku di sudut ruangan.",
    "Nala bertanya kepada Alep tentang buku itu, tapi Arga hanya diam memperhatikannya."
]

jaring_hubungan = {}

print("--- ANALISIS INTERAKSI KARAKTER ---")
for indeks, teks in enumerate(paragraf_novel):
    # Cari siapa saja tokoh yang ada di paragraf ini
    tokoh_muncul = [tokoh for tokoh in daftar_tokoh if tokoh in teks]
    print(f"Paragraf {indeks+1} -> Tokoh: {tokoh_muncul}")
    
    # Jika ada lebih dari 1 tokoh, berarti mereka berinteraksi!
    if len(tokoh_muncul) > 1:
        # Buat pasangan interaksi (kombinasi)
        for pasangan in itertools.combinations(tokoh_muncul, 2):
            pasangan_urut = tuple(sorted(pasangan)) # Urutkan agar Arga-Nala sama dengan Nala-Arga
            if pasangan_urut in jaring_hubungan:
                jaring_hubungan[pasangan_urut] += 1
            else:
                jaring_hubungan[pasangan_urut] = 1

print("\n--- KEKUATAN HUBUNGAN (EDGES) ---")
for pasangan, skor in jaring_hubungan.items():
    print(f"- {pasangan[0]} berinteraksi dengan {pasangan[1]} sebanyak {skor} kali")