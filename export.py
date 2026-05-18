from io import BytesIO
from reportlab.lib.pagesizes import letter
from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Paragraph, Spacer
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib import colors

def generate_assets_pdf(assets):
 
    buffer = BytesIO()
    
    doc = SimpleDocTemplate(buffer, pagesize=letter, rightMargin=36, leftMargin=36, topMargin=36, bottomMargin=36)
    story = []
    
    styles = getSampleStyleSheet()
    
    title_style = styles['Heading1']
    title_style.textColor = colors.HexColor("#1e293b")
    
    header_cell_style = ParagraphStyle(
        'HeaderCell',
        parent=styles['Normal'],
        fontName='Helvetica-Bold',
        fontSize=10,
        textColor=colors.whitesmoke
    )
    
    body_cell_style = ParagraphStyle(
        'BodyCell',
        parent=styles['Normal'],
        fontName='Helvetica',
        fontSize=9,
        leading=12 
    )
    
    story.append(Paragraph("Asset Inventory Export", title_style))
    story.append(Spacer(1, 15))
    
    table_data = [[
        Paragraph('Asset Name', header_cell_style),
        Paragraph('Serial Number', header_cell_style),
        Paragraph('Category', header_cell_style),
        Paragraph('Location', header_cell_style),
        Paragraph('Status', header_cell_style),
        Paragraph('Assigned To', header_cell_style)
    ]]
    
    for asset in assets:
        table_data.append([
            Paragraph(asset['asset_name'] or 'Unknown', body_cell_style),
            Paragraph(str(asset['serial_number'] or '---'), body_cell_style),
            Paragraph(asset['category_name'] or 'Uncategorized', body_cell_style),
            Paragraph(asset['location_name'] or '---', body_cell_style),
            Paragraph(asset['status_label'] or 'Unknown', body_cell_style),
            Paragraph(asset['username'] or 'None', body_cell_style)
        ])
    
    asset_table = Table(table_data, colWidths=[120, 80, 85, 90, 85, 80])
    asset_table.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor("#0f172a")),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 6),
        ('TOPPADDING', (0, 0), (-1, -1), 6),
        ('LEFTPADDING', (0, 0), (-1, -1), 6),
        ('RIGHTPADDING', (0, 0), (-1, -1), 6),
        ('BACKGROUND', (0, 1), (-1, -1), colors.HexColor("#f8fafc")),
        ('GRID', (0, 0), (-1, -1), 0.5, colors.HexColor("#e2e8f0")),
        ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
    ]))
    
    story.append(asset_table)
    doc.build(story)
    
    buffer.seek(0)
    return buffer