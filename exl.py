import streamlit as st
import pandas as pd
import re

st.title("🩺 Patient Search App")

EXCEL_FILE = r"C:\Users\HP\PycharmProjects\PythonProject3\EXCEL\clean_patients_combined.xlsx"

def normalize_text(x):
    return re.sub(r"[^a-z0-9]", "", str(x).lower())

@st.cache_data
def load_data():
    df = pd.read_excel(EXCEL_FILE, dtype=str)

    # remove Unnamed columns
    df = df.loc[:, [c for c in df.columns if not str(c).startswith("Unnamed")]]

    # clean values
    df = df.applymap(lambda x: x.strip() if isinstance(x, str) else x)

    # search column
    df["_search_"] = (
        df.fillna("")
          .astype(str)
          .agg(" ".join, axis=1)
          .apply(normalize_text)
    )

    return df

data = load_data()

st.success(f"Loaded {len(data)} patient records")

search = st.text_input("🔍 Search by Patient Name or IP Number")

if search:
    s = normalize_text(search)
    result = data[data["_search_"].str.contains(s, na=False)]

    if not result.empty:
        st.subheader(f"Found {len(result)} records")
        st.dataframe(result.drop(columns="_search_"))
    else:
        st.warning("No matching patient found")