import streamlit as st
import pandas as pd
from datetime import date
from io import BytesIO

st.set_page_config(page_title="Meaza Exports Documents", layout="wide")

st.title("Meaza exports")
st.caption("developed by Semir Finance Solutions")

st.header("Commercial Invoice and Packing List Generator")

document_type = st.selectbox("Choose document type", ["Commercial Invoice", "Packing List"])

invoice_number = st.text_input("Invoice / Packing List Number", "ME-2026-001")
document_date = st.date_input("Date", date.today())

st.subheader("Buyer")
buyer_name = st.text_input("Buyer Name", "Buyer Company Name")
buyer_address = st.text_area("Buyer Address", "Rotterdam, Netherlands")

st.subheader("Items")

items = st.data_editor(
    pd.DataFrame({
        "Description": ["Coffee beans", "Sesame seeds", "Spices"],
        "Quantity": [10, 5, 8],
        "Unit": ["Carton", "Bag", "Bag"],
        "Unit Price": [50.00, 80.00, 25.00],
        "Net Weight KG": [100.0, 250.0, 40.0],
        "Gross Weight KG": [110.0, 260.0, 45.0],
    }),
    num_rows="dynamic",
    use_container_width=True
)

items["Total"] = items["Quantity"] * items["Unit Price"]

st.subheader("Preview")

if document_type == "Commercial Invoice":
    st.dataframe(items, use_container_width=True)
    st.success(f"Grand Total: EUR {items['Total'].sum():,.2f}")
else:
    st.dataframe(items[["Description", "Quantity", "Unit", "Net Weight KG", "Gross Weight KG"]], use_container_width=True)
    st.success(f"Total Gross Weight: {items['Gross Weight KG'].sum():,.2f} KG")

st.divider()

st.subheader("Generate Documents")

from reportlab.lib.pagesizes import A4
from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Paragraph, Spacer
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.lib import colors

def make_pdf(title, items_df):
    buffer = BytesIO()
    doc = SimpleDocTemplate(buffer, pagesize=A4)
    styles = getSampleStyleSheet()
    story = []

    story.append(Paragraph("Meaza exports", styles["Title"]))
    story.append(Paragraph("developed by Semir Finance Solutions", styles["Normal"]))
    story.append(Spacer(1, 20))
    story.append(Paragraph(title, styles["Heading1"]))
    story.append(Paragraph(f"Document No: {invoice_number}", styles["Normal"]))
    story.append(Paragraph(f"Date: {document_date}", styles["Normal"]))
    story.append(Paragraph(f"Buyer: {buyer_name}", styles["Normal"]))
    story.append(Paragraph(f"Buyer Address: {buyer_address}", styles["Normal"]))
    story.append(Spacer(1, 20))

    data = [items_df.columns.tolist()] + items_df.astype(str).values.tolist()

    table = Table(data)
    table.setStyle(TableStyle([
        ("GRID", (0, 0), (-1, -1), 0.5, colors.grey),
        ("BACKGROUND", (0, 0), (-1, 0), colors.lightgrey),
        ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
        ("FONTSIZE", (0, 0), (-1, -1), 8),
    ]))

    story.append(table)

    if title == "Commercial Invoice":
        story.append(Spacer(1, 20))
        story.append(Paragraph(f"Grand Total: EUR {items_df['Total'].sum():,.2f}", styles["Heading2"]))

    doc.build(story)
    buffer.seek(0)
    return buffer

invoice_pdf = make_pdf("Commercial Invoice", items)
packing_pdf = make_pdf(
    "Packing List",
    items[["Description", "Quantity", "Unit", "Net Weight KG", "Gross Weight KG"]]
)

col1, col2 = st.columns(2)

with col1:
    st.download_button(
        label="📄 Generate Commercial Invoice PDF",
        data=invoice_pdf,
        file_name="Commercial_Invoice.pdf",
        mime="application/pdf"
    )

with col2:
    st.download_button(
        label="📦 Generate Packing List PDF",
        data=packing_pdf,
        file_name="Packing_List.pdf",
        mime="application/pdf"
    )