import streamlit as st
import pandas as pd
import io
import time

# =======================
# 🎨 PAGE CONFIG + CSS
# =======================
st.set_page_config(page_title="Duplicate Detector", layout="wide")

st.markdown("""
    <style>
        .main {
            background: #f0f4f8;
        }
        .upload-box, .result-card, .stats-card {
            background: white;
            padding: 25px;
            border-radius: 12px;
            box-shadow: 0px 4px 12px rgba(0,0,0,0.08);
        }
        .success-box {
            background: #e7f9f0;
            padding: 20px;
            border-radius: 10px;
            color: #0b7c40;
            font-size: 18px;
            border-left: 5px solid #16c172;
        }
        .warn-box {
            background: #fff5e6;
            padding: 20px;
            border-radius: 10px;
            color: #b56203;
            font-size: 18px;
            border-left: 5px solid #ff9d00;
        }
        .stat-number {
            font-size: 28px;
            font-weight: bold;
            color: #2c3e50;
        }
        .stat-label {
            font-size: 16px;
            color: #5a6b7b;
        }
    </style>
""", unsafe_allow_html=True)

# =======================
# HEADER
# =======================
st.markdown("<h1 style='text-align:center;'>🔍 Duplicate Detector for Excel & CSV</h1>", unsafe_allow_html=True)
st.markdown("<p style='text-align:center; font-size:18px;'>Upload multiple files to find duplicate rows across them.</p>", unsafe_allow_html=True)
st.write("")

# =======================
# FILE UPLOAD BOX
# =======================
st.markdown("<div class='upload-box'>", unsafe_allow_html=True)
uploaded_files = st.file_uploader(
    "📂 Upload your files (CSV / XLS / XLSX)", 
    type=["csv", "xlsx", "xls"],
    accept_multiple_files=True
)
st.markdown("</div>", unsafe_allow_html=True)


def read_file(file):
    if file.name.endswith(".csv"):
        return pd.read_csv(file)
    else:
        return pd.read_excel(file)

# =======================
# PROCESSING LOGIC
# =======================
if uploaded_files:

    with st.spinner("📁 Reading files..."):
        time.sleep(1)

    dfs = []

    for file in uploaded_files:
        try:
            df = read_file(file)
            df["__source_file__"] = file.name
            dfs.append(df)
        except Exception as e:
            st.error(f"❌ Cannot read {file.name}: {e}")

    if dfs:

        # Progress animation
        with st.spinner("🔄 Detecting duplicates..."):
            time.sleep(1.5)

        combined = pd.concat(dfs, ignore_index=True)
        cols = [c for c in combined.columns if c != "__source_file__"]

        combined["is_duplicate"] = combined.duplicated(subset=cols, keep=False)
        duplicates = combined[combined["is_duplicate"]]

        # =======================
        # 📊 SUMMARY STATISTICS
        # =======================
        st.markdown("<div class='stats-card'>", unsafe_allow_html=True)
        st.subheader("📊 Summary Statistics")

        total_rows = len(combined)
        duplicate_rows = len(duplicates)
        unique_rows = total_rows - duplicate_rows

        # Count duplicates per file
        dup_per_file = duplicates["__source_file__"].value_counts()

        col1, col2, col3 = st.columns(3)

        with col1:
            st.markdown(f"<div class='stat-number'>{total_rows}</div>", unsafe_allow_html=True)
            st.markdown("<div class='stat-label'>Total Rows</div>", unsafe_allow_html=True)

        with col2:
            st.markdown(f"<div class='stat-number'>{unique_rows}</div>", unsafe_allow_html=True)
            st.markdown("<div class='stat-label'>Unique Rows</div>", unsafe_allow_html=True)

        with col3:
            st.markdown(f"<div class='stat-number'>{duplicate_rows}</div>", unsafe_allow_html=True)
            st.markdown("<div class='stat-label'>Duplicate Rows</div>", unsafe_allow_html=True)

        st.write("")
        st.write("### 🔢 Duplicate Count per File:")
        st.dataframe(dup_per_file.to_frame("Duplicate Count"), use_container_width=True)

        st.markdown("</div>", unsafe_allow_html=True)

        # =======================
        # 🔁 DUPLICATE DETAILS
        # =======================
        st.markdown("<div class='result-card'>", unsafe_allow_html=True)
        st.subheader("🔁 Duplicate Detection Result")

        if duplicates.empty:
            st.markdown("""
                <div class='success-box'>
                    🎉 <b>No duplicate entries found!</b>  
                    All rows across all uploaded files are unique.
                </div>
            """, unsafe_allow_html=True)

        else:
            st.markdown(f"""
                <div class='warn-box'>
                    ⚠ <b>{len(duplicates)} duplicate rows found!</b>
                </div>
            """, unsafe_allow_html=True)

            st.write("")
            st.dataframe(duplicates, use_container_width=True)

            # Prepare report
            output = io.BytesIO()
            with pd.ExcelWriter(output, engine="xlsxwriter") as writer:
                duplicates.to_excel(writer, index=False, sheet_name="Duplicates")
                combined.to_excel(writer, index=False, sheet_name="All_Data")

            st.download_button(
                "📥 Download Duplicate Report (Excel)",
                data=output.getvalue(),
                file_name="duplicate_report.xlsx",
                mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
            )

        st.markdown("</div>", unsafe_allow_html=True)
