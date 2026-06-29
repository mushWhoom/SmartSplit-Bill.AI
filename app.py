import streamlit as st
from ai_agent import split_bill_agent, process_split_bill_query
from utils import SplitBillCalculator, generate_summary
from receipt_extractor import extract_receipt_data
import json

with st.sidebar:
    st.divider()
    st.header("📤 Upload Nota")
    uploaded_file = st.file_uploader("Pilih foto nota", type=["jpg", "jpeg", "png"])
    
    if uploaded_file is not None:
        # Simpan sementara
        temp_path = "temp_receipt.jpg"
        with open(temp_path, "wb") as f:
            f.write(uploaded_file.getbuffer())
        
        st.image(uploaded_file, caption="Nota yang diupload", use_container_width=True)
        
        if st.button("🔍 Ekstrak Data Nota"):
            with st.spinner("Mengekstrak data dari nota..."):
                result = extract_receipt_data(temp_path)
                st.session_state.extracted_data = result
                st.success("Ekstraksi selesai!")
                st.json(result)
        
        # Hapus file sementara
        if os.path.exists(temp_path):
            os.remove(temp_path)

# Tombol untuk menggunakan data ekstrak ke chat
if "extracted_data" in st.session_state and st.session_state.extracted_data:
    if st.button("💬 Lanjut ke Split Bill"):
        # Format pesan untuk AI agent
        data = st.session_state.extracted_data
        prompt = f"Saya punya nota dengan detail:\n"
        prompt += f"Total: {data.get('What is the total amount?', 'tidak diketahui')}\n"
        prompt += f"Tanggal: {data.get('What is the date?', 'tidak diketahui')}\n"
        prompt += f"Item: {data.get('List all items and their prices one by one?', 'tidak ada')}\n"
        prompt += "Tolong bantu hitung split bill untuk 4 orang dengan tax 11% dan tip 10%."
        st.session_state.messages.append({"role": "user", "content": prompt})
        st.rerun()

# Page config
st.set_page_config(
    page_title="💸 Smart Split Bill AI",
    page_icon="💸",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS
st.markdown("""
<style>
    .stApp {
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
    }
    .main-header {
        text-align: center;
        padding: 2rem;
        background: rgba(255,255,255,0.1);
        border-radius: 15px;
        margin-bottom: 2rem;
    }
    .result-card {
        background: rgba(255,255,255,0.95);
        padding: 1.5rem;
        border-radius: 10px;
        box-shadow: 0 4px 6px rgba(0,0,0,0.1);
    }
</style>
""", unsafe_allow_html=True)

# Header
st.markdown("""
<div class="main-header">
    <h1>💸 Smart Split Bill AI</h1>
    <p style="font-size: 1.2rem; opacity: 0.9;">
        Pecah tagihan jadi lebih mudah & adil dengan bantuan AI!
    </p>
</div>
""", unsafe_allow_html=True)

# Initialize session state
if "messages" not in st.session_state:
    st.session_state.messages = [
        {
            "role": "assistant",
            "content": """👋 **Halo! Gue SplitBillBuddy, siap bantu lo pecah tagihan!**

Mau split bill kayak gimana nih? Gue bisa bantu:
- ✅ Split rata (semua bayar sama)
- ✅ Split berdasarkan pesanan (individual)
- ✅ Hitung tax, tip, & diskon otomatis
- ✅ Breakdown detail per orang

**Contoh yang bisa lo ketik:**
- "Makan 4 orang total 500rb, tax 10%, tip 15%"
- "Gue pesen nasi goreng 45rb, Budi mie goreng 35rb, Ani sate 60rb. Tax 10% ya"

Silakan ceritain detail tagihan lo! 😊"""
        }
    ]

# Sidebar - Quick Calculator
with st.sidebar:
    st.header("⚡ Quick Calculator")
    st.caption("Buat hitung cepet tanpa chat")
    
    with st.form("quick_calc_form"):
        calc = SplitBillCalculator()
        
        subtotal = st.number_input("💰 Subtotal (Rp)", 
                                    min_value=0, 
                                    value=500000, 
                                    step=10000,
                                    format="%d")
        
        num_people = st.number_input("👥 Jumlah Orang", 
                                      min_value=1, 
                                      value=4)
        
        col1, col2 = st.columns(2)
        with col1:
            tip_pct = st.slider("💝 Tip (%)", 0, 30, 10)
        with col2:
            tax_pct = st.slider("🏷️ Tax (%)", 0, 20, 11)
        
        discount = st.number_input("🎫 Diskon (Rp)", 
                                    min_value=0, 
                                    value=0, 
                                    step=5000,
                                    format="%d")
        
        # Auto-add participants
        for i in range(num_people):
            calc.add_participant(f"Orang {i+1}")
        
        if st.form_submit_button("🚀 Hitung Cepat", use_container_width=True):
            result = calc.calculate_equal_split(subtotal, tip_pct, tax_pct, discount)
            
            st.divider()
            st.subheader("📊 Hasil")
            
            # Summary metrics
            col1, col2 = st.columns(2)
            with col1:
                st.metric("💵 Total", f"Rp {result['total']:,.0f}")
            with col2:
                st.metric("👤 Per Orang", f"Rp {result['per_person']:,.0f}")
            
            # Detailed breakdown
            st.write("**Detail Pembayaran:**")
            for person in result['breakdown']:
                st.info(f"🧑 **{person['person']}**: Rp {person['amount']:,.0f}")

# ... (setelah form quick calculator)
st.divider()
st.subheader("🧮 Split Individual (Manual)")
with st.form("individual_form"):
    st.write("Masukkan data pesanan:")
    # Input peserta
    peserta_text = st.text_area("Nama peserta (pisah koma)", "Budi, Ani, Cici")
    # Input item per peserta
    items_text = st.text_area(
        "Item per orang (format: Nama: Item(Harga), Item(Harga); ...)",
        "Budi: Nasi Goreng(45000), Es Teh(5000); Ani: Mie Goreng(35000), Jeruk(7000); Cici: Sate(60000), Air Mineral(5000)"
    )
    tax_pct = st.slider("Tax (%)", 0, 20, 11)
    tip_pct = st.slider("Tip (%)", 0, 30, 10)
    diskon = st.number_input("Diskon (Rp)", 0, value=0)

    if st.form_submit_button("Hitung Individual"):
        # Parse input
        peserta = [p.strip() for p in peserta_text.split(",")]
        # Reset kalkulator
        calc = SplitBillCalculator()
        for p in peserta:
            calc.add_participant(p)

        # Parse item per orang
        # Format: "Budi: Nasi Goreng(45000), Es Teh(5000); Ani: ..."
        subtotal = 0
        for block in items_text.split(";"):
            block = block.strip()
            if not block:
                continue
            if ":" not in block:
                st.error(f"Format salah: {block}")
                continue
            nama, items_str = block.split(":", 1)
            nama = nama.strip()
            # Cari peserta
            person = next((p for p in calc.participants if p["name"] == nama), None)
            if not person:
                st.error(f"Peserta '{nama}' tidak ditemukan di daftar.")
                continue
            # Parse item: "Nasi Goreng(45000), Es Teh(5000)"
            import re
            item_entries = re.findall(r'([^,]+?)\((\d+)\)', items_str)
            for item_name, price_str in item_entries:
                item_name = item_name.strip()
                price = int(price_str)
                idx = len(calc.items)
                calc.add_item(item_name, price)
                calc.assign_item_to_person(nama, idx)
                subtotal += price

        # Hitung
        result = calc.calculate_individual_split(subtotal, tip_pct, tax_pct, diskon)
        if "error" in result:
            st.error(result["error"])
        else:
            st.success("Perhitungan selesai!")
            st.write(f"**Subtotal:** Rp {subtotal:,}")
            st.write(f"**Tax:** Rp {result['tax_amount']:,}")
            st.write(f"**Tip:** Rp {result['tip_amount']:,}")
            st.write(f"**Total:** Rp {result['total']:,}")
            st.write("### Breakdown:")
            st.table(result["breakdown"])
# Main Chat Area
st.header("💬 Chat dengan SplitBillBuddy")

# Display chat history
for message in st.session_state.messages:
    with st.chat_message(message["role"]):
        st.markdown(message["content"])

# Chat input
if prompt := st.chat_input("Ketik detail tagihan lo disini..."):
    # Add user message
    st.session_state.messages.append({"role": "user", "content": prompt})
    
    # Display user message
    with st.chat_message("user"):
        st.markdown(prompt)
    
    # Get AI response
    with st.chat_message("assistant"):
        with st.spinner("🤔 Mikir dulu bentar..."):
            try:
                response = split_bill_agent.run(prompt)
                ai_response = response.content
                st.markdown(ai_response)
            except Exception as e:
                ai_response = f"❌ Waduh error: {str(e)}\n\nCoba lagi ya!"
                st.error(ai_response)
    
    # Add AI response to history
    st.session_state.messages.append({"role": "assistant", "content": ai_response})

# Footer
st.divider()
st.caption("💡 **Tips:** Lo bisa kasih detail lengkap biar hasilnya makin akurat!")
st.caption("Made with ❤️ using Agno + Streamlit")