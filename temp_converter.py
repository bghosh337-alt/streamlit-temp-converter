# temp_converter.py
import streamlit as st
import pandas as pd
from datetime import datetime

st.set_page_config(page_title="🌡️ Temp Converter", layout="centered")

st.title("🌡️ Temperature Converter — Celsius ↔ Fahrenheit ↔ Kelvin")
st.markdown(
    "Convert temperatures quickly. Use the number input, choose units, or upload a CSV for batch conversion."
)

# ---------- conversion functions ----------
def c_to_f(c):
    # F = C * 9/5 + 32
    return c * 9.0 / 5.0 + 32.0

def f_to_c(f):
    # C = (F - 32) * 5/9
    return (f - 32.0) * 5.0 / 9.0

def c_to_k(c):
    # K = C + 273.15
    return c + 273.15

def k_to_c(k):
    # C = K - 273.15
    return k - 273.15

# Universal converter
def convert(value, from_unit, to_unit):
    """Convert value from one unit to another. Units: 'C', 'F', 'K'."""
    if from_unit == to_unit:
        return value

    # normalize to Celsius
    if from_unit == "C":
        c = value
    elif from_unit == "F":
        c = f_to_c(value)
    elif from_unit == "K":
        c = k_to_c(value)
    else:
        raise ValueError("Unsupported unit")

    # convert Celsius to target
    if to_unit == "C":
        return c
    elif to_unit == "F":
        return c_to_f(c)
    elif to_unit == "K":
        return c_to_k(c)
    else:
        raise ValueError("Unsupported unit")

# ---------- UI ----------
with st.sidebar:
    st.header("Options")
    precision = st.number_input("Decimal places", min_value=0, max_value=6, value=2, step=1)
    show_formulas = st.checkbox("Show formulas", value=True)
    keep_history = st.checkbox("Keep conversion history", value=True)
    st.markdown("---")
    st.caption("Tip: Upload a CSV with columns `value,unit` (unit in C/F/K).")

# Single conversion
st.subheader("Single Conversion")
col1, col2, col3 = st.columns([2,1,1])
with col1:
    val = st.number_input("Value", value=25.0, format="%.6f")
with col2:
    from_unit = st.selectbox("From", ["C", "F", "K"], index=0)
with col3:
    to_unit = st.selectbox("To", ["C", "F", "K"], index=1)

if st.button("Convert"):
    try:
        result = convert(val, from_unit, to_unit)
        display_result = round(result, precision)
        st.success(f"{val} {from_unit} = {display_result} {to_unit}")

        # history
        if keep_history:
            if "history" not in st.session_state:
                st.session_state.history = []
            st.session_state.history.insert(0, {
                "time": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
                "input": val,
                "from": from_unit,
                "to": to_unit,
                "result": float(display_result)
            })
    except Exception as e:
        st.error(f"Conversion error: {e}")

# Show formulas
if show_formulas:
    st.markdown("**Formulas**")
    st.latex(r"F = C \times \frac{9}{5} + 32")
    st.latex(r"C = (F - 32) \times \frac{5}{9}")
    st.latex(r"K = C + 273.15")

st.markdown("---")

# Batch conversion
st.subheader("Batch Conversion (CSV)")
st.write("Upload a CSV with columns: `value,unit` (unit is C, F, or K). Example: `37.0,C`")
uploaded = st.file_uploader("Upload CSV", type=["csv"])
if uploaded:
    try:
        df = pd.read_csv(uploaded)
        cols = [c.strip().lower() for c in df.columns]
        df.columns = cols
        if not {"value", "unit"}.issubset(set(cols)):
            st.error("CSV must have columns named `value` and `unit` (case-insensitive).")
        else:
            df["unit"] = df["unit"].str.upper().str.strip()
            target_unit = st.selectbox("Convert all to unit:", ["C", "F", "K"], index=1)

            def safe_convert_row(r):
                try:
                    v = float(r["value"])
                    u = r["unit"]
                    if u not in {"C", "F", "K"}:
                        return None
                    return convert(v, u, target_unit)
                except:
                    return None

            df["converted"] = df.apply(safe_convert_row, axis=1)
            df["converted_rounded"] = df["converted"].round(precision)

            st.success(f"Converted to {target_unit}")
            st.dataframe(
                df[["value", "unit", "converted_rounded"]].rename(
                    columns={"converted_rounded": f"converted_{target_unit}"}
                )
            )

            csv_out = df.to_csv(index=False).encode("utf-8")
            st.download_button(
                "Download converted CSV",
                data=csv_out,
                file_name=f"converted_to_{target_unit}.csv",
                mime="text/csv"
            )
    except Exception as e:
        st.error(f"Error reading CSV: {e}")

st.markdown("---")

# History
if keep_history:
    st.subheader("Conversion History")
    history = st.session_state.get("history", [])
    if history:
        hist_df = pd.DataFrame(history)
        st.dataframe(hist_df)
        if st.button("Clear history"):
            st.session_state.history = []
            st.success("History cleared.")
    else:
        st.info("No conversions yet (history is empty).")

st.markdown("---")
st.caption("Built By Bhaskar — convert quickly between Celsius, Fahrenheit, and Kelvin.")
