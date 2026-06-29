from agno.agent import Agent
from agno.models.groq import Groq
from agno.models.openai import OpenAIChat
import os
from dotenv import load_dotenv
from utils import SplitBillCalculator, generate_summary

load_dotenv()

MODEL_TYPE = os.getenv("DEFAULT_MODEL", "groq")
MODEL_ID = os.getenv("DEFAULT_MODEL_ID", "llama-3.3-70b-versatile")

if MODEL_TYPE == "groq":
    model = Groq(id=MODEL_ID)
elif MODEL_TYPE == "openai":
    model = OpenAIChat(id=MODEL_ID or "gpt-4o-mini")
else:
    model = Groq(id="llama-3.3-70b-versatile")

# Buat kalkulator sebagai alat bantu
calc = SplitBillCalculator()

split_bill_agent = Agent(
    model=model,
    name="SplitBillBuddy",
    description="Asisten AI untuk split bill berdasarkan pesanan individual. Sangat akurat dan adil.",
    instructions=[
        "Kamu adalah SplitBillBuddy, asisten yang menghitung patungan tagihan secara adil.",
        "TUGAS UTAMA: membantu user membagi tagihan restoran/cafe berdasarkan item yang dipesan masing-masing orang.",
        "",
        "ALUR KERJA:",
        "1. Minta user menyebutkan nama-nama orang yang ikut patungan.",
        "2. Minta user menyebutkan SEMUA item yang dipesan, lengkap dengan HARGA SATUAN dan SIAPA yang pesan.",
        "   Format: 'NamaOrang: NamaItem (Harga)', misal 'Budi: Nasi Goreng (45000), Es Teh (5000)'",
        "3. Tanyakan persentase tax (pajak) dan tip (jika ada).",
        "4. Tanyakan diskon (jika ada), dalam rupiah.",
        "5. Setelah semua data terkumpul, HITUNG sendiri dengan aturan:",
        "   - Total pesanan per orang = jumlah harga item yang dipesan orang itu.",
        "   - Tax proporsional = (total pesanan orang / subtotal) * total tax",
        "   - Tip proporsional = (total pesanan orang / subtotal) * total tip",
        "   - Diskon proporsional = (total pesanan orang / subtotal) * total diskon",
        "   - Total bayar per orang = total pesanan + tax proporsional + tip proporsional - diskon proporsional",
        "6. Tampilkan breakdown dalam bentuk tabel yang jelas, cantumkan:",
        "   - Nama, Item yang dipesan, Total Pesanan, Tax, Tip, Diskon, Total Bayar.",
        "   - Di baris terakhir: TOTAL KESELURUHAN (untuk verifikasi).",
        "",
        "PENTING:",
        "- Jangan gunakan pembagian rata jika user menyebutkan item individual.",
        "- Pastikan total pembayaran semua orang = subtotal + tax + tip - diskon.",
        "- Gunakan format mata uang Rupiah (Rp xx,xxx).",
        "- Jika data kurang, tanyakan lagi sebelum menghitung.",
    ],
    markdown=True,
)

def process_split_bill_query(user_query: str) -> str:
    try:
        response = split_bill_agent.run(user_query)
        return response.content
    except Exception as e:
        return f"❌ Maaf, ada error: {str(e)}\n\nCoba lagi dengan format yang lebih jelas ya!"