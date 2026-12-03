# backend/app/core/property_document_service.py
"""
Tailte Éireann (Land Registry & National Mapping Division of Ireland)
Official 3D Volumetric Property Ownership Details & Land Certificate PDF Generator.
Conforms to ISO 19152 LADM 3D Cadastre Standard.
Vertical Datum: Ordnance Datum Malin Head (OD Malin).
Strictly adheres to privacy rules: All citizen ownership records are ANONYMIZED DEMO RECORD.
"""

from datetime import datetime, timezone
from io import BytesIO
from typing import Dict, Any, Optional

from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import mm
from reportlab.platypus import Paragraph, SimpleDocTemplate, Spacer, Table, TableStyle

def build_dublin_property_document_pdf(cadastre: Dict[str, Any], unit_id: Optional[str] = None) -> tuple[bytes, str]:
    """
    Builds official Tailte Éireann 3D Volumetric Property Ownership Deed PDF.
    """
    buffer = BytesIO()
    spatial_id = cadastre.get("spatial_id", "DUB-BLD-000000")
    
    # Locate targeted unit or default to first/prominent unit
    target_unit = None
    if unit_id:
        for fl in cadastre.get("floors", []):
            for u in fl.get("units", []):
                if u.get("unit_id") == unit_id or u.get("unit_ulpin") == unit_id:
                    target_unit = u
                    break
            if target_unit:
                break
                
    if not target_unit and cadastre.get("floors"):
        fl_idx = min(3, len(cadastre["floors"]) - 1)
        units = cadastre["floors"][fl_idx].get("units", [])
        target_unit = units[0] if units else None

    if not target_unit:
        target_unit = {
            "unit_id": f"IE-D02-{spatial_id[-6:]}-A-0001-U0101",
            "unit_number": 101,
            "wing_id": "Main Wing",
            "floor_label": "Ground Floor",
            "unit_type": "Commercial Office Suite",
            "carpet_area_sqm": 84.5,
            "carpet_area_sqft": 909.5,
            "built_up_area_sqm": 96.5,
            "undivided_share_pct": 5.0,
            "uds_percentage": "5.0%",
            "elevation_bottom_od_malin": 4.5,
            "elevation_top_od_malin": 7.9,
            "owner_name": "Dublin Residential Titleholder Trustee [ANONYMIZED DEMO RECORD]",
            "ownership_type": "Registered Freehold Titleholder (Tailte Éireann Verified)",
            "property_card_no": f"FOLIO-{cadastre.get('folio_id', 'DN148920F')}-U101",
            "tax_assessment_sac": "IE-LPT-DUB-49120"
        }

    doc_no = f"TE/3D-VPID/{datetime.now(timezone.utc).year}/{spatial_id[-6:]}"
    filename = f"Tailte_Eireann_Property_Certificate_{spatial_id}_{target_unit.get('unit_number', 'unit')}.pdf"

    styles = getSampleStyleSheet()
    
    dark_navy = colors.HexColor("#0f2942")
    celtic_green = colors.HexColor("#1b6e44")
    accent_blue = colors.HexColor("#1d4ed8")
    gray_bg = colors.HexColor("#f8fafc")
    border_color = colors.HexColor("#cbd5e1")

    gov_header = ParagraphStyle(
        "GovHeader", parent=styles["Normal"],
        fontName="Helvetica-Bold", fontSize=13.5, leading=16,
        textColor=dark_navy, alignment=1
    )
    gov_sub = ParagraphStyle(
        "GovSub", parent=styles["Normal"],
        fontName="Helvetica", fontSize=9, leading=12,
        textColor=colors.HexColor("#334155"), alignment=1
    )
    doc_title = ParagraphStyle(
        "DocTitle", parent=styles["Normal"],
        fontName="Helvetica-Bold", fontSize=12, leading=15,
        textColor=celtic_green, alignment=1
    )
    body_bold = ParagraphStyle(
        "BodyBold", parent=styles["Normal"],
        fontName="Helvetica-Bold", fontSize=8.5, leading=11,
        textColor=dark_navy
    )
    body_val = ParagraphStyle(
        "BodyVal", parent=styles["Normal"],
        fontName="Helvetica", fontSize=8.5, leading=11,
        textColor=colors.HexColor("#1e293b")
    )
    small_text = ParagraphStyle(
        "SmallNote", parent=styles["Normal"],
        fontName="Helvetica", fontSize=7.5, leading=10,
        textColor=colors.HexColor("#64748b")
    )

    story = []

    # Header: Government of Ireland / Tailte Éireann
    authority_name = cadastre.get("planning_authority") or "Dublin Planning Authority"
    story.append(Paragraph("RIALTAS NA hÉIREANN • GOVERNMENT OF IRELAND", gov_header))
    story.append(Paragraph("TAILTE ÉIREANN — NATIONAL LAND REGISTRY & 3D MAPPING DIVISION", gov_header))
    story.append(Paragraph(f"In Co-operation with {authority_name} (County Dublin Cadastral Jurisdiction)", gov_sub))
    story.append(Spacer(1, 2.5 * mm))

    # Green accent bar
    story.append(Table([[""]], colWidths=[185 * mm], rowHeights=[1.2 * mm], style=TableStyle([
        ("BACKGROUND", (0, 0), (-1, -1), celtic_green),
    ])))
    story.append(Spacer(1, 2.5 * mm))

    story.append(Paragraph("OFFICIAL 3D VOLUMETRIC PROPERTY OWNERSHIP CERTIFICATE", doc_title))
    story.append(Paragraph("ISO 19152:2012 LADM COMPLIANT VERTICAL CADASTRAL RECORD", gov_sub))
    story.append(Spacer(1, 2.5 * mm))

    issued_date = datetime.now(timezone.utc).strftime("%d %B %Y, %H:%M UTC")
    meta_table = Table([
        [Paragraph(f"<b>Document No:</b> {doc_no}", body_bold),
         Paragraph(f"<b>Issued On:</b> {issued_date}", body_val),
         Paragraph(f"<b>Standard:</b> ISO 19152 LADM (3D Cadastre)", body_bold)]
    ], colWidths=[65 * mm, 60 * mm, 60 * mm], style=TableStyle([
        ("BACKGROUND", (0, 0), (-1, -1), gray_bg),
        ("BOX", (0, 0), (-1, -1), 0.5, border_color),
        ("TOPPADDING", (0, 0), (-1, -1), 4),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 4),
        ("LEFTPADDING", (0, 0), (-1, -1), 6),
        ("RIGHTPADDING", (0, 0), (-1, -1), 6),
    ]))
    story.append(meta_table)
    story.append(Spacer(1, 3.5 * mm))

    # Helper function for sections
    def add_section(sec_title: str, rows: list):
        sec_story = [
            Paragraph(f"<b>{sec_title}</b>", body_bold),
            Spacer(1, 1.2 * mm)
        ]
        t = Table(rows, colWidths=[42 * mm, 50 * mm, 42 * mm, 51 * mm], style=TableStyle([
            ("BOX", (0, 0), (-1, -1), 0.5, border_color),
            ("INNERGRID", (0, 0), (-1, -1), 0.3, border_color),
            ("TOPPADDING", (0, 0), (-1, -1), 2.8),
            ("BOTTOMPADDING", (0, 0), (-1, -1), 2.8),
            ("LEFTPADDING", (0, 0), (-1, -1), 5),
            ("RIGHTPADDING", (0, 0), (-1, -1), 5),
        ]))
        sec_story.append(t)
        sec_story.append(Spacer(1, 3.5 * mm))
        return sec_story

    # 1. PROPERTY / BUILDING DETAILS
    story.extend(add_section("1. REGISTERED PROPERTY & BUILDING PARTICULARS", [
        [Paragraph("Building Name:", body_bold), Paragraph(cadastre.get("name", "Dublin Urban Structure"), body_val),
         Paragraph("Land Registry Folio:", body_bold), Paragraph(cadastre.get("folio_id", "DN148920F"), body_val)],
        [Paragraph("Location / Street:", body_bold), Paragraph(cadastre.get("street", "Metropolitan Dublin"), body_val),
         Paragraph("Eircode Routing:", body_bold), Paragraph(cadastre.get("eircode", "D02 X000"), body_val)],
        [Paragraph("Cadastral Division:", body_bold), Paragraph(cadastre.get("cadastral_division", "Dublin City CBD"), body_val),
         Paragraph("Base Parcel VPID:", body_bold), Paragraph(cadastre.get("land_vpid", "IE-D02-0000"), body_val)],
        [Paragraph("Building Footprint:", body_bold), Paragraph(f"{cadastre.get('floor_area_sqm', 350.0)} m²", body_val),
         Paragraph("Total Levels (Storeys):", body_bold), Paragraph(f"{cadastre.get('floors_count', 5)} Levels", body_val)],
    ]))

    # 2. 3D VOLUMETRIC UNIT DETAILS
    fl_label = target_unit.get("floor_label", "Selected Level")
    elev_bot = target_unit.get("elevation_bottom_od_malin", 4.5)
    elev_top = target_unit.get("elevation_top_od_malin", 7.9)
    story.extend(add_section("2. 3D VOLUMETRIC UNIT & VERTICAL STRATA BOUNDS", [
        [Paragraph("Unit Designation:", body_bold), Paragraph(f"Unit {target_unit.get('unit_number')}, {target_unit.get('wing_id')}", body_val),
         Paragraph("Vertical 3D-VPID:", body_bold), Paragraph(f"<b>{target_unit.get('unit_id')}</b>", body_bold)],
        [Paragraph("Floor / Vertical Strata:", body_bold), Paragraph(fl_label, body_val),
         Paragraph("Unit Typology:", body_bold), Paragraph(target_unit.get("unit_type", "Commercial"), body_val)],
        [Paragraph("Net Internal Area (Carpet):", body_bold), Paragraph(f"{target_unit.get('carpet_area_sqm')} m² ({target_unit.get('carpet_area_sqft')} sq.ft)", body_val),
         Paragraph("Gross Built-up Area:", body_bold), Paragraph(f"{target_unit.get('built_up_area_sqm')} m²", body_val)],
        [Paragraph("Volumetric Lower Bound:", body_bold), Paragraph(f"{elev_bot} m (OD Malin)", body_val),
         Paragraph("Volumetric Upper Bound:", body_bold), Paragraph(f"{elev_top} m (OD Malin)", body_val)],
        [Paragraph("Undivided Land Share:", body_bold), Paragraph(str(target_unit.get("uds_percentage", "5.0%")), body_val),
         Paragraph("Vertical Datum:", body_bold), Paragraph("Ordnance Datum Malin Head", body_val)],
    ]))

    # 3. OWNER & TITLE REGISTRATION DETAILS
    story.extend(add_section("3. TITLE REGISTRATION & STATUTORY CHARGES", [
        [Paragraph("Registered Titleholder:", body_bold), Paragraph(target_unit.get("owner_name", "ANONYMIZED DEMO RECORD"), body_val),
         Paragraph("Title Tenancy Type:", body_bold), Paragraph(target_unit.get("ownership_type", "Registered Freehold Titleholder"), body_val)],
        [Paragraph("Property Registry Card:", body_bold), Paragraph(target_unit.get("property_card_no", "FOLIO-DN148920F-U101"), body_val),
         Paragraph("Local Property Tax (LPT):", body_bold), Paragraph(target_unit.get("tax_assessment_sac", "IE-LPT-DUB-10001"), body_val)],
        [Paragraph("Privacy Classification:", body_bold), Paragraph("<b>ANONYMIZED DEMO RECORD</b>", body_bold),
         Paragraph("Registration Authority:", body_bold), Paragraph("Tailte Éireann Land Registry", body_val)],
    ]))

    # 4. STATUTORY SUMMARY
    summary_data = [
        [Paragraph("Base Parcel Folio:", body_bold), Paragraph(cadastre.get("folio_id", "DN148920F"), body_val),
         Paragraph("Vertical Unit VPID:", body_bold), Paragraph(target_unit.get("unit_id"), body_val)],
        [Paragraph("3D Topology Status:", body_bold), Paragraph("<font color='#059669'><b>VALID (ISO 19152 Compliant)</b></font>", body_bold),
         Paragraph("Planning Status:", body_bold), Paragraph("Approved / Permitted Development", body_val)],
    ]
    story.extend(add_section("4. CADASTRAL VALIDATION SUMMARY", summary_data))

    story.append(Paragraph(
        "<b>STATUTORY NOTICE & PRIVACY ASSURANCE:</b> This digitally issued 3D Volumetric Property Ownership Certificate is generated under the National 3D Cadastral Digital Twin Programme in compliance with ISO 19152:2012 Land Administration Domain Model (LADM). All private citizen records are strictly anonymized for public demonstration. Boundary elevations are referenced to Ordnance Datum Malin Head.",
        small_text
    ))

    doc = SimpleDocTemplate(
        buffer, pagesize=A4,
        rightMargin=12 * mm, leftMargin=12 * mm,
        topMargin=8 * mm, bottomMargin=8 * mm,
        title="Tailte Éireann 3D Volumetric Cadastral Certificate"
    )
    doc.build(story)
    return buffer.getvalue(), filename
