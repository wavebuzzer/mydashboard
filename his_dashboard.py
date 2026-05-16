"""
Sample Health Information System (HIS) Dashboard
Run with:
    pip install streamlit pandas plotly
    streamlit run his_dashboard.py
"""

import streamlit as st
import pandas as pd
import plotly.express as px
from datetime import date

st.set_page_config(
    page_title="Sample HIS Dashboard",
    page_icon="🏥",
    layout="wide"
)

# -----------------------------
# Sample Data
# -----------------------------
patient_data = pd.DataFrame({
    "Department": ["Emergency", "OPD", "Ward", "Laboratory", "Pharmacy", "Operating Room"],
    "Patients": [42, 86, 35, 64, 78, 12]
})

admissions_data = pd.DataFrame({
    "Date": pd.date_range(start="2026-05-10", periods=7),
    "Admissions": [18, 22, 17, 25, 30, 28, 24],
    "Discharges": [14, 20, 19, 21, 26, 25, 22]
})

inventory_data = pd.DataFrame({
    "Item": [
        "Surgical Gloves", "IV Cannula", "Normal Saline", "LASIK Blade",
        "Eye Drops", "Sterile Gauze", "Syringe", "Antibiotic Vial"
    ],
    "Category": [
        "Supplies", "Supplies", "Medication", "LASIK Consumable",
        "Medication", "Supplies", "Supplies", "Medication"
    ],
    "Current Stock": [320, 45, 70, 8, 22, 180, 95, 16],
    "Minimum Stock": [100, 50, 60, 10, 25, 100, 80, 20],
    "Expiration Status": [
        "Safe", "Safe", "Near Expiry", "Safe",
        "Near Expiry", "Safe", "Safe", "Critical"
    ]
})

incident_data = pd.DataFrame({
    "Incident Type": ["Medication Error", "Fall", "Near Miss", "Delayed Treatment", "Equipment Issue"],
    "Count": [3, 2, 7, 4, 3]
})

procedure_data = pd.DataFrame({
    "Procedure": ["LASIK", "Minor Surgery", "Wound Suturing", "ECG", "X-Ray", "Laboratory Test"],
    "Completed": [12, 8, 18, 35, 26, 64]
})

# -----------------------------
# Sidebar Filters
# -----------------------------
st.sidebar.title("HIS Dashboard Filters")
selected_date = st.sidebar.date_input("Report Date", value=date.today())

department_filter = st.sidebar.multiselect(
    "Select Department",
    options=patient_data["Department"].unique(),
    default=patient_data["Department"].unique()
)

filtered_patient_data = patient_data[
    patient_data["Department"].isin(department_filter)
]

# -----------------------------
# Header
# -----------------------------
st.title("🏥 Sample Health Information System Dashboard")
st.caption(f"Operational overview for {selected_date}")

# -----------------------------
# KPI Cards
# -----------------------------
total_patients = filtered_patient_data["Patients"].sum()
total_admissions = admissions_data["Admissions"].iloc[-1]
total_discharges = admissions_data["Discharges"].iloc[-1]
low_stock_items = inventory_data[
    inventory_data["Current Stock"] < inventory_data["Minimum Stock"]
].shape[0]

col1, col2, col3, col4 = st.columns(4)

col1.metric("Total Patients Today", total_patients, "+8%")
col2.metric("Admissions Today", total_admissions, "+4")
col3.metric("Discharges Today", total_discharges, "+2")
col4.metric("Low Stock Alerts", low_stock_items, "-1")

st.divider()

# -----------------------------
# Main Dashboard Charts
# -----------------------------
left_col, right_col = st.columns(2)

with left_col:
    st.subheader("Patient Volume by Department")
    fig_patient = px.bar(
        filtered_patient_data,
        x="Department",
        y="Patients",
        text="Patients",
        title="Daily Patient Distribution"
    )
    fig_patient.update_traces(textposition="outside")
    st.plotly_chart(fig_patient, use_container_width=True)

with right_col:
    st.subheader("Admissions vs Discharges")
    fig_admissions = px.line(
        admissions_data,
        x="Date",
        y=["Admissions", "Discharges"],
        markers=True,
        title="7-Day Admission and Discharge Trend"
    )
    st.plotly_chart(fig_admissions, use_container_width=True)

left_col2, right_col2 = st.columns(2)

with left_col2:
    st.subheader("Procedure Completion")
    fig_procedure = px.pie(
        procedure_data,
        names="Procedure",
        values="Completed",
        title="Completed Procedures by Type"
    )
    st.plotly_chart(fig_procedure, use_container_width=True)

with right_col2:
    st.subheader("Sentinel / Safety Incident Monitoring")
    fig_incident = px.bar(
        incident_data,
        x="Incident Type",
        y="Count",
        text="Count",
        title="Reported Incidents"
    )
    fig_incident.update_traces(textposition="outside")
    st.plotly_chart(fig_incident, use_container_width=True)

st.divider()

# -----------------------------
# Inventory Monitoring
# -----------------------------
st.subheader("Inventory Monitoring and Alerts")

inventory_data["Stock Status"] = inventory_data.apply(
    lambda row: "LOW STOCK" if row["Current Stock"] < row["Minimum Stock"] else "Adequate",
    axis=1
)

def highlight_alerts(row):
    if row["Stock Status"] == "LOW STOCK":
        return ["background-color: #ffcccc"] * len(row)
    if row["Expiration Status"] in ["Near Expiry", "Critical"]:
        return ["background-color: #fff2cc"] * len(row)
    return [""] * len(row)

st.dataframe(
    inventory_data.style.apply(highlight_alerts, axis=1),
    use_container_width=True
)

# -----------------------------
# Management Insights
# -----------------------------
st.subheader("Management Insights")

alert_items = inventory_data[
    (inventory_data["Stock Status"] == "LOW STOCK") |
    (inventory_data["Expiration Status"].isin(["Near Expiry", "Critical"]))
]

if not alert_items.empty:
    st.warning("Some inventory items require action. Review low-stock and near-expiry items.")
    st.table(alert_items[["Item", "Category", "Current Stock", "Minimum Stock", "Expiration Status", "Stock Status"]])
else:
    st.success("All monitored inventory items are within safe stock and expiration levels.")

st.info(
    "This sample HIS dashboard may be expanded to include patient registration, billing, "
    "electronic medical records, laboratory results, pharmacy dispensing, procurement, "
    "and quality improvement indicators."
)
