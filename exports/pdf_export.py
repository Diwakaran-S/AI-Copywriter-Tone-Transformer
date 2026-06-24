import os
import json
from datetime import datetime
from typing import Dict, Any, List
from reportlab.lib.pagesizes import letter
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, KeepTogether
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib import colors
from reportlab.pdfgen import canvas

class NumberedCanvas(canvas.Canvas):
    """
    A canvas that enables multi-pass drawing of page numbers 
    to dynamically display 'Page X of Y' in the footer.
    """
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self._saved_page_states = []

    def showPage(self):
        self._saved_page_states.append(dict(self.__dict__))
        self._startPage()

    def save(self):
        num_pages = len(self._saved_page_states)
        for state in self._saved_page_states:
            self.__dict__.update(state)
            self.draw_page_decorations(num_pages)
            super().showPage()
        super().save()

    def draw_page_decorations(self, page_count):
        self.saveState()
        self.setFont("Helvetica-Bold", 8)
        self.setFillColor(colors.HexColor("#4F46E5")) # Primary color accent
        
        # Header
        self.drawString(54, 755, "AI MARKETING COPYWRITER & TONE TRANSFORMER")
        self.setFont("Helvetica", 8)
        self.setFillColor(colors.HexColor("#6B7280")) # Muted text
        self.drawRightString(558, 755, "NVIDIA NIM Powered Copywriting Suite")
        
        # Header Line
        self.setStrokeColor(colors.HexColor("#E5E7EB"))
        self.setLineWidth(0.75)
        self.line(54, 747, 558, 747)
        
        # Footer Line
        self.line(54, 52, 558, 52)
        
        # Footer
        self.drawString(54, 40, "Confidential - Content Marketing Portfolio")
        page_text = f"Page {self._pageNumber} of {page_count}"
        self.drawRightString(558, 40, page_text)
        
        self.restoreState()

def create_pdf_file(data: Dict[str, Any], filepath: str) -> None:
    """
    Generate a professional PDF representing the generated copywriting assets.
    """
    # Create the document template
    # Letter size: 612 x 792 points. Margins: 0.75 in (54 pt)
    doc = SimpleDocTemplate(
        filepath,
        pagesize=letter,
        leftMargin=54,
        rightMargin=54,
        topMargin=72,
        bottomMargin=72
    )
    
    styles = getSampleStyleSheet()
    
    # Custom styling
    title_style = ParagraphStyle(
        'DocTitle',
        parent=styles['Normal'],
        fontName='Helvetica-Bold',
        fontSize=20,
        leading=24,
        textColor=colors.HexColor('#4F46E5'),
        spaceAfter=6
    )
    
    subtitle_style = ParagraphStyle(
        'DocSubTitle',
        parent=styles['Normal'],
        fontName='Helvetica-Oblique',
        fontSize=11,
        leading=14,
        textColor=colors.HexColor('#6B7280'),
        spaceAfter=15
    )
    
    h1_style = ParagraphStyle(
        'SecHeading',
        parent=styles['Normal'],
        fontName='Helvetica-Bold',
        fontSize=13,
        leading=16,
        textColor=colors.HexColor('#1E1B4B'), # Navy
        spaceBefore=14,
        spaceAfter=6,
        keepWithNext=True
    )
    
    h2_style = ParagraphStyle(
        'SubSecHeading',
        parent=styles['Normal'],
        fontName='Helvetica-Bold',
        fontSize=11,
        leading=14,
        textColor=colors.HexColor('#4F46E5'),
        spaceBefore=10,
        spaceAfter=4,
        keepWithNext=True
    )
    
    body_style = ParagraphStyle(
        'CopyBody',
        parent=styles['Normal'],
        fontName='Helvetica',
        fontSize=10,
        leading=14,
        textColor=colors.HexColor('#374151'),
        spaceAfter=8
    )
    
    meta_label_style = ParagraphStyle(
        'MetaLabel',
        parent=styles['Normal'],
        fontName='Helvetica-Bold',
        fontSize=9,
        leading=12,
        textColor=colors.HexColor('#111827')
    )
    
    meta_val_style = ParagraphStyle(
        'MetaVal',
        parent=styles['Normal'],
        fontName='Helvetica',
        fontSize=9,
        leading=12,
        textColor=colors.HexColor('#4B5563')
    )
    
    bullet_style = ParagraphStyle(
        'BulletItem',
        parent=styles['Normal'],
        fontName='Helvetica',
        fontSize=10,
        leading=13,
        textColor=colors.HexColor('#374151'),
        leftIndent=15,
        firstLineIndent=-10,
        spaceAfter=4
    )
    
    story = []
    
    # 1. Page Title
    story.append(Paragraph("Copywriting Portfolio Report", title_style))
    story.append(Paragraph(f"Product Campaign: {data.get('product_name', 'Unnamed Campaign')}", subtitle_style))
    
    # 2. Metadata Table
    meta_table_data = [
        [Paragraph("Product Name", meta_label_style), Paragraph(data.get("product_name", "N/A"), meta_val_style)],
        [Paragraph("Target Platform", meta_label_style), Paragraph(data.get("platform", "N/A"), meta_val_style)],
        [Paragraph("Writing Tone", meta_label_style), Paragraph(data.get("tone", "N/A"), meta_val_style)],
        [Paragraph("AI Model", meta_label_style), Paragraph(data.get("model_used", "N/A"), meta_val_style)],
        [Paragraph("Generated On", meta_label_style), Paragraph(datetime.now().strftime("%Y-%m-%d %H:%M:%S"), meta_val_style)]
    ]
    
    # Width of page printable area = 612 - 108 = 504 points
    meta_table = Table(meta_table_data, colWidths=[150, 354])
    meta_table.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (0, -1), colors.HexColor('#F3F4F6')),
        ('TEXTCOLOR', (0, 0), (-1, -1), colors.HexColor('#1F2937')),
        ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
        ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 5),
        ('TOPPADDING', (0, 0), (-1, -1), 5),
        ('LEFTPADDING', (0, 0), (-1, -1), 8),
        ('RIGHTPADDING', (0, 0), (-1, -1), 8),
        ('GRID', (0, 0), (-1, -1), 0.5, colors.HexColor('#E5E7EB')),
    ]))
    
    story.append(meta_table)
    story.append(Spacer(1, 15))
    
    # 3. Primary Copy
    story.append(Paragraph("Primary Marketing Copy", h1_style))
    
    main_copy_text = data.get("generated_main", "")
    for paragraph_text in main_copy_text.split('\n'):
        if paragraph_text.strip():
            story.append(Paragraph(paragraph_text.strip(), body_style))
            
    story.append(Spacer(1, 10))
    
    # 4. Alternate Versions
    alt_elements = []
    alt_elements.append(Paragraph("Alternate Copy Variations", h1_style))
    
    alt_elements.append(Paragraph("Alternate Version A (Focus Variant)", h2_style))
    alt_a_text = data.get("generated_alt_a", "")
    for paragraph_text in alt_a_text.split('\n'):
        if paragraph_text.strip():
            alt_elements.append(Paragraph(paragraph_text.strip(), body_style))
            
    alt_elements.append(Paragraph("Alternate Version B (Focus Variant)", h2_style))
    alt_b_text = data.get("generated_alt_b", "")
    for paragraph_text in alt_b_text.split('\n'):
        if paragraph_text.strip():
            alt_elements.append(Paragraph(paragraph_text.strip(), body_style))
            
    alt_elements.append(Paragraph("Short / Mobile Copy", h2_style))
    alt_elements.append(Paragraph(data.get("generated_short", ""), body_style))
    
    story.append(KeepTogether(alt_elements))
    story.append(Spacer(1, 10))
    
    # 5. CTAs
    cta_elements = []
    cta_elements.append(Paragraph("Recommended Calls-To-Action (CTAs)", h1_style))
    
    ctas = data.get("generated_ctas", [])
    if isinstance(ctas, str):
        try:
            ctas = json.loads(ctas)
        except Exception:
            ctas = [ctas]
            
    for cta in ctas:
        if cta:
            cta_elements.append(Paragraph(f"&bull; {cta}", bullet_style))
            
    story.append(KeepTogether(cta_elements))
    story.append(Spacer(1, 10))
    
    # 6. SEO Keywords & Hashtags
    seo_elements = []
    seo_elements.append(Paragraph("SEO & Hashtag Suggestions", h1_style))
    
    # Hashtags
    hashtags = data.get("generated_hashtags", [])
    if isinstance(hashtags, str):
        try:
            hashtags = json.loads(hashtags)
        except Exception:
            hashtags = [hashtags]
    hashtag_line = " ".join([f"#{t.strip('#')}" for t in hashtags if t])
    seo_elements.append(Paragraph(f"<b>Hashtags:</b> {hashtag_line}", body_style))
    
    # SEO
    keywords = data.get("generated_seo", [])
    if isinstance(keywords, str):
        try:
            keywords = json.loads(keywords)
        except Exception:
            keywords = [keywords]
    keywords_line = ", ".join([str(k) for k in keywords if k])
    seo_elements.append(Paragraph(f"<b>Keywords:</b> {keywords_line}", body_style))
    
    story.append(KeepTogether(seo_elements))
    
    # Build Document using NumberedCanvas
    doc.build(story, canvasmaker=NumberedCanvas)
