"""
Enhanced PDF Export Module
Creates professional garland design reports with images and charts
"""

from reportlab.lib.pagesizes import letter, A4
from reportlab.lib import colors
from reportlab.lib.units import inch
from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Paragraph, Spacer, Image as RLImage, PageBreak
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.enums import TA_CENTER, TA_LEFT, TA_RIGHT
from reportlab.pdfgen import canvas as pdf_canvas
from reportlab.graphics.shapes import Drawing, Rect
from reportlab.graphics.charts.piecharts import Pie
from reportlab.graphics.charts.barcharts import VerticalBarChart
from PIL import Image
import io
import os
from datetime import datetime


def create_header_footer(canvas, doc):
    """
    Add header and footer to each page
    """
    canvas.saveState()
    
    # Header
    canvas.setFont('Helvetica-Bold', 16)
    canvas.setFillColor(colors.HexColor('#667eea'))
    canvas.drawString(30, letter[1] - 30, "🌸 Bloom Braid Builder")
    
    # Footer
    canvas.setFont('Helvetica', 9)
    canvas.setFillColor(colors.grey)
    canvas.drawString(30, 30, f"Generated on: {datetime.now().strftime('%B %d, %Y at %I:%M %p')}")
    canvas.drawRightString(letter[0] - 30, 30, f"Page {doc.page}")
    
    canvas.restoreState()


def create_cost_breakdown_chart(flower_count, cost_per_flower=5):
    """
    Create a pie chart for cost breakdown
    """
    drawing = Drawing(300, 200)
    
    pie = Pie()
    pie.x = 50
    pie.y = 50
    pie.width = 150
    pie.height = 150
    
    # Cost breakdown
    flower_cost = flower_count * cost_per_flower
    labor_cost = flower_count * 2  # ₹2 per flower for labor
    material_cost = 50  # Thread, pins, etc.
    
    pie.data = [flower_cost, labor_cost, material_cost]
    pie.labels = ['Flowers', 'Labor', 'Materials']
    pie.slices[0].fillColor = colors.HexColor('#667eea')
    pie.slices[1].fillColor = colors.HexColor('#764ba2')
    pie.slices[2].fillColor = colors.HexColor('#fda085')
    
    drawing.add(pie)
    
    return drawing


def export_garland_pdf(data, garland_image=None, filename="garland_plan.pdf"):
    """
    Create a comprehensive PDF report for garland design
    
    Args:
        data: Dictionary containing design data
        garland_image: PIL Image of the garland visualization
        filename: Output PDF filename
    
    Returns:
        Path to the generated PDF
    """
    
    # Create output directory if it doesn't exist
    output_dir = "/mnt/user-data/outputs"
    os.makedirs(output_dir, exist_ok=True)
    
    output_path = os.path.join(output_dir, filename)
    
    # Create PDF document
    doc = SimpleDocTemplate(
        output_path,
        pagesize=letter,
        rightMargin=50,
        leftMargin=50,
        topMargin=60,
        bottomMargin=60
    )
    
    # Container for PDF elements
    elements = []
    
    # Define styles
    styles = getSampleStyleSheet()
    
    # Custom styles
    title_style = ParagraphStyle(
        'CustomTitle',
        parent=styles['Heading1'],
        fontSize=24,
        textColor=colors.HexColor('#667eea'),
        spaceAfter=30,
        alignment=TA_CENTER,
        fontName='Helvetica-Bold'
    )
    
    heading_style = ParagraphStyle(
        'CustomHeading',
        parent=styles['Heading2'],
        fontSize=16,
        textColor=colors.HexColor('#764ba2'),
        spaceAfter=12,
        spaceBefore=12,
        fontName='Helvetica-Bold'
    )
    
    normal_style = ParagraphStyle(
        'CustomNormal',
        parent=styles['Normal'],
        fontSize=11,
        spaceAfter=8,
        leading=14
    )
    
    # ========== TITLE PAGE ==========
    elements.append(Spacer(1, 1*inch))
    elements.append(Paragraph("🌸 Garland Design Report", title_style))
    elements.append(Spacer(1, 0.3*inch))
    
    # Add date
    date_text = f"Generated on {datetime.now().strftime('%B %d, %Y')}"
    elements.append(Paragraph(date_text, ParagraphStyle('DateStyle', parent=normal_style, alignment=TA_CENTER)))
    elements.append(Spacer(1, 0.5*inch))
    
    # Add garland visualization if provided
    if garland_image is not None:
        try:
            # Save image temporarily
            img_buffer = io.BytesIO()
            garland_image.save(img_buffer, format='PNG')
            img_buffer.seek(0)
            
            # Add to PDF
            img = RLImage(img_buffer, width=5*inch, height=3*inch)
            elements.append(img)
            elements.append(Spacer(1, 0.3*inch))
        except Exception as e:
            print(f"Error adding garland image: {e}")
    
    elements.append(PageBreak())
    
    # ========== FLOWER ANALYSIS SECTION ==========
    elements.append(Paragraph("🔍 Flower Analysis", heading_style))
    elements.append(Spacer(1, 0.2*inch))
    
    analysis_data = [
        ['Parameter', 'Value'],
        ['Flower Type', data.get('Flower', 'N/A')],
        ['Confidence', data.get('Confidence', 'N/A')],
        ['Dominant Color', data.get('Color', 'N/A')],
        ['RGB Values', data.get('RGB', 'N/A')],
    ]
    
    if 'Area' in data:
        analysis_data.append(['Area', data.get('Area', 'N/A')])
    if 'Perimeter' in data:
        analysis_data.append(['Perimeter', data.get('Perimeter', 'N/A')])
    if 'Circularity' in data:
        analysis_data.append(['Circularity', str(data.get('Circularity', 'N/A'))])
    
    analysis_table = Table(analysis_data, colWidths=[2.5*inch, 3.5*inch])
    analysis_table.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#667eea')),
        ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
        ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
        ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
        ('FONTSIZE', (0, 0), (-1, 0), 12),
        ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
        ('BACKGROUND', (0, 1), (-1, -1), colors.beige),
        ('GRID', (0, 0), (-1, -1), 1, colors.grey),
        ('FONTNAME', (0, 1), (-1, -1), 'Helvetica'),
        ('FONTSIZE', (0, 1), (-1, -1), 10),
        ('ROWBACKGROUNDS', (0, 1), (-1, -1), [colors.white, colors.lightgrey]),
    ]))
    
    elements.append(analysis_table)
    elements.append(Spacer(1, 0.3*inch))
    
    # ========== GARLAND SPECIFICATIONS ==========
    elements.append(Paragraph("📏 Garland Specifications", heading_style))
    elements.append(Spacer(1, 0.2*inch))
    
    spec_data = [
        ['Specification', 'Value'],
        ['Garland Length', f"{data.get('Garland Length (cm)', 'N/A')} cm"],
        ['Garland Width', data.get('Garland Width', 'N/A')],
        ['Garland Shape', data.get('Garland Shape', 'N/A')],
        ['Flower Spacing', f"{data.get('Spacing (mm)', 'N/A')} mm"],
        ['Pattern Type', data.get('Pattern', 'N/A')],
    ]
    
    spec_table = Table(spec_data, colWidths=[2.5*inch, 3.5*inch])
    spec_table.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#764ba2')),
        ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
        ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
        ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
        ('FONTSIZE', (0, 0), (-1, 0), 12),
        ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
        ('BACKGROUND', (0, 1), (-1, -1), colors.beige),
        ('GRID', (0, 0), (-1, -1), 1, colors.grey),
        ('FONTNAME', (0, 1), (-1, -1), 'Helvetica'),
        ('FONTSIZE', (0, 1), (-1, -1), 10),
        ('ROWBACKGROUNDS', (0, 1), (-1, -1), [colors.white, colors.lightgrey]),
    ]))
    
    elements.append(spec_table)
    elements.append(Spacer(1, 0.3*inch))
    
    # ========== MATERIAL REQUIREMENTS ==========
    elements.append(Paragraph("📦 Material Requirements", heading_style))
    elements.append(Spacer(1, 0.2*inch))
    
    flower_count = data.get('Estimated Flowers', 0)
    cost_per_flower = 5
    
    material_data = [
        ['Item', 'Quantity', 'Unit Cost', 'Total'],
        ['Flowers', str(flower_count), f'₹{cost_per_flower}', data.get('Estimated Cost', 'N/A')],
        ['Thread/String', '1 roll', '₹30', '₹30'],
        ['Pins/Clips', '20 pcs', '₹1', '₹20'],
    ]
    
    # Calculate total
    try:
        total_cost = flower_count * cost_per_flower + 50
        material_data.append(['', '', 'TOTAL', f'₹{total_cost}'])
    except:
        material_data.append(['', '', 'TOTAL', 'N/A'])
    
    material_table = Table(material_data, colWidths=[2*inch, 1.5*inch, 1.5*inch, 1.5*inch])
    material_table.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#fda085')),
        ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
        ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
        ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
        ('FONTSIZE', (0, 0), (-1, 0), 11),
        ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
        ('BACKGROUND', (0, 1), (-1, -2), colors.beige),
        ('GRID', (0, 0), (-1, -1), 1, colors.grey),
        ('FONTNAME', (0, 1), (-1, -1), 'Helvetica'),
        ('FONTSIZE', (0, 1), (-1, -1), 10),
        ('ROWBACKGROUNDS', (0, 1), (-1, -2), [colors.white, colors.lightgrey]),
        ('BACKGROUND', (0, -1), (-1, -1), colors.HexColor('#667eea')),
        ('TEXTCOLOR', (0, -1), (-1, -1), colors.whitesmoke),
        ('FONTNAME', (0, -1), (-1, -1), 'Helvetica-Bold'),
    ]))
    
    elements.append(material_table)
    elements.append(Spacer(1, 0.3*inch))
    
    # ========== TIME ESTIMATE ==========
    elements.append(Paragraph("⏱️ Time Estimate", heading_style))
    elements.append(Spacer(1, 0.1*inch))
    
    time_text = f"""
    <para alignment="left">
    <b>Estimated Assembly Time:</b> {data.get('Estimated Time', 'N/A')}<br/>
    <br/>
    <b>Breakdown:</b><br/>
    • Flower preparation: ~15 minutes<br/>
    • Threading flowers: ~{data.get('Estimated Time', '30 minutes')}<br/>
    • Final adjustments: ~10 minutes<br/>
    </para>
    """
    
    elements.append(Paragraph(time_text, normal_style))
    elements.append(Spacer(1, 0.3*inch))
    
    # ========== CARE INSTRUCTIONS ==========
    elements.append(PageBreak())
    elements.append(Paragraph("💡 Care Instructions", heading_style))
    elements.append(Spacer(1, 0.1*inch))
    
    care_text = """
    <para alignment="left">
    <b>To keep your garland fresh:</b><br/>
    <br/>
    1. <b>Storage:</b> Keep in a cool, dry place away from direct sunlight<br/>
    2. <b>Hydration:</b> Lightly mist with water every 2-3 hours<br/>
    3. <b>Temperature:</b> Ideal storage temperature is 4-7°C<br/>
    4. <b>Handling:</b> Handle gently to avoid bruising petals<br/>
    5. <b>Lifespan:</b> Fresh garlands typically last 1-2 days<br/>
    <br/>
    <b>Assembly Tips:</b><br/>
    • Use fresh flowers for best results<br/>
    • Thread flowers while they're slightly damp<br/>
    • Maintain consistent spacing throughout<br/>
    • Double-check pattern before finalizing<br/>
    </para>
    """
    
    elements.append(Paragraph(care_text, normal_style))
    elements.append(Spacer(1, 0.3*inch))
    
    # ========== FOOTER NOTE ==========
    elements.append(Spacer(1, 0.5*inch))
    footer_text = """
    <para alignment="center">
    <i>This report was generated by Bloom Braid Builder - AI-Based Garland Design System</i><br/>
    <i>For questions or custom designs, please consult with our design team.</i>
    </para>
    """
    elements.append(Paragraph(footer_text, ParagraphStyle('Footer', parent=normal_style, fontSize=9, textColor=colors.grey)))
    
    # Build PDF
    try:
        doc.build(elements, onFirstPage=create_header_footer, onLaterPages=create_header_footer)
        print(f"PDF successfully created at: {output_path}")
        return output_path
    except Exception as e:
        print(f"Error building PDF: {e}")
        raise


def create_quick_pdf(data, filename="quick_garland_plan.pdf"):
    """
    Create a simplified quick PDF without images
    """
    output_dir = "/mnt/user-data/outputs"
    os.makedirs(output_dir, exist_ok=True)
    output_path = os.path.join(output_dir, filename)
    
    c = pdf_canvas.Canvas(output_path, pagesize=letter)
    width, height = letter
    
    # Title
    c.setFont("Helvetica-Bold", 20)
    c.setFillColor(colors.HexColor('#667eea'))
    c.drawCentredString(width/2, height - 50, "🌸 Garland Design Report")
    
    # Content
    y_position = height - 100
    c.setFont("Helvetica", 12)
    c.setFillColor(colors.black)
    
    for key, value in data.items():
        c.drawString(50, y_position, f"{key}: {value}")
        y_position -= 25
        
        if y_position < 50:
            c.showPage()
            y_position = height - 50
    
    c.save()
    return output_path