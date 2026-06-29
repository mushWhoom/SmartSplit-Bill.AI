# test_donut.py
import torch
from transformers import DonutProcessor, VisionEncoderDecoderModel
from PIL import Image
import json, time

# 1. Load processor dan model (otomatis download dari Hugging Face)
print("Mendownload & memuat Donut processor...")
processor = DonutProcessor.from_pretrained("naver-clova-ix/donut-base-finetuned-cord-v2")
print("Mendownload & memuat Donut model...")
model = VisionEncoderDecoderModel.from_pretrained("naver-clova-ix/donut-base-finetuned-cord-v2")

# 2. Tentukan device (GPU kalau ada)
device = "cuda" if torch.cuda.is_available() else "cpu"
model.to(device)

def extract_donut(image_path):
    # Buka gambar
    image = Image.open(image_path).convert("RGB")
    
    # Siapkan input
    pixel_values = processor(image, return_tensors="pt").pixel_values.to(device)
    
    # Inferensi
    start = time.time()
    outputs = model.generate(
        pixel_values,
        max_length=512,
        num_beams=4,
        early_stopping=True
    )
    duration = time.time() - start
    
    # Decode token menjadi teks
    sequence = processor.tokenizer.decode(outputs[0], skip_special_tokens=True)
    
    # Bersihkan tag khusus CORD
    seq_clean = sequence.replace("<s_cord-v2>", "").replace("</s_cord-v2>", "").strip()
    
    # Parse JSON
    try:
        data = json.loads(seq_clean)
    except json.JSONDecodeError:
        data = {"raw_output": seq_clean}
    
    return data, duration

# Uji dua gambar
paths = ["receipts/nota1.jpg", "receipts/nota2.jpg"]
for path in paths:
    print(f"\n{'='*40}")
    print(f"Ekstrak {path}...")
    result, waktu = extract_donut(path)
    print("📋 Hasil Donut:")
    print(json.dumps(result, indent=2, ensure_ascii=False))
    print(f"⏱️ Waktu inferensi: {waktu:.2f} detik")