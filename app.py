import streamlit as st
import pandas as pd
import plotly.express as px
import json

st.set_page_config(page_title="Dashboard Prediksi Minat Grab Jabar", layout="wide")

st.title("🚗 Dashboard Spasial Prediksi Minat Transportasi Online Grab")
st.markdown("**Provinsi Jawa Barat | Visualisasi Hasil Prediksi Model LightGBM**")
st.markdown("---")

@st.cache_data
def load_data():
    df = pd.read_csv("prediksi_grab_jabar_2025.csv")
    df["Nilai_Prediksi"] = pd.to_numeric(df["Nilai_Prediksi"], errors="coerce")

    # --- PEMBERSIHAN STRING WILAYAH (SOLUSI PETA TERWARNAI) ---
    df["Wilayah"] = df["Wilayah"].astype(str)
    df["Wilayah"] = df["Wilayah"].str.replace(", Jawa Barat, Indonesia", "", regex=False)
    df["Wilayah"] = df["Wilayah"].str.replace("Kabupaten ", "", regex=False)
    df["Wilayah"] = df["Wilayah"].str.strip()

    return df

@st.cache_data
def load_geojson():
    with open("jawa_barat.geojson", "r", encoding="utf-8") as f:
        return json.load(f)

try:
    df = load_data()
    geojson_jabar = load_geojson()

    # Deteksi otomatis kunci properti nama wilayah pada GeoJSON
    sample_props = geojson_jabar["features"][0]["properties"]
    possible_keys = ["Kabupaten", "nama_kabupaten", "WADMKK", "NAME_2", "KABUPATEN", "name"]
    key_name = next((k for k in possible_keys if k in sample_props), list(sample_props.keys())[0])

    rata_rata = df["Nilai_Prediksi"].mean()

    col_kiri, col_kanan = st.columns([3, 2])

    with col_kiri:
        st.subheader("📍 Visualisasi Peta Spasial Jawa Barat")
        fig = px.choropleth_mapbox(
            df,
            geojson=geojson_jabar,
            locations="Wilayah",
            featureidkey=f"properties.{key_name}",
            color="Nilai_Prediksi",
            color_continuous_scale="OrRd",
            mapbox_style="carto-positron",
            zoom=7.2,
            center={"lat": -6.914744, "lon": 107.609810},
            opacity=0.85,
            labels={"Nilai_Prediksi": "Nilai Prediksi", "Wilayah": "Kabupaten/Kota"},
            hover_name="Wilayah"
        )
        fig.update_layout(margin={"r": 0, "t": 0, "l": 0, "b": 0}, height=500)
        st.plotly_chart(fig, use_container_width=True)

    with col_kanan:
        st.metric(label="Rata-Rata Nilai Prediksi Jawa Barat", value=f"{rata_rata:.2f}")
        st.markdown("---")
        st.subheader("📊 Peringkat Nilai Prediksi Wilayah")

        df_sorted = df.sort_values(by="Nilai_Prediksi", ascending=False).reset_index(drop=True)
        st.dataframe(
            df_sorted.style.format({"Nilai_Prediksi": "{:.2f}"}),
            column_config={
                "Wilayah": "Kabupaten / Kota",
                "Nilai_Prediksi": "Rata-Rata Prediksi"
            },
            use_container_width=True,
            height=380
        )
except Exception as e:
    st.error(f"Gagal memuat data atau berkas GeoJSON: {e}")
