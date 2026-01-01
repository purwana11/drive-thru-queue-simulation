# =============================================================
# STREAMLIT APP
# TA-14 Simulasi Antrean Drive-Thru Restoran Cepat Saji
# =============================================================

import simpy
import random
import pandas as pd
import streamlit as st
import matplotlib.pyplot as plt

# -------------------------------------------------------------
# PARAMETER SIMULASI
RANDOM_SEED = 42
SIM_TIME = 1000

MIN_INTERARRIVAL = 2
MAX_INTERARRIVAL = 6

MIN_SERVICE = 3
MAX_SERVICE = 8

# -------------------------------------------------------------
# PROSES KENDARAAN
def vehicle_process(env, name, cashier, records):
    arrival_time = env.now

    with cashier.request() as req:
        yield req
        start_service = env.now
        waiting_time = start_service - arrival_time

        service_duration = random.randint(MIN_SERVICE, MAX_SERVICE)
        yield env.timeout(service_duration)

        finish_time = env.now
        system_time = finish_time - arrival_time

        records.append({
            "Vehicle": name,
            "Arrival Time": arrival_time,
            "Start Service": start_service,
            "Finish Time": finish_time,
            "Waiting Time": waiting_time,
            "Service Duration": service_duration,
            "System Time": system_time
        })

# -------------------------------------------------------------
# GENERATOR KEDATANGAN
def vehicle_generator(env, cashier, records):
    i = 0
    while True:
        i += 1
        env.process(vehicle_process(env, f"Vehicle-{i}", cashier, records))
        interarrival = random.randint(MIN_INTERARRIVAL, MAX_INTERARRIVAL)
        yield env.timeout(interarrival)

# -------------------------------------------------------------
# FUNGSI SIMULASI
def run_simulation(num_cashiers):
    random.seed(RANDOM_SEED)

    env = simpy.Environment()
    cashier = simpy.Resource(env, capacity=num_cashiers)
    records = []

    env.process(vehicle_generator(env, cashier, records))
    env.run(until=SIM_TIME)

    return pd.DataFrame(records)

# -------------------------------------------------------------
# STREAMLIT UI
st.set_page_config(page_title="Simulasi Drive-Thru", layout="wide")

st.title("🚗 Simulasi Antrean Drive-Thru Restoran Cepat Saji")
st.markdown("""
Aplikasi ini mensimulasikan **antrean kendaraan pada layanan drive-thru**
menggunakan **Discrete-Event Simulation (SimPy)**.
""")

# -------------------------------------------------------------
# PILIH SKENARIO
st.sidebar.header("⚙️ Pengaturan Simulasi")
scenario = st.sidebar.radio(
    "Pilih Skenario:",
    ("Skenario A - 1 Kasir", "Skenario B - 2 Kasir")
)

num_cashiers = 1 if "1 Kasir" in scenario else 2

# -------------------------------------------------------------
# JALANKAN SIMULASI
if st.button("▶️ Jalankan Simulasi"):
    df = run_simulation(num_cashiers)

    st.subheader("📋 Data Hasil Simulasi")
    st.dataframe(df.head(20))

    # Statistik
    st.subheader("📊 Statistik Kinerja Sistem")
    col1, col2, col3 = st.columns(3)

    col1.metric("Jumlah Kendaraan", len(df))
    col2.metric("Rata-rata Waktu Tunggu (menit)", round(df["Waiting Time"].mean(), 2))
    col3.metric("Waktu Tunggu Maksimum (menit)", round(df["Waiting Time"].max(), 2))

    # ---------------------------------------------------------
    # HISTOGRAM
    st.subheader("📈 Distribusi Waktu Tunggu")
    fig1, ax1 = plt.subplots()
    ax1.hist(df["Waiting Time"], bins=20)
    ax1.set_xlabel("Waktu Tunggu (menit)")
    ax1.set_ylabel("Frekuensi")
    st.pyplot(fig1)

    # ---------------------------------------------------------
    # LINE CHART
    st.subheader("📉 Waktu Tunggu per Kendaraan")
    fig2, ax2 = plt.subplots()
    ax2.plot(df.index + 1, df["Waiting Time"])
    ax2.set_xlabel("Urutan Kendaraan")
    ax2.set_ylabel("Waktu Tunggu (menit)")
    st.pyplot(fig2)

    st.success("✅ Simulasi berhasil dijalankan")
