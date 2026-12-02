from __future__ import annotations

import os
from pathlib import Path

import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import psycopg2
import streamlit as st

BASE_DIR = Path(__file__).resolve().parent
DATA_DIR = BASE_DIR / "data"

st.set_page_config(
    page_title="SIM Cabai Merah Sumatera Utara",
    page_icon="🌶️",
    layout="wide",
    initial_sidebar_state="expanded",
)

st.markdown(
    """
    <style>
    :root { --forest:#145b43; --forest2:#246e53; --cream:#fbf8ee; --orange:#d98226; --ink:#25352f; }
    .stApp { background: #fbfaf6; color: var(--ink); }
    [data-testid="stSidebar"] { background: #f0f4f1; border-right: 1px solid #d9e2dc; }
    [data-testid="stSidebar"] h1, [data-testid="stSidebar"] h2 { color: var(--forest); }
    .hero { background: linear-gradient(115deg,#164d3d 0%,#2b7357 57%,#777d3e 100%); color:#fffaf0; padding:30px 34px; border-radius:0 0 26px 26px; margin: -1.2rem 0 1.25rem 0; }
    .hero h1 { color:#fffaf0; font-family: Georgia,serif; font-size:2.45rem; margin:0 0 .35rem 0; }
    .hero p { color:#edf4ee; font-size:1.03rem; margin:.25rem 0 .8rem 0; }
    .pill { display:inline-block; background:rgba(255,255,255,.16); border:1px solid rgba(255,255,255,.14); color:white; border-radius:18px; padding:6px 12px; margin:4px 6px 0 0; font-size:.82rem; }
    .metric-card { background:#fff; border:1px solid #e4e4d9; border-top:5px solid #246e53; border-radius:19px; padding:16px 18px; min-height:145px; box-shadow:0 2px 9px rgba(20,45,33,.035); }
    .metric-label { color:#72766f; font-size:.78rem; letter-spacing:.07em; text-transform:uppercase; font-weight:650; }
    .metric-value { color:#184f3d; font-family:Georgia,serif; font-size:2.0rem; font-weight:700; margin:7px 0 3px 0; line-height:1.15; }
    .metric-sub { color:#b35c35; font-size:.86rem; }
    .section-title { color:#205642; font-family:Georgia,serif; font-size:1.35rem; font-weight:700; margin: .25rem 0 .8rem 0; }
    .insight { background:#fff6e3; border-left:5px solid #da8a2b; border-radius:12px; padding:14px 18px; color:#3d3a2e; margin:.75rem 0 1rem 0; }
    .small-note { color:#78817b; font-size:.82rem; }
    .source-box { border:1px solid #dde5de; background:white; padding:14px 16px; border-radius:13px; }
    div[data-testid="stTabs"] button[aria-selected="true"] { color:#176449; border-bottom-color:#176449; }
    </style>
    """,
    unsafe_allow_html=True,
)


def id_number(value: float | int | None, digits: int = 2) -> str:
    if value is None or pd.isna(value):
        return "—"
    raw = f"{float(value):,.{digits}f}"
    return raw.replace(",", "X").replace(".", ",").replace("X", ".")


def load_from_csv() -> tuple[pd.DataFrame, pd.DataFrame, pd.DataFrame]:
    region = pd.read_csv(DATA_DIR / "cabai_merah_kabkota_2025.csv")
    province = pd.read_csv(DATA_DIR / "cabai_merah_provinsi_2023_2025.csv")
    sources = pd.DataFrame(
        [
            {"sumber_id": "K01", "nama_sumber": "Statistik Sektoral Sumatera Utara 2025", "url": "https://fliphtml5.com/tmvrg/BAB-5---2025_TRIAL/", "keterangan": "Tabel 5.1.37, 5.1.38, 5.1.40, 5.1.41 dan 5.1.44"},
            {"sumber_id": "K02", "nama_sumber": "Provinsi Sumatera Utara Dalam Angka 2026 - BPS", "url": "https://sumut.bps.go.id/id/publication/2026/02/27/cc9ebe7b48da2db36146409c/sumatera-utara-province-in-figures-2026.html", "keterangan": "Sumber pembanding; klasifikasi cabai besar dan cabai keriting dipisahkan"},
            {"sumber_id": "K03", "nama_sumber": "Statistik Tanaman Hortikultura Sumut 2024 - BPS", "url": "https://sumut.bps.go.id/id/publication/2025/11/14/5738d83643ef4e3cc84ae954/statistics-of-horticulture-crops-of-sumatera-utara-province-2024.html", "keterangan": "Publikasi angka tetap hortikultura tahun 2024"},
        ]
    )
    return region, province, sources


@st.cache_data(ttl=600, show_spinner=False)
def load_data() -> tuple[pd.DataFrame, pd.DataFrame, pd.DataFrame, str]:
    db_url = os.getenv("DATABASE_URL")
    try:
        db_url = st.secrets.get("DATABASE_URL", db_url)
    except Exception:
        pass

    if db_url:
        try:
            with psycopg2.connect(db_url, connect_timeout=12) as conn:
                region = pd.read_sql_query(
                    """SELECT kode_wilayah,nama_wilayah,jenis_wilayah,tahun,komoditas,
                              produksi_ton,luas_panen_ha,produktivitas_ton_ha,
                              produktivitas_ku_ha,pangsa_produksi_persen,
                              pangsa_luas_persen,peringkat_produksi,sumber_id,catatan
                       FROM cabai_wilayah_pusat ORDER BY peringkat_produksi NULLS LAST""",
                    conn,
                )
                province = pd.read_sql_query(
                    """SELECT tahun,produksi_ton,luas_panen_ha,produktivitas_ton_ha,
                              produktivitas_ku_ha,pertumbuhan_produksi_persen,
                              pertumbuhan_luas_persen,sumber_id,catatan
                       FROM cabai_provinsi_pusat ORDER BY tahun""",
                    conn,
                )
                sources = pd.read_sql_query(
                    "SELECT sumber_id,nama_sumber,url,keterangan FROM sumber_data ORDER BY peringkat",
                    conn,
                )
            if region.empty or province.empty:
                raise ValueError("Tabel pusat masih kosong. Jalankan notebook Colab untuk sinkronisasi.")
            return region, province, sources, "Neon PostgreSQL"
        except Exception as exc:
            region, province, sources = load_from_csv()
            return region, province, sources, f"CSV cadangan (koneksi Neon bermasalah: {exc})"

    region, province, sources = load_from_csv()
    return region, province, sources, "CSV lokal (DATABASE_URL belum diatur)"


df_region, df_province, df_sources, data_mode = load_data()

# Tipe data dan perhitungan cadangan jika dashboard dijalankan dari CSV.
for frame in (df_region, df_province):
    for col in ("tahun", "produksi_ton", "luas_panen_ha"):
        if col in frame.columns:
            frame[col] = pd.to_numeric(frame[col], errors="coerce")

if "produktivitas_ton_ha" not in df_region.columns:
    df_region["produktivitas_ton_ha"] = df_region["produksi_ton"] / df_region["luas_panen_ha"].replace(0, pd.NA)
if "produktivitas_ku_ha" not in df_region.columns:
    df_region["produktivitas_ku_ha"] = df_region["produktivitas_ton_ha"] * 10
if "pangsa_produksi_persen" not in df_region.columns:
    total_prod = df_region["produksi_ton"].sum()
    df_region["pangsa_produksi_persen"] = 100 * df_region["produksi_ton"] / total_prod if total_prod else 0
if "pangsa_luas_persen" not in df_region.columns:
    total_area = df_region["luas_panen_ha"].sum()
    df_region["pangsa_luas_persen"] = 100 * df_region["luas_panen_ha"] / total_area if total_area else 0
if "peringkat_produksi" not in df_region.columns:
    df_region["peringkat_produksi"] = df_region["produksi_ton"].rank(method="min", ascending=False).astype("Int64")

if "produktivitas_ton_ha" not in df_province.columns:
    df_province["produktivitas_ton_ha"] = df_province["produksi_ton"] / df_province["luas_panen_ha"].replace(0, pd.NA)
if "produktivitas_ku_ha" not in df_province.columns:
    df_province["produktivitas_ku_ha"] = df_province["produktivitas_ton_ha"] * 10
if "pertumbuhan_produksi_persen" not in df_province.columns:
    df_province["pertumbuhan_produksi_persen"] = df_province["produksi_ton"].pct_change() * 100
if "pertumbuhan_luas_persen" not in df_province.columns:
    df_province["pertumbuhan_luas_persen"] = df_province["luas_panen_ha"].pct_change() * 100

# ---------------- SIDEBAR FILTER ----------------
st.sidebar.markdown("# 🌶️ SIM Cabai Merah")
st.sidebar.caption("Pusat pantau produksi, luas panen, dan produktivitas cabai merah Sumatera Utara.")
st.sidebar.markdown("---")
min_year = int(df_province["tahun"].min())
max_year = int(df_province["tahun"].max())
year = st.sidebar.slider("Tahun analisis", min_value=min_year, max_value=max_year, value=max_year, step=1)
all_regions = sorted(df_region["nama_wilayah"].dropna().unique().tolist())
selected_regions = st.sidebar.multiselect(
    "Kabupaten/Kota",
    options=all_regions,
    default=[],
    help="Kosongkan untuk menampilkan seluruh kabupaten/kota. Rincian wilayah tersedia pada tahun 2025.",
)
st.sidebar.button("Muat ulang data", use_container_width=True, on_click=st.cache_data.clear)
st.sidebar.markdown("---")
st.sidebar.caption(f"Sumber koneksi: {data_mode}")
st.sidebar.caption("Satuan produksi: ton | Luas panen: ha | Produktivitas: ton/ha")

# ---------------- FILTERED DATA ----------------
province_row = df_province.loc[df_province["tahun"] == year]
province_row = province_row.iloc[0] if not province_row.empty else None
region_year = df_region.loc[df_region["tahun"] == year].copy()
if selected_regions:
    region_view = region_year.loc[region_year["nama_wilayah"].isin(selected_regions)].copy()
else:
    region_view = region_year.copy()

if year == 2025 and not region_view.empty:
    if selected_regions:
        production_value = float(region_view["produksi_ton"].sum())
        area_value = float(region_view["luas_panen_ha"].sum())
        yield_value = production_value / area_value if area_value else None
        region_count = int(region_view["nama_wilayah"].nunique())
        kpi_source_note = "Akumulasi wilayah yang dipilih"
    else:
        production_value = float(province_row["produksi_ton"])
        area_value = float(province_row["luas_panen_ha"])
        yield_value = float(province_row["produktivitas_ton_ha"])
        region_count = int(region_view["nama_wilayah"].nunique())
        kpi_source_note = "Total resmi tingkat provinsi"
else:
    production_value = float(province_row["produksi_ton"]) if province_row is not None else None
    area_value = float(province_row["luas_panen_ha"]) if province_row is not None else None
    yield_value = float(province_row["produktivitas_ton_ha"]) if province_row is not None else None
    # Untuk 2023–2024 hanya tersedia satu observasi agregat tingkat provinsi,
    # bukan rincian 33 kabupaten/kota.
    region_count = 1 if province_row is not None else 0
    kpi_source_note = "Agregat tingkat provinsi; bukan jumlah kabupaten/kota"

# ---------------- HEADER ----------------
st.markdown(
    f"""
    <div class="hero">
      <h1>🌶️ SIM Cabai Merah Sumatera Utara</h1>
      <p>Pusat pantau produksi, luas panen, produktivitas, dan persebaran cabai merah kabupaten/kota di Sumatera Utara.</p>
      <span class="pill">33 kabupaten/kota dalam data rinci 2025</span>
      <span class="pill">Tren agregat 2023–2025</span>
      <span class="pill">Tahun analisis {year}</span>
    </div>
    """,
    unsafe_allow_html=True,
)

# ---------------- METRICS ----------------
metric_cols = st.columns(4)
region_unit = "kabupaten/kota" if year == 2025 else "provinsi"
metrics = [
    ("PRODUKSI", f"{id_number(production_value, 2)}", "ton", "Total sesuai seri sumber"),
    ("LUAS PANEN", f"{id_number(area_value, 2)}", "ha", "Luas panen tercatat"),
    ("PRODUKTIVITAS", f"{id_number(yield_value, 2)}", "ton/ha", "Produksi ÷ luas panen"),
    ("WILAYAH", f"{region_count}", region_unit, "Cakupan data yang tersedia"),
]
for col, (label, value, unit, note) in zip(metric_cols, metrics):
    with col:
        st.markdown(
            f"""
            <div class="metric-card">
              <div class="metric-label">{label}</div>
              <div class="metric-value">{value}</div>
              <div>{unit}</div>
              <div class="metric-sub">{note}</div>
            </div>
            """,
            unsafe_allow_html=True,
        )

st.caption(f"Keterangan KPI: {kpi_source_note}. Filter kabupaten/kota hanya memengaruhi rincian tahun 2025. Catatan seri historis: data 2023–2024 pada tabel tahunan sumber berlabel Cabai Besar.")

# ---------------- TABS ----------------
tab_ringkas, tab_prod, tab_trend, tab_compare, tab_quality = st.tabs(
    ["📊 Ringkasan", "🌱 Produktivitas", "♻️ Perkembangan", "🔎 Banding Wilayah", "🧾 Data & Kualitas"]
)

with tab_ringkas:
    st.markdown('<div class="section-title">Sorotan data tahun analisis</div>', unsafe_allow_html=True)
    if year == 2025 and not region_view.empty:
        top_prod = region_view.sort_values("produksi_ton", ascending=False).iloc[0]
        top_area = region_view.sort_values("luas_panen_ha", ascending=False).iloc[0]
        positive_yield = region_view.loc[region_view["luas_panen_ha"] > 0]
        top_yield = positive_yield.sort_values("produktivitas_ton_ha", ascending=False).iloc[0] if not positive_yield.empty else None
        top3_share = region_view.nlargest(3, "produksi_ton")["produksi_ton"].sum() / max(region_view["produksi_ton"].sum(), 1) * 100
        insight = (
            f"Pada 2025, produsen terbesar dalam cakupan filter adalah <b>{top_prod['nama_wilayah']}</b> "
            f"({id_number(top_prod['produksi_ton'])} ton), sedangkan luas panen terbesar berada di "
            f"<b>{top_area['nama_wilayah']}</b> ({id_number(top_area['luas_panen_ha'])} ha). "
        )
        if top_yield is not None:
            insight += f"Produktivitas tertinggi yang dihitung dari produksi ÷ luas panen adalah <b>{top_yield['nama_wilayah']}</b> ({id_number(top_yield['produktivitas_ton_ha'])} ton/ha). "
        insight += f"Tiga produsen teratas menyumbang <b>{id_number(top3_share,1)}%</b> produksi wilayah yang sedang ditampilkan."
        st.markdown(f'<div class="insight">{insight}</div>', unsafe_allow_html=True)

        col_a, col_b = st.columns([1.35, 1])
        with col_a:
            st.markdown('<div class="section-title">10 produsen terbesar 2025</div>', unsafe_allow_html=True)
            top10 = region_view.nlargest(10, "produksi_ton").sort_values("produksi_ton", ascending=True)
            fig = px.bar(top10, x="produksi_ton", y="nama_wilayah", orientation="h", text="produksi_ton",
                         labels={"produksi_ton": "Produksi (ton)", "nama_wilayah": "Kabupaten/Kota"},
                         color="produksi_ton", color_continuous_scale=["#f3d79e", "#d77e25", "#91441d"])
            fig.update_traces(texttemplate="%{x:,.0f}", textposition="outside", cliponaxis=False)
            fig.update_layout(height=470, margin=dict(l=5,r=50,t=12,b=10), coloraxis_showscale=False, plot_bgcolor="white", paper_bgcolor="white")
            st.plotly_chart(fig, use_container_width=True)
        with col_b:
            st.markdown('<div class="section-title">Komposisi produksi 2025</div>', unsafe_allow_html=True)
            pie_df = region_view.nlargest(5, "produksi_ton")[["nama_wilayah", "produksi_ton"]].copy()
            others = region_view["produksi_ton"].sum() - pie_df["produksi_ton"].sum()
            if others > 0:
                pie_df.loc[len(pie_df)] = ["Wilayah lainnya", others]
            fig = px.pie(pie_df, names="nama_wilayah", values="produksi_ton", hole=.56,
                         color_discrete_sequence=["#246e53", "#8caf7e", "#d98226", "#b94f32", "#d5b66b", "#d9dfd7"])
            fig.update_traces(textposition="inside", textinfo="percent")
            fig.update_layout(height=470, margin=dict(l=5,r=5,t=12,b=5), legend_title_text="", paper_bgcolor="white")
            st.plotly_chart(fig, use_container_width=True)

        col_c, col_d = st.columns([1, 1])
        with col_c:
            st.markdown('<div class="section-title">Sebaran luas panen</div>', unsafe_allow_html=True)
            fig = px.treemap(region_view, path=["jenis_wilayah", "nama_wilayah"], values="luas_panen_ha",
                             color="produktivitas_ton_ha", color_continuous_scale="YlOrBr",
                             hover_data={"produksi_ton": ":,.2f", "luas_panen_ha": ":,.2f", "produktivitas_ton_ha": ":,.2f"})
            fig.update_layout(height=420, margin=dict(l=4,r=4,t=5,b=5), paper_bgcolor="white")
            st.plotly_chart(fig, use_container_width=True)
        with col_d:
            st.markdown('<div class="section-title">Produksi dan luas panen provinsi 2023–2025</div>', unsafe_allow_html=True)
            fig = go.Figure()
            fig.add_trace(go.Bar(x=df_province["tahun"], y=df_province["produksi_ton"], name="Produksi (ton)", marker_color="#246e53"))
            fig.add_trace(go.Scatter(x=df_province["tahun"], y=df_province["luas_panen_ha"], name="Luas panen (ha)", mode="lines+markers", yaxis="y2", line=dict(color="#d98226", width=3)))
            fig.update_layout(height=420, yaxis_title="Produksi (ton)", yaxis2=dict(title="Luas panen (ha)", overlaying="y", side="right"),
                              legend=dict(orientation="h", y=-.2), margin=dict(l=5,r=5,t=12,b=35), paper_bgcolor="white", plot_bgcolor="white")
            st.plotly_chart(fig, use_container_width=True)
    else:
        st.markdown('<div class="insight">Data rinci 33 kabupaten/kota tersedia untuk tahun 2025. Untuk 2023 dan 2024, dashboard menampilkan tren agregat provinsi yang tercatat dalam sumber tahunan.</div>', unsafe_allow_html=True)
        fig = go.Figure()
        fig.add_trace(go.Bar(x=df_province["tahun"], y=df_province["produksi_ton"], name="Produksi (ton)", marker_color="#246e53"))
        fig.add_trace(go.Scatter(x=df_province["tahun"], y=df_province["luas_panen_ha"], name="Luas panen (ha)", mode="lines+markers", yaxis="y2", line=dict(color="#d98226", width=3)))
        fig.update_layout(height=440, yaxis_title="Produksi (ton)", yaxis2=dict(title="Luas panen (ha)", overlaying="y", side="right"), legend=dict(orientation="h", y=-.2), paper_bgcolor="white", plot_bgcolor="white")
        st.plotly_chart(fig, use_container_width=True)

with tab_prod:
    st.markdown('<div class="section-title">Peringkat dan efisiensi produksi</div>', unsafe_allow_html=True)
    if year != 2025 or region_view.empty:
        st.info("Analisis produktivitas kabupaten/kota tersedia untuk tahun 2025. Pilih tahun 2025 untuk melihat peringkat wilayah.")
    else:
        ranked = region_view.sort_values("produktivitas_ton_ha", ascending=False)
        c1, c2 = st.columns([1.05, 1])
        with c1:
            fig = px.bar(ranked, x="produktivitas_ton_ha", y="nama_wilayah", orientation="h",
                         labels={"produktivitas_ton_ha": "Produktivitas (ton/ha)", "nama_wilayah": "Kabupaten/Kota"},
                         color="produktivitas_ton_ha", color_continuous_scale="YlGn")
            fig.update_layout(height=700, yaxis={"categoryorder":"total ascending"}, coloraxis_showscale=False, margin=dict(l=5,r=10,t=15,b=10), paper_bgcolor="white", plot_bgcolor="white")
            st.plotly_chart(fig, use_container_width=True)
        with c2:
            fig = px.scatter(region_view, x="luas_panen_ha", y="produksi_ton", size="produksi_ton", color="produktivitas_ton_ha",
                             hover_name="nama_wilayah", hover_data={"produktivitas_ton_ha": ":.2f"},
                             labels={"luas_panen_ha":"Luas panen (ha)","produksi_ton":"Produksi (ton)","produktivitas_ton_ha":"Produktivitas (ton/ha)"},
                             color_continuous_scale="YlOrBr", size_max=48)
            fig.update_layout(height=700, margin=dict(l=5,r=5,t=15,b=10), paper_bgcolor="white", plot_bgcolor="white")
            st.plotly_chart(fig, use_container_width=True)
        st.dataframe(ranked[["peringkat_produksi","nama_wilayah","produksi_ton","luas_panen_ha","produktivitas_ton_ha","pangsa_produksi_persen"]].rename(columns={
            "peringkat_produksi":"Peringkat produksi","nama_wilayah":"Kabupaten/Kota","produksi_ton":"Produksi (ton)","luas_panen_ha":"Luas panen (ha)","produktivitas_ton_ha":"Produktivitas (ton/ha)","pangsa_produksi_persen":"Pangsa produksi (%)"}), use_container_width=True, hide_index=True)

with tab_trend:
    st.markdown('<div class="section-title">Perkembangan cabai merah tingkat provinsi</div>', unsafe_allow_html=True)
    trend = df_province.sort_values("tahun").copy()
    c1, c2 = st.columns(2)
    with c1:
        fig = px.line(trend, x="tahun", y="produksi_ton", markers=True, text="produksi_ton",
                      labels={"tahun":"Tahun","produksi_ton":"Produksi (ton)"}, color_discrete_sequence=["#246e53"])
        fig.update_traces(line_width=4, texttemplate="%{y:,.0f}", textposition="top center")
        fig.update_layout(height=390, paper_bgcolor="white", plot_bgcolor="white", margin=dict(l=5,r=5,t=18,b=5))
        st.plotly_chart(fig, use_container_width=True)
    with c2:
        fig = px.line(trend, x="tahun", y="luas_panen_ha", markers=True, text="luas_panen_ha",
                      labels={"tahun":"Tahun","luas_panen_ha":"Luas panen (ha)"}, color_discrete_sequence=["#d98226"])
        fig.update_traces(line_width=4, texttemplate="%{y:,.0f}", textposition="top center")
        fig.update_layout(height=390, paper_bgcolor="white", plot_bgcolor="white", margin=dict(l=5,r=5,t=18,b=5))
        st.plotly_chart(fig, use_container_width=True)
    trend["pertumbuhan_produksi_persen"] = trend["produksi_ton"].pct_change() * 100
    trend["pertumbuhan_luas_persen"] = trend["luas_panen_ha"].pct_change() * 100
    trend["produktivitas_ton_ha"] = trend["produksi_ton"] / trend["luas_panen_ha"]
    st.dataframe(trend.rename(columns={"tahun":"Tahun","produksi_ton":"Produksi (ton)","luas_panen_ha":"Luas panen (ha)","produktivitas_ton_ha":"Produktivitas (ton/ha)","pertumbuhan_produksi_persen":"Pertumbuhan produksi (%)","pertumbuhan_luas_persen":"Pertumbuhan luas panen (%)"})[["Tahun","Produksi (ton)","Luas panen (ha)","Produktivitas (ton/ha)","Pertumbuhan produksi (%)","Pertumbuhan luas panen (%)"]], use_container_width=True, hide_index=True)
    st.caption("Pertumbuhan dihitung terhadap tahun sebelumnya. Catatan klasifikasi: seri tahunan 2023–2025 pada Tabel 5.1.41 berlabel Cabai Besar; nilai 2025 sama dengan total Cabai Merah pada tabel rincian kabupaten/kota, sedangkan label historis 2023–2024 mengikuti penamaan sumber.")

with tab_compare:
    st.markdown('<div class="section-title">Perbandingan antar kabupaten/kota</div>', unsafe_allow_html=True)
    if year != 2025 or region_year.empty:
        st.info("Perbandingan antar kabupaten/kota hanya dapat dihitung untuk data rinci tahun 2025.")
    else:
        if selected_regions:
            compare = region_year.loc[region_year["nama_wilayah"].isin(selected_regions)].copy()
        else:
            compare = region_year.copy()
        if compare.empty:
            st.warning("Tidak ada wilayah yang cocok dengan filter.")
        else:
            compare = compare.sort_values("produksi_ton", ascending=False)
            fig = px.bar(compare, x="nama_wilayah", y="produksi_ton", color="jenis_wilayah", text="produksi_ton",
                         labels={"nama_wilayah":"Kabupaten/Kota","produksi_ton":"Produksi (ton)","jenis_wilayah":"Jenis wilayah"},
                         color_discrete_map={"kabupaten":"#246e53","kota":"#d98226"})
            fig.update_traces(texttemplate="%{y:,.0f}", textposition="outside", cliponaxis=False)
            fig.update_layout(height=480, xaxis_tickangle=-45, margin=dict(l=5,r=25,t=15,b=100), paper_bgcolor="white", plot_bgcolor="white")
            st.plotly_chart(fig, use_container_width=True)
            compare_cols = st.columns(2)
            with compare_cols[0]:
                fig = px.bar(compare.sort_values("luas_panen_ha", ascending=False), x="nama_wilayah", y="luas_panen_ha",
                             labels={"nama_wilayah":"Kabupaten/Kota","luas_panen_ha":"Luas panen (ha)"}, color="luas_panen_ha", color_continuous_scale="Greens")
                fig.update_layout(height=400, xaxis_tickangle=-45, coloraxis_showscale=False, paper_bgcolor="white", plot_bgcolor="white", margin=dict(l=5,r=5,t=10,b=95))
                st.plotly_chart(fig, use_container_width=True)
            with compare_cols[1]:
                fig = px.bar(compare.sort_values("produktivitas_ton_ha", ascending=False), x="nama_wilayah", y="produktivitas_ton_ha",
                             labels={"nama_wilayah":"Kabupaten/Kota","produktivitas_ton_ha":"Produktivitas (ton/ha)"}, color="produktivitas_ton_ha", color_continuous_scale="YlOrBr")
                fig.update_layout(height=400, xaxis_tickangle=-45, coloraxis_showscale=False, paper_bgcolor="white", plot_bgcolor="white", margin=dict(l=5,r=5,t=10,b=95))
                st.plotly_chart(fig, use_container_width=True)

with tab_quality:
    st.markdown('<div class="section-title">Pemeriksaan data dan sumber</div>', unsafe_allow_html=True)
    if year == 2025 and not region_year.empty:
        row_count = len(region_year)
        complete_prod = int(region_year["produksi_ton"].notna().sum())
        complete_area = int(region_year["luas_panen_ha"].notna().sum())
        duplicate_count = int(region_year.duplicated(["kode_wilayah","tahun","komoditas"]).sum())
        detail_total = float(region_year["produksi_ton"].sum())
        official_total = float(df_province.loc[df_province["tahun"]==2025,"produksi_ton"].iloc[0])
        delta = detail_total - official_total
        q1,q2,q3,q4 = st.columns(4)
        q1.metric("Baris data wilayah", row_count)
        q2.metric("Produksi terisi", f"{complete_prod}/{row_count}")
        q3.metric("Luas panen terisi", f"{complete_area}/{row_count}")
        q4.metric("Duplikasi kunci", duplicate_count)
        st.write(f"**Selisih penjumlahan produksi rincian dengan total resmi provinsi:** {id_number(delta,2)} ton.")
        st.caption("Selisih 0,04 ton muncul dari penjumlahan angka rincian dua desimal; nilai total resmi provinsi tetap dipertahankan di tabel agregat, tidak dipaksakan agar sama dengan jumlah rinci.")
        st.dataframe(region_year.sort_values("produksi_ton",ascending=False), use_container_width=True, hide_index=True)
    else:
        st.info("Pemeriksaan kelengkapan per kabupaten/kota tersedia untuk tahun 2025. Untuk 2023–2024 tabel yang tersedia dalam warehouse adalah agregat provinsi.")
        st.dataframe(df_province, use_container_width=True, hide_index=True)
    st.markdown("**Daftar sumber data**")
    if not df_sources.empty:
        for _, src in df_sources.iterrows():
            with st.expander(str(src.get("nama_sumber", src.get("sumber_id", "Sumber data")))):
                st.write(src.get("keterangan", ""))
                if pd.notna(src.get("url")):
                    st.markdown(f"[Buka sumber]({src['url']})")

st.markdown("---")
st.caption("SIM Cabai Merah Sumatera Utara | Data utama 2025 dan tren agregat 2023–2025. Produktivitas wilayah dihitung dari produksi ÷ luas panen; 1 ton/ha = 10 kuintal/ha.")
