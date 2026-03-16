import itertools
import io
import docx
import PyPDF2
from fastapi import FastAPI, UploadFile, File
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from transformers import pipeline
from collections import Counter

app = FastAPI()

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

class CeritaInput(BaseModel):
    teks: str

print("Sedang memanaskan mesin AI BERT...")
ner_indo = pipeline("ner", model="cahya/bert-base-indonesian-NER", aggregation_strategy="simple")
print("Mesin AI siap digunakan!")

# --- FUNGSI KECERDASAN BUATAN (AUTO-ALIAS) ---
def buat_kamus_alias_otomatis(daftar_nama):
    """
    Fungsi ini akan menggabungkan nama pendek ke nama panjang.
    Contoh: "Sun" otomatis menjadi "Sunny", "Nal" menjadi "Nala".
    """
    # Urutkan dari yang paling panjang ke paling pendek
    daftar_nama = sorted(list(daftar_nama), key=len, reverse=True)
    kamus_alias = {}
    
    for nama in daftar_nama:
        ditemukan_induk = False
        for induk in set(kamus_alias.values()):
            # Jika nama pendek ada di dalam nama panjang (minimal 3 huruf agar tidak salah gabung)
            if nama in induk and len(nama) >= 3:
                kamus_alias[nama] = induk
                ditemukan_induk = True
                break
        
        if not ditemukan_induk:
            kamus_alias[nama] = nama # Dia adalah nama utuh (induk)
            
    return kamus_alias

def proses_ekstraksi_jaring(teks_novel: str):
    data_grafik = {"nodes": [], "links": []}
    paragraf_novel = [k.strip() for k in teks_novel.split("\n") if len(k.strip()) > 5]
    
    if len(paragraf_novel) < 5:
        kalimat = teks_novel.split(".")
        paragraf_novel = [" ".join(kalimat[i:i+2]) for i in range(0, len(kalimat), 2)]

    # 🌟 FITUR BARU: SENSOR CERDAS (Dynamic Thresholding) 🌟
    # Kalau teksnya pendek (< 3000 huruf), saringan dilonggarkan.
    # Kalau teksnya tebal (PDF/Word), saringan diperketat.
    if len(teks_novel) < 3000:
        MIN_MUNCUL = 1       # Muncul 1 kali langsung dicatat
        MIN_INTERAKSI = 1    # Berinteraksi 1 kali langsung digambar garisnya
    else:
        MIN_MUNCUL = 3       # Harus muncul 3 kali (khusus novel tebal)
        MIN_INTERAKSI = 2    # Harus ngobrol minimal 2 kali (khusus novel tebal)

    KATA_KOTOR = ["Gue", "Elo", "Aku", "Kamu", "Dia", "Mereka", "Kita", "Kami", "Bang", "Kak", "Mas", "Pak", "Bu", "Mba", "Dan", "Yang", "Di", "Ke", "Dari", "Pada"]
    semua_tokoh_ditemukan = []
    
    for paragraf in paragraf_novel:
        teks_aman = paragraf[:1000] 
        try:
            hasil_ner = ner_indo(teks_aman)
            for entitas in hasil_ner:
                if entitas['entity_group'] == 'PER':
                    nama = entitas['word'].title().strip()
                    if len(nama) > 2 and not any(c.isdigit() for c in nama) and not any(c in "#@/\\:" for c in nama):
                        if nama not in KATA_KOTOR:
                            semua_tokoh_ditemukan.append(nama)
        except Exception:
            continue 

    # Gunakan sensor cerdas di sini
    frekuensi_tokoh = Counter(semua_tokoh_ditemukan)
    tokoh_valid = {nama for nama, jumlah in frekuensi_tokoh.items() if jumlah >= MIN_MUNCUL}

    kamus_alias = buat_kamus_alias_otomatis(tokoh_valid)
    daftar_tokoh_final = list(set(kamus_alias.values()))
    
    jaringan_hubungan = {}
    tokoh_unik = set() 

    for teks in paragraf_novel:
        tokoh_muncul_di_paragraf = set()
        for nama_asli, nama_induk in kamus_alias.items():
            if f" {nama_asli} " in f" {teks} " or f" {nama_asli}." in teks or f" {nama_asli}," in teks:
                tokoh_muncul_di_paragraf.add(nama_induk)
                
        tokoh_muncul = list(tokoh_muncul_di_paragraf)
                
        if len(tokoh_muncul) > 1:
            for pasangan in itertools.combinations(tokoh_muncul, 2):
                pasangan_urut = tuple(sorted(pasangan)) 
                if pasangan_urut in jaringan_hubungan:
                    jaringan_hubungan[pasangan_urut] += 1
                else:
                    jaringan_hubungan[pasangan_urut] = 1

    # Gunakan sensor cerdas di sini juga
    for pasangan, nilai in jaringan_hubungan.items():
        if nilai >= MIN_INTERAKSI:
            tokoh_unik.add(pasangan[0])
            tokoh_unik.add(pasangan[1])
            data_grafik["links"].append({
                "source": pasangan[0], "target": pasangan[1], "value": nilai
            })

    for tokoh in tokoh_unik:
        data_grafik["nodes"].append({"id": tokoh, "group": 1})
        
    return data_grafik

@app.post("/analisis-cerita")
def analisis_cerita(input_data: CeritaInput):
    return proses_ekstraksi_jaring(input_data.teks)

@app.post("/upload-cerita")
async def upload_cerita(file: UploadFile = File(...)):
    teks_ekstrak = ""
    isi_file = await file.read()
    
    try:
        if file.filename.endswith(".docx"):
            doc = docx.Document(io.BytesIO(isi_file))
            teks_ekstrak = "\n".join([p.text for p in doc.paragraphs])
        elif file.filename.endswith(".pdf"):
            pdf = PyPDF2.PdfReader(io.BytesIO(isi_file))
            teks_ekstrak = "\n".join([page.extract_text() for page in pdf.pages if page.extract_text()])
        else:
            return {"error": "Format file tidak didukung. Gunakan .docx atau .pdf"}
            
        return proses_ekstraksi_jaring(teks_ekstrak)
    except Exception as e:
        return {"error": f"Gagal membaca file: {str(e)}"}