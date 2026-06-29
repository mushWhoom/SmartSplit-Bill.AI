# test_pix2struct.py
import torch
from transformers import Pix2StructProcessor, Pix2StructForConditionalGeneration
from PIL import Image
import time

print("Mendownload & memuat Pix2Struct processor...")
processor = Pix2StructProcessor.from_pretrained("google/pix2struct-docvqa-base")
print("Mendownload & memuat Pix2Struct model...")
model = Pix2StructForConditionalGeneration.from_pretrained("google/pix2struct-docvqa-base")

device = "cuda" if torch.cuda.is_available() else "cpu"
model.to(device)

def tanya_nota(image_path, pertanyaan):
    image = Image.open(image_path).convert("RGB")
    # Gabungkan gambar dengan teks pertanyaan
    inputs = processor(images=image, text=pertanyaan, return_tensors="pt").to(device)
    
    start = time.time()
    outputs = model.generate(**inputs, max_new_tokens=100)
    durasi = time.time() - start
    
    jawaban = processor.decode(outputs[0], skip_special_tokens=True)
    return jawaban, durasi

# Daftar pertanyaan yang ingin diekstrak
pertanyaan_list = [
    "What is the total amount?",
    "List all purchased items and their prices",
    "What is the date of purchase?"
]

for i in range(1, 3):
    path = f"receipts/nota{i}.jpg"
    print(f"\n{'='*40}")
    print(f"Ekstrak {path}...")
    for tanya in pertanyaan_list:
        jawab, dur = tanya_nota(path, tanya)
        print(f"❓ {tanya}")
        print(f"💬 {jawab}")
        print(f"⏱️ Waktu: {dur:.2f} detik")
        print()