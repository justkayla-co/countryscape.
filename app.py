
import streamlit as st
import pandas as pd
import requests
import plotly.express as px
from datetime import datetime

# ==========================================
# 1. PAGE CONFIGURATION
# ==========================================

st.set_page_config(
    page_title="COUNTRYSCAPE",
    page_icon="🌍",
    layout="wide",
    initial_sidebar_state="expanded"
)

BASE_URL = "https://api.worldbank.org/v2"


# ==========================================
# 2. DESIGN
# ==========================================

st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=DM+Sans:wght@400;500;600;700;800&display=swap');

html, body, [class*="css"] {
    font-family: 'DM Sans', sans-serif;
}

.stApp {
    background: #F6F8FB;
}

[data-testid="stSidebar"] {
    background: #EAF0F5;
}

[data-testid="stSidebar"] label,
[data-testid="stSidebar"] p,
[data-testid="stSidebar"] span {
    color: #102A43;
}

/* Dropdown */
[data-baseweb="select"] > div {
    background-color: #FFFFFF !important;
    border-color: #D5DEE8 !important;
}

[data-baseweb="select"] * {
    color: #102A43 !important;
}

[data-baseweb="popover"],
[data-baseweb="popover"] ul,
[data-baseweb="popover"] li,
[data-baseweb="popover"] [role="option"] {
    background-color: #FFFFFF !important;
    color: #102A43 !important;
}

[data-baseweb="popover"] [role="option"]:hover {
    background-color: #EAF3F3 !important;
}

/* Header */
.hero {
    background: linear-gradient(120deg, #102A43, #176B70);
    padding: 36px;
    border-radius: 18px;
    color: white;
    margin-bottom: 28px;
}

.hero h1 {
    color: white;
    font-size: 38px;
    font-weight: 800;
    letter-spacing: -1.5px;
}

.hero p {
    color: #E0ECEE;
    font-size: 16px;
}

/* Section labels */
.eyebrow {
    color: #176B70;
    font-size: 12px;
    font-weight: 800;
    letter-spacing: 2px;
}

/* Metrics */
div[data-testid="stMetric"] {
    background: white;
    border: 1px solid #E1E8EF;
    padding: 20px;
    border-radius: 14px;
}

/* Expander */
div[data-testid="stExpander"] {
    background: white;
    border-radius: 12px;
}

hr {
    border-color: #E1E8EF;
}

.footer {
    text-align: center;
    color: #8292A3;
    font-size: 12px;
    padding: 30px 0;
}
</style>
""", unsafe_allow_html=True)


# ==========================================
# 3. LANGUAGE
# ==========================================

language = st.sidebar.selectbox(
    "Language / Bahasa",
    ["English", "Bahasa Indonesia"]
)

EN = language == "English"

if EN:
    T = {
        "tagline": "Your world. Your data. Your discovery.",
        "intro": "Explore countries through reliable public statistics.",
        "explore": "EXPLORE",
        "country": "Country",
        "category": "Category",
        "population": "Population",
        "economy": "Economy",
        "education": "Education",
        "technology": "Technology",
        "environment": "Environment",
        "health": "Health",
        "latest": "Latest reported value",
        "year": "Observation year",
        "records": "Available observations",
        "coverage": "Data coverage",
        "trend": "Historical trend",
        "about": "About this indicator",
        "insights": "Data Insights",
        "table": "View the underlying data",
        "download": "Download data (CSV)",
        "no_data": "No observations are currently available for this selection.",
        "api_error": "The data service could not be reached. Please try again later.",
        "source": "Source",
        "data_note": "The latest year shown is the latest observation available from the source, not necessarily the current year.",
        "missing_note": "Missing observations are not estimated or filled in.",
        "footer": "COUNTRYSCAPE | Understand the world through data.",
        "generated": "This summary is generated from the available observations. It updates when the selected data changes.",
        "page_time": "Page opened at",
        "loading": "Loading data...",
        "no_insight": "There is not enough data to generate a meaningful summary.",
        "first": "First available observation",
        "previous": "Previous observation",
        "change": "Change from previous observation",
        "up": "increased",
        "down": "decreased",
        "same": "remained unchanged",
        "source_note": "Data provided by the World Bank."
    }

else:
    T = {
        "tagline": "Duniamu. Datamu. Penemuanmu.",
        "intro": "Jelajahi berbagai negara melalui statistik publik yang tepercaya.",
        "explore": "JELAJAHI",
        "country": "Negara",
        "category": "Kategori",
        "population": "Populasi",
        "economy": "Ekonomi",
        "education": "Pendidikan",
        "technology": "Teknologi",
        "environment": "Lingkungan",
        "health": "Kesehatan",
        "latest": "Nilai terbaru yang dilaporkan",
        "year": "Tahun pengamatan",
        "records": "Jumlah pengamatan tersedia",
        "coverage": "Rentang data",
        "trend": "Tren dari waktu ke waktu",
        "about": "Tentang indikator ini",
        "insights": "Analisis Data",
        "table": "Lihat data lengkap",
        "download": "Unduh data (CSV)",
        "no_data": "Belum ada pengamatan yang tersedia untuk pilihan ini.",
        "api_error": "Layanan data tidak dapat dihubungi. Silakan coba lagi nanti.",
        "source": "Sumber",
        "data_note": "Tahun terbaru yang ditampilkan adalah pengamatan terakhir yang tersedia dari sumber, belum tentu tahun ini.",
        "missing_note": "Data yang kosong tidak diperkirakan atau diisi dengan angka buatan.",
        "footer": "COUNTRYSCAPE | Pahami dunia melalui data.",
        "generated": "Ringkasan ini dibuat dari data yang tersedia dan akan berubah ketika pilihan data berubah.",
        "page_time": "Halaman dibuka pada",
        "loading": "Sedang mengambil data...",
        "no_insight": "Data belum cukup untuk menghasilkan ringkasan yang bermakna.",
        "first": "Pengamatan pertama yang tersedia",
        "previous": "Pengamatan sebelumnya",
        "change": "Perubahan dari pengamatan sebelumnya",
        "up": "meningkat",
        "down": "menurun",
        "same": "tidak berubah",
        "source_note": "Data disediakan oleh World Bank."
    }


# ==========================================
# 4. INDICATOR INFORMATION
# ==========================================

INDICATORS = {
    "population": {
        "code": "SP.POP.TOTL",
        "name_en": "Population, total",
        "name_id": "Jumlah penduduk",
        "unit_en": "people",
        "unit_id": "jiwa",
        "format": "integer",
        "description_en": (
            "The estimated number of people living in a country "
            "during a given year. It helps show population size "
            "and long-term demographic change."
        ),
        "description_id": (
            "Perkiraan jumlah penduduk yang tinggal di suatu negara "
            "pada tahun tertentu. Data ini membantu melihat ukuran "
            "populasi dan perubahannya dari waktu ke waktu."
        )
    },

    "economy": {
        "code": "NY.GDP.PCAP.CD",
        "name_en": "GDP per capita (current US$)",
        "name_id": "PDB per kapita (US$ saat ini)",
        "unit_en": "current US dollars per person",
        "unit_id": "dolar AS saat ini per orang",
        "format": "currency",
        "description_en": (
            "GDP per capita divides a country's total economic "
            "output by its population. Values use current US dollars "
            "and are not adjusted for inflation. It is not the same "
            "as the average salary or income of each person."
        ),
        "description_id": (
            "PDB per kapita diperoleh dengan membagi total nilai "
            "produksi ekonomi suatu negara dengan jumlah penduduknya. "
            "Angka menggunakan dolar AS saat ini dan belum disesuaikan "
            "dengan inflasi. Angka ini bukan rata-rata gaji penduduk."
        )
    },

    "education": {
        "code": "SE.SEC.ENRR",
        "name_en": "School enrollment, secondary (% gross)",
        "name_id": "Partisipasi sekolah menengah (% bruto)",
        "unit_en": "percent",
        "unit_id": "persen",
        "format": "percent",
        "description_en": (
            "The gross enrollment ratio compares total secondary "
            "school enrollment with the population of the official "
            "secondary-school age group. It can exceed 100% because "
            "students outside the official age range may also enroll."
        ),
        "description_id": (
            "Angka partisipasi kasar membandingkan jumlah seluruh "
            "siswa sekolah menengah dengan jumlah penduduk pada "
            "kelompok usia resmi sekolah menengah. Nilainya dapat "
            "melebihi 100% karena siswa di luar kelompok usia tersebut "
            "juga dapat bersekolah."
        )
    },

    "technology": {
        "code": "IT.NET.USER.ZS",
        "name_en": "Individuals using the Internet (% of population)",
        "name_id": "Pengguna internet (% populasi)",
        "unit_en": "percent",
        "unit_id": "persen",
        "format": "percent",
        "description_en": (
            "The estimated share of the population using the Internet. "
            "It provides an indication of access to digital services "
            "and online information."
        ),
        "description_id": (
            "Perkiraan persentase penduduk yang menggunakan internet. "
            "Indikator ini memberikan gambaran mengenai penggunaan "
            "layanan digital dan akses informasi daring."
        )
    },

    "environment": {
        "code": "EG.FEC.RNEW.ZS",
        "name_en": "Renewable energy consumption (% of total)",
        "name_id": "Konsumsi energi terbarukan (% total)",
        "unit_en": "percent",
        "unit_id": "persen",
        "format": "percent",
        "description_en": (
            "The share of total final energy consumption supplied "
            "by renewable sources. It helps track the role of "
            "renewable energy in a country's energy use."
        ),
        "description_id": (
            "Persentase konsumsi energi final yang berasal dari "
            "sumber energi terbarukan. Data ini membantu melihat "
            "peran energi terbarukan dalam penggunaan energi negara."
        )
    },

    "health": {
        "code": "SP.DYN.LE00.IN",
        "name_en": "Life expectancy at birth, total",
        "name_id": "Angka harapan hidup saat lahir",
        "unit_en": "years",
        "unit_id": "tahun",
        "format": "decimal",
        "description_en": (
            "The average number of years a newborn would be expected "
            "to live if current age-specific mortality patterns "
            "remained the same."
        ),
        "description_id": (
            "Perkiraan rata-rata lama hidup seorang bayi yang baru "
            "lahir jika pola angka kematian menurut kelompok usia "
            "pada periode tersebut tetap sama."
        )
    }
}

CATEGORY_ORDER = [
    "population",
    "economy",
    "education",
    "technology",
    "environment",
    "health"
]

CATEGORY_LABELS = {
    "population": T["population"],
    "economy": T["economy"],
    "education": T["education"],
    "technology": T["technology"],
    "environment": T["environment"],
    "health": T["health"]
}


# ==========================================
# 5. WORLD BANK API
# ==========================================

@st.cache_data(ttl=3600, show_spinner=False)
def get_countries():

    response = requests.get(
        f"{BASE_URL}/country",
        params={
            "format": "json",
            "per_page": 400
        },
        timeout=25
    )

    response.raise_for_status()
    result = response.json()

    if not isinstance(result, list) or len(result) < 2:
        return {}

    if not result[1]:
        return {}

    valid_countries = [
        country for country in result[1]
        if country.get("region", {}).get("id") != "NA"
    ]

    return {
        country["name"]: country["id"]
        for country in sorted(
            valid_countries,
            key=lambda item: item["name"]
        )
    }


@st.cache_data(ttl=3600, show_spinner=False)
def get_indicator_data(country_code, indicator_code):

    url = (
        f"{BASE_URL}/country/{country_code}/"
        f"indicator/{indicator_code}"
    )

    response = requests.get(
        url,
        params={
            "format": "json",
            "per_page": 20000
        },
        timeout=30
    )

    response.raise_for_status()
    result = response.json()

    if not isinstance(result, list) or len(result) < 2:
        return pd.DataFrame(columns=["Year", "Value"])

    rows = result[1]

    if not rows:
        return pd.DataFrame(columns=["Year", "Value"])

    df = pd.DataFrame(rows)

    if not {"date", "value"}.issubset(df.columns):
        return pd.DataFrame(columns=["Year", "Value"])

    df["Year"] = pd.to_numeric(
        df["date"],
        errors="coerce"
    )

    df["Value"] = pd.to_numeric(
        df["value"],
        errors="coerce"
    )

    # Keep actual observations only.
    df = df[["Year", "Value"]].dropna()

    if df.empty:
        return pd.DataFrame(columns=["Year", "Value"])

    df["Year"] = df["Year"].astype(int)

    return (
        df.sort_values("Year")
        .drop_duplicates(subset=["Year"], keep="last")
        .reset_index(drop=True)
    )


# ==========================================
# 6. NUMBER FORMATTING
# ==========================================

def format_value(value, format_type):

    if format_type == "currency":
        return f"${value:,.2f}"

    if format_type == "percent":
        return f"{value:,.2f}%"

    if format_type == "decimal":
        return f"{value:,.2f}"

    return f"{value:,.0f}"


def format_number(value):

    return f"{value:,.2f}".rstrip("0").rstrip(".")


# ==========================================
# 7. AUTOMATIC DATA INSIGHTS
# ==========================================

def generate_data_summary(
    df,
    country_name,
    indicator_name,
    unit,
    language="English"
):

    if df is None or df.empty:
        return T["no_insight"]

    data = (
        df[["Year", "Value"]]
        .dropna()
        .sort_values("Year")
        .reset_index(drop=True)
    )

    if data.empty:
        return T["no_insight"]

    latest = data.iloc[-1]
    first = data.iloc[0]

    latest_value = float(latest["Value"])
    latest_year = int(latest["Year"])

    first_value = float(first["Value"])
    first_year = int(first["Year"])

    if latest_value > first_value:
        trend = T["up"]
    elif latest_value < first_value:
        trend = T["down"]
    else:
        trend = T["same"]

    if EN:
        summary = (
            f"The latest available {indicator_name} data for "
            f"{country_name} is from {latest_year}, with a value "
            f"of {format_number(latest_value)} {unit}. "
        )

        summary += (
            f"Compared with the first available observation in "
            f"{first_year}, the overall figure has {trend}."
        )

    else:
        summary = (
            f"Data terbaru {indicator_name} untuk {country_name} "
            f"tersedia pada tahun {latest_year}, dengan nilai "
            f"{format_number(latest_value)} {unit}. "
        )

        summary += (
            f"Dibandingkan dengan pengamatan pertama pada "
            f"{first_year}, angkanya {trend}."
        )

    # Compare with previous available observation
    if len(data) >= 2:

        previous = data.iloc[-2]

        previous_value = float(previous["Value"])
        previous_year = int(previous["Year"])

        change = latest_value - previous_value

        if previous_value != 0:
            percentage = (
                change / abs(previous_value)
            ) * 100
        else:
            percentage = None

        if EN:
            summary += (
                f" From {previous_year} to {latest_year}, "
                f"the value changed by {format_number(change)} {unit}."
            )
        else:
            summary += (
                f" Dari {previous_year} hingga {latest_year}, "
                f"nilainya berubah sebesar {format_number(change)} {unit}."
            )

        if percentage is not None:
            if EN:
                summary += (
                    f" This represents a change of "
                    f"{percentage:+.2f}%."
                )
            else:
                summary += (
                    f" Perubahan tersebut setara dengan "
                    f"{percentage:+.2f}%."
                )

    return summary


# ==========================================
# 8. SIDEBAR
# ==========================================

st.sidebar.markdown("""
<div style="font-size:25px;font-weight:800;color:#102A43;">
    🌍 COUNTRYSCAPE
</div>
<div style="font-size:13px;color:#526579;margin-top:5px;">
    Understand the world through data.
</div>
""", unsafe_allow_html=True)

st.sidebar.divider()

st.sidebar.markdown(f"**{T['explore']}**")


# ==========================================
# 9. MAIN APPLICATION
# ==========================================

try:

    countries = get_countries()

    if not countries:
        st.error(T["api_error"])
        st.stop()

    country_names = list(countries.keys())

    default_index = (
        country_names.index("Indonesia")
        if "Indonesia" in country_names
        else 0
    )

    selected_country = st.sidebar.selectbox(
        T["country"],
        country_names,
        index=default_index
    )

    selected_category = st.sidebar.selectbox(
        T["category"],
        CATEGORY_ORDER,
        format_func=lambda key: CATEGORY_LABELS[key]
    )

    indicator = INDICATORS[selected_category]

    country_code = countries[selected_country]

    st.sidebar.divider()
    st.sidebar.caption(T["source"] + ": World Bank")

    # ======================================
    # HEADER
    # ======================================

    st.markdown(f"""
    <div class="hero">
        <h1>🌍 COUNTRYSCAPE</h1>
        <p>{T['tagline']}</p>
        <p>{T['intro']}</p>
    </div>
    """, unsafe_allow_html=True)

    st.markdown(
        '<p class="eyebrow">COUNTRY PROFILE</p>',
        unsafe_allow_html=True
    )

    st.title(selected_country)

    st.caption(f"Country code: {country_code}")

    st.divider()

    # ======================================
    # INDICATOR INFORMATION
    # ======================================

    indicator_name = (
        indicator["name_en"]
        if EN
        else indicator["name_id"]
    )

    indicator_unit = (
        indicator["unit_en"]
        if EN
        else indicator["unit_id"]
    )

    indicator_description = (
        indicator["description_en"]
        if EN
        else indicator["description_id"]
    )

    st.subheader(
        f"📊 {CATEGORY_LABELS[selected_category]}"
    )

    st.markdown(f"**{indicator_name}**")

    st.info(indicator_description)

    # ======================================
    # FETCH DATA
    # ======================================

    with st.spinner(T["loading"]):

        df = get_indicator_data(
            country_code,
            indicator["code"]
        )

    # ======================================
    # DATA DISPLAY
    # ======================================

    if df.empty:

        st.warning(T["no_data"])

    else:

        latest = df.iloc[-1]

        latest_value = float(latest["Value"])
        latest_year = int(latest["Year"])

        first_year = int(df["Year"].min())
        last_year = int(df["Year"].max())

        formatted_value = format_value(
            latest_value,
            indicator["format"]
        )

        # ----------------------------------
        # OVERVIEW METRICS
        # ----------------------------------

        st.subheader("At a glance" if EN else "Sekilas Data")

        col1, col2, col3 = st.columns(3)

        with col1:
            st.metric(
                T["latest"],
                formatted_value
            )

        with col2:
            st.metric(
                T["year"],
                str(latest_year)
            )

        with col3:
            st.metric(
                T["records"],
                str(len(df))
            )

        st.caption(
            f"{T['coverage']}: {first_year}–{last_year}"
        )

        st.caption(T["data_note"])

        st.divider()

        # ----------------------------------
        # HISTORICAL CHART
        # ----------------------------------

        st.subheader(f"📈 {T['trend']}")

        fig = px.line(
            df,
            x="Year",
            y="Value",
            markers=True,
            template="plotly_white"
        )

        fig.update_traces(
            line=dict(
                color="#176B70",
                width=3
            ),
            marker=dict(size=6),
            hovertemplate=(
                "Year: %{x}<br>"
                "Value: %{y:,.3f}"
                "<extra></extra>"
            )
        )

        fig.update_layout(
            height=430,
            xaxis_title="Year",
            yaxis_title=indicator_unit,
            hovermode="x unified",
            margin=dict(
                l=20,
                r=20,
                t=30,
                b=20
            ),
            plot_bgcolor="white",
            paper_bgcolor="white"
        )

        st.plotly_chart(
            fig,
            use_container_width=True
        )

        # ----------------------------------
        # AUTOMATIC DATA INSIGHTS
        # ----------------------------------

        st.divider()

        st.subheader(f"💡 {T['insights']}")

        summary = generate_data_summary(
            df=df,
            country_name=selected_country,
            indicator_name=indicator_name,
            unit=indicator_unit,
            language=language
        )

        st.markdown(summary)

        st.caption(T["generated"])

        # ----------------------------------
        # DATA TABLE
        # ----------------------------------

        with st.expander(T["table"]):

            st.dataframe(
                df,
                use_container_width=True,
                hide_index=True
            )

            st.caption(T["missing_note"])

        # ----------------------------------
        # CLEAN CSV DOWNLOAD
        # ----------------------------------

        csv_data = df[["Year", "Value"]].copy()

        csv_data["Year"] = csv_data["Year"].astype(int)

        csv_data["Value"] = pd.to_numeric(
            csv_data["Value"],
            errors="coerce"
        )

        csv_data = (
            csv_data
            .dropna()
            .sort_values("Year")
            .reset_index(drop=True)
        )

        csv = csv_data.to_csv(
            index=False
        ).encode("utf-8-sig")

        st.download_button(
            label=f"⬇️ {T['download']}",
            data=csv,
            file_name=(
                f"{country_code}_"
                f"{selected_category}.csv"
            ),
            mime="text/csv"
        )

    # ======================================
    # SOURCE INFORMATION
    # ======================================

    st.divider()

    st.subheader("Data source")

    st.markdown(
        f"""
        **World Bank – World Development Indicators**

        - Country: {selected_country}
        - Indicator: {indicator_name}
        - Indicator code: `{indicator['code']}`
        - Source: [World Bank Open Data](https://data.worldbank.org/)
        - [View indicator documentation](https://data.worldbank.org/indicator/{indicator['code']})
        """
    )

    st.caption(
        f"{T['page_time']}: "
        f"{datetime.now().astimezone().strftime('%d %b %Y, %H:%M %Z')}"
    )

    st.caption(
        "Data is cached for up to one hour. "
        "Publication schedules and revisions depend on the source."
    )

except requests.RequestException:

    st.error(T["api_error"])

except (ValueError, KeyError, TypeError) as error:

    st.error(
        "The returned data could not be processed. "
        "Please try again later."
    )

    st.exception(error)


# ==========================================
# 10. FOOTER
# ==========================================

st.markdown(f"""
<div class="footer">
    {T['footer']}
    <br><br>
    Built around public data and open information.
</div>
""", unsafe_allow_html=True)
