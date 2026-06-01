from reportlab.lib.pagesizes import letter, A4
from reportlab.lib import colors
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import inch
from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Paragraph, Spacer, PageBreak
from reportlab.platypus import Image as RLImage
from io import BytesIO
from datetime import datetime


def generate_purchase_bill_pdf(bill, items, bill_details):
    """Generate PDF for Purchase Bill"""
    
    buffer = BytesIO()
    doc = SimpleDocTemplate(buffer, pagesize=A4, topMargin=0.5*inch, bottomMargin=0.5*inch)
    
    elements = []
    styles = getSampleStyleSheet()
    
    # Custom styles
    title_style = ParagraphStyle(
        'CustomTitle',
        parent=styles['Heading1'],
        fontSize=24,
        textColor=colors.HexColor('#2c3e50'),
        spaceAfter=6,
        alignment=1
    )
    
    heading_style = ParagraphStyle(
        'CustomHeading',
        parent=styles['Heading2'],
        fontSize=12,
        textColor=colors.HexColor('#34495e'),
        spaceAfter=6
    )
    
    # Title
    elements.append(Paragraph("DJANGOIMS - PURCHASE TAX INVOICE", title_style))
    elements.append(Paragraph(f"Bill No: {bill.billno}", heading_style))
    elements.append(Spacer(1, 0.2*inch))
    
    # Company and Bill Info
    company_data = [
        ['Company Name:', 'DJANGOIMS'],
        ['GSTIN:', '123456789CASTR0'],
        ['Email:', 'djangoims@mail.com'],
    ]
    
    bill_info_data = [
        ['Bill Date:', str(bill.time.date())],
        ['Bill Status:', bill.get_status_display()],
        ['Total Amount:', f'₹{bill.get_total_price()}'],
    ]
    
    company_table = Table(company_data, colWidths=[2*inch, 2.5*inch])
    company_table.setStyle(TableStyle([
        ('FONTNAME', (0, 0), (-1, -1), 'Helvetica-Bold'),
        ('FONTSIZE', (0, 0), (-1, -1), 9),
        ('TEXTCOLOR', (0, 0), (0, -1), colors.HexColor('#2c3e50')),
        ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 8),
    ]))
    
    bill_info_table = Table(bill_info_data, colWidths=[2*inch, 2.5*inch])
    bill_info_table.setStyle(TableStyle([
        ('FONTNAME', (0, 0), (-1, -1), 'Helvetica-Bold'),
        ('FONTSIZE', (0, 0), (-1, -1), 9),
        ('TEXTCOLOR', (0, 0), (0, -1), colors.HexColor('#2c3e50')),
        ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 8),
    ]))
    
    elements.append(company_table)
    elements.append(Spacer(1, 0.2*inch))
    elements.append(bill_info_table)
    elements.append(Spacer(1, 0.3*inch))
    
    # Supplier Info
    elements.append(Paragraph("SUPPLIER INFORMATION", heading_style))
    supplier_data = [
        ['Name:', bill.supplier.name],
        ['Phone:', bill.supplier.phone],
        ['Email:', bill.supplier.email],
        ['Address:', bill.supplier.address],
        ['GSTIN:', bill.supplier.gstin],
    ]
    
    supplier_table = Table(supplier_data, colWidths=[1.5*inch, 4*inch])
    supplier_table.setStyle(TableStyle([
        ('FONTNAME', (0, 0), (0, -1), 'Helvetica-Bold'),
        ('FONTNAME', (1, 0), (1, -1), 'Helvetica'),
        ('FONTSIZE', (0, 0), (-1, -1), 9),
        ('TEXTCOLOR', (0, 0), (0, -1), colors.HexColor('#2c3e50')),
        ('VALIGN', (0, 0), (-1, -1), 'TOP'),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 6),
        ('GRID', (0, 0), (-1, -1), 1, colors.grey),
    ]))
    
    elements.append(supplier_table)
    elements.append(Spacer(1, 0.3*inch))
    
    # Items Table
    elements.append(Paragraph("PURCHASE ITEMS", heading_style))
    
    items_data = [['SL', 'Item Name', 'Quantity', 'Rate', 'Amount']]
    
    for idx, item in enumerate(items, 1):
        items_data.append([
            str(idx),
            item.stock.name,
            str(item.quantity),
            f'₹{item.perprice}',
            f'₹{item.totalprice}',
        ])
    
    items_table = Table(items_data, colWidths=[0.6*inch, 2.5*inch, 1.2*inch, 1*inch, 1.2*inch])
    items_table.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#34495e')),
        ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
        ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
        ('ALIGN', (1, 0), (1, -1), 'LEFT'),
        ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
        ('FONTSIZE', (0, 0), (-1, -1), 9),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 8),
        ('GRID', (0, 0), (-1, -1), 1, colors.grey),
        ('ROWBACKGROUNDS', (0, 1), (-1, -1), [colors.white, colors.HexColor('#ecf0f1')]),
    ]))
    
    elements.append(items_table)
    elements.append(Spacer(1, 0.2*inch))
    
    # Total Section
    total_data = [
        ['', '', '', 'Total:', f'₹{bill.get_total_price()}'],
    ]
    
    total_table = Table(total_data, colWidths=[0.6*inch, 2.5*inch, 1.2*inch, 1*inch, 1.2*inch])
    total_table.setStyle(TableStyle([
        ('FONTNAME', (0, 0), (-1, -1), 'Helvetica-Bold'),
        ('FONTSIZE', (0, 0), (-1, -1), 10),
        ('TEXTCOLOR', (3, 0), (-1, -1), colors.HexColor('#2c3e50')),
        ('BACKGROUND', (3, 0), (-1, -1), colors.HexColor('#e8f4f8')),
        ('ALIGN', (0, 0), (-1, -1), 'RIGHT'),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 8),
    ]))
    
    elements.append(total_table)
    elements.append(Spacer(1, 0.3*inch))
    
    # Tax Info
    if bill_details:
        elements.append(Paragraph("TAX INFORMATION", heading_style))
        tax_data = []
        if bill_details.cgst:
            tax_data.append(['CGST:', f'₹{bill_details.cgst}'])
        if bill_details.sgst:
            tax_data.append(['SGST:', f'₹{bill_details.sgst}'])
        if bill_details.igst:
            tax_data.append(['IGST:', f'₹{bill_details.igst}'])
        if bill_details.cess:
            tax_data.append(['CESS:', f'₹{bill_details.cess}'])
        if bill_details.tcs:
            tax_data.append(['TCS:', f'₹{bill_details.tcs}'])
        
        if tax_data:
            tax_table = Table(tax_data, colWidths=[2*inch, 2*inch])
            tax_table.setStyle(TableStyle([
                ('FONTNAME', (0, 0), (0, -1), 'Helvetica-Bold'),
                ('FONTSIZE', (0, 0), (-1, -1), 9),
                ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
                ('BOTTOMPADDING', (0, 0), (-1, -1), 6),
            ]))
            elements.append(tax_table)
    
    elements.append(Spacer(1, 0.2*inch))
    
    # Footer
    footer_text = f"Generated on {datetime.now().strftime('%d-%m-%Y %H:%M:%S')} | This is an electronically generated bill"
    elements.append(Paragraph(footer_text, styles['Normal']))
    
    doc.build(elements)
    buffer.seek(0)
    return buffer


def generate_sale_bill_pdf(bill, items, bill_details):
    """Generate PDF for Sale Bill"""
    
    buffer = BytesIO()
    doc = SimpleDocTemplate(buffer, pagesize=A4, topMargin=0.5*inch, bottomMargin=0.5*inch)
    
    elements = []
    styles = getSampleStyleSheet()
    
    # Custom styles
    title_style = ParagraphStyle(
        'CustomTitle',
        parent=styles['Heading1'],
        fontSize=24,
        textColor=colors.HexColor('#2c3e50'),
        spaceAfter=6,
        alignment=1
    )
    
    heading_style = ParagraphStyle(
        'CustomHeading',
        parent=styles['Heading2'],
        fontSize=12,
        textColor=colors.HexColor('#34495e'),
        spaceAfter=6
    )
    
    # Title
    elements.append(Paragraph("DJANGOIMS - SALE TAX INVOICE", title_style))
    elements.append(Paragraph(f"Bill No: {bill.billno}", heading_style))
    elements.append(Spacer(1, 0.2*inch))
    
    # Company and Bill Info
    company_data = [
        ['Company Name:', 'DJANGOIMS'],
        ['GSTIN:', '123456789CASTR0'],
        ['Email:', 'djangoims@mail.com'],
    ]
    
    bill_info_data = [
        ['Bill Date:', str(bill.time.date())],
        ['Bill Status:', bill.get_status_display()],
        ['Total Amount:', f'₹{bill.get_total_price()}'],
    ]
    
    company_table = Table(company_data, colWidths=[2*inch, 2.5*inch])
    company_table.setStyle(TableStyle([
        ('FONTNAME', (0, 0), (-1, -1), 'Helvetica-Bold'),
        ('FONTSIZE', (0, 0), (-1, -1), 9),
        ('TEXTCOLOR', (0, 0), (0, -1), colors.HexColor('#2c3e50')),
        ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 8),
    ]))
    
    bill_info_table = Table(bill_info_data, colWidths=[2*inch, 2.5*inch])
    bill_info_table.setStyle(TableStyle([
        ('FONTNAME', (0, 0), (-1, -1), 'Helvetica-Bold'),
        ('FONTSIZE', (0, 0), (-1, -1), 9),
        ('TEXTCOLOR', (0, 0), (0, -1), colors.HexColor('#2c3e50')),
        ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 8),
    ]))
    
    elements.append(company_table)
    elements.append(Spacer(1, 0.2*inch))
    elements.append(bill_info_table)
    elements.append(Spacer(1, 0.3*inch))
    
    # Customer Info
    elements.append(Paragraph("CUSTOMER INFORMATION", heading_style))
    customer_data = [
        ['Name:', bill.name],
        ['Phone:', bill.phone],
        ['Email:', bill.email],
        ['Address:', bill.address],
        ['GSTIN:', bill.gstin],
    ]
    
    customer_table = Table(customer_data, colWidths=[1.5*inch, 4*inch])
    customer_table.setStyle(TableStyle([
        ('FONTNAME', (0, 0), (0, -1), 'Helvetica-Bold'),
        ('FONTNAME', (1, 0), (1, -1), 'Helvetica'),
        ('FONTSIZE', (0, 0), (-1, -1), 9),
        ('TEXTCOLOR', (0, 0), (0, -1), colors.HexColor('#2c3e50')),
        ('VALIGN', (0, 0), (-1, -1), 'TOP'),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 6),
        ('GRID', (0, 0), (-1, -1), 1, colors.grey),
    ]))
    
    elements.append(customer_table)
    elements.append(Spacer(1, 0.3*inch))
    
    # Items Table
    elements.append(Paragraph("SALE ITEMS", heading_style))
    
    items_data = [['SL', 'Item Name', 'Quantity', 'Rate', 'Amount']]
    
    for idx, item in enumerate(items, 1):
        items_data.append([
            str(idx),
            item.stock.name,
            str(item.quantity),
            f'₹{item.perprice}',
            f'₹{item.totalprice}',
        ])
    
    items_table = Table(items_data, colWidths=[0.6*inch, 2.5*inch, 1.2*inch, 1*inch, 1.2*inch])
    items_table.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#27ae60')),
        ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
        ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
        ('ALIGN', (1, 0), (1, -1), 'LEFT'),
        ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
        ('FONTSIZE', (0, 0), (-1, -1), 9),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 8),
        ('GRID', (0, 0), (-1, -1), 1, colors.grey),
        ('ROWBACKGROUNDS', (0, 1), (-1, -1), [colors.white, colors.HexColor('#ecf0f1')]),
    ]))
    
    elements.append(items_table)
    elements.append(Spacer(1, 0.2*inch))
    
    # Total Section
    total_data = [
        ['', '', '', 'Total:', f'₹{bill.get_total_price()}'],
    ]
    
    total_table = Table(total_data, colWidths=[0.6*inch, 2.5*inch, 1.2*inch, 1*inch, 1.2*inch])
    total_table.setStyle(TableStyle([
        ('FONTNAME', (0, 0), (-1, -1), 'Helvetica-Bold'),
        ('FONTSIZE', (0, 0), (-1, -1), 10),
        ('TEXTCOLOR', (3, 0), (-1, -1), colors.HexColor('#2c3e50')),
        ('BACKGROUND', (3, 0), (-1, -1), colors.HexColor('#d5f4e6')),
        ('ALIGN', (0, 0), (-1, -1), 'RIGHT'),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 8),
    ]))
    
    elements.append(total_table)
    elements.append(Spacer(1, 0.3*inch))
    
    # Tax Info
    if bill_details:
        elements.append(Paragraph("TAX INFORMATION", heading_style))
        tax_data = []
        if bill_details.cgst:
            tax_data.append(['CGST:', f'₹{bill_details.cgst}'])
        if bill_details.sgst:
            tax_data.append(['SGST:', f'₹{bill_details.sgst}'])
        if bill_details.igst:
            tax_data.append(['IGST:', f'₹{bill_details.igst}'])
        if bill_details.cess:
            tax_data.append(['CESS:', f'₹{bill_details.cess}'])
        if bill_details.tcs:
            tax_data.append(['TCS:', f'₹{bill_details.tcs}'])
        
        if tax_data:
            tax_table = Table(tax_data, colWidths=[2*inch, 2*inch])
            tax_table.setStyle(TableStyle([
                ('FONTNAME', (0, 0), (0, -1), 'Helvetica-Bold'),
                ('FONTSIZE', (0, 0), (-1, -1), 9),
                ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
                ('BOTTOMPADDING', (0, 0), (-1, -1), 6),
            ]))
            elements.append(tax_table)
    
    elements.append(Spacer(1, 0.2*inch))
    
    # Footer
    footer_text = f"Generated on {datetime.now().strftime('%d-%m-%Y %H:%M:%S')} | This is an electronically generated bill"
    elements.append(Paragraph(footer_text, styles['Normal']))
    
    doc.build(elements)
    buffer.seek(0)
    return buffer
