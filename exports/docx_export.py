import docx
from docx.shared import Inches, Pt, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement, parse_xml
from docx.oxml.ns import nsdecls, qn
from datetime import datetime
from typing import Dict, Any, List

def set_cell_background(cell, fill_hex):
    """Set the background color of a table cell."""
    tcPr = cell._tc.get_or_add_tcPr()
    shd = parse_xml(f'<w:shd {nsdecls("w")} w:fill="{fill_hex}"/>')
    tcPr.append(shd)

def create_docx_file(data: Dict[str, Any], filepath: str) -> None:
    """
    Generate a professional Word Document (.docx) representing the copywriting assets.
    """
    doc = docx.Document()
    
    # Configure document style
    style = doc.styles['Normal']
    font = style.font
    font.name = 'Calibri'
    font.size = Pt(11)
    font.color.rgb = RGBColor(0x33, 0x33, 0x33)
    
    # Header: Title
    title_p = doc.add_paragraph()
    title_run = title_p.add_run("AI Marketing Copywriter & Tone Transformer")
    title_run.bold = True
    title_run.font.size = Pt(22)
    title_run.font.color.rgb = RGBColor(0x4F, 0x46, 0xE5) # Indigo Primary
    title_p.alignment = WD_ALIGN_PARAGRAPH.LEFT
    
    # Subtitle
    subtitle_p = doc.add_paragraph()
    subtitle_run = subtitle_p.add_run(f"Copywriting Portfolio: {data.get('product_name', 'Product Copy')}")
    subtitle_run.italic = True
    subtitle_run.font.size = Pt(12)
    subtitle_run.font.color.rgb = RGBColor(0x6B, 0x72, 0x80) # Gray
    
    # Metadata Table
    table = doc.add_table(rows=5, cols=2)
    table.style = 'Table Grid'
    
    metadata = [
        ("Product Name", data.get("product_name", "N/A")),
        ("Target Platform", data.get("platform", "N/A")),
        ("Writing Tone", data.get("tone", "N/A")),
        ("AI Model", data.get("model_used", "N/A")),
        ("Generated On", datetime.now().strftime("%Y-%m-%d %H:%M:%S"))
    ]
    
    for idx, (label, val) in enumerate(metadata):
        # Set values
        row = table.rows[idx]
        cell_lbl = row.cells[0]
        cell_val = row.cells[1]
        
        cell_lbl.text = label
        cell_val.text = str(val)
        
        # Format label cells
        cell_lbl.paragraphs[0].runs[0].bold = True
        set_cell_background(cell_lbl, "F3F4F6") # Light gray background
        
    doc.add_paragraph() # Spacer
    
    # --- Section 1: Main Copy ---
    main_h = doc.add_heading(level=1)
    main_h_run = main_h.add_run("1. Primary Marketing Copy")
    main_h_run.font.color.rgb = RGBColor(0x4F, 0x46, 0xE5)
    main_h_run.font.size = Pt(16)
    
    main_body = data.get("generated_main", "")
    for line in main_body.split('\n'):
        doc.add_paragraph(line)
        
    doc.add_paragraph() # Spacer
    
    # --- Section 2: Alternate Versions ---
    alt_h = doc.add_heading(level=1)
    alt_h_run = alt_h.add_run("2. Alternate Copy Variations")
    alt_h_run.font.color.rgb = RGBColor(0x4F, 0x46, 0xE5)
    alt_h_run.font.size = Pt(16)
    
    # Alt A
    doc.add_heading("Alternate Version A (Niche Angle)", level=2)
    alt_a_body = data.get("generated_alt_a", "")
    for line in alt_a_body.split('\n'):
        doc.add_paragraph(line)
        
    # Alt B
    doc.add_heading("Alternate Version B (Benefit/Urgency Angle)", level=2)
    alt_b_body = data.get("generated_alt_b", "")
    for line in alt_b_body.split('\n'):
        doc.add_paragraph(line)
        
    # Short Version
    doc.add_heading("Short / Mobile Version", level=2)
    doc.add_paragraph(data.get("generated_short", ""))
    
    doc.add_paragraph() # Spacer
    
    # --- Section 3: CTAs ---
    cta_h = doc.add_heading(level=1)
    cta_h_run = cta_h.add_run("3. Recommended Calls-To-Action (CTAs)")
    cta_h_run.font.color.rgb = RGBColor(0x4F, 0x46, 0xE5)
    cta_h_run.font.size = Pt(16)
    
    ctas = data.get("generated_ctas", [])
    if isinstance(ctas, str):
        import json
        try:
            ctas = json.loads(ctas)
        except Exception:
            ctas = [ctas]
            
    for cta in ctas:
        if cta:
            doc.add_paragraph(str(cta), style='List Bullet')
            
    doc.add_paragraph() # Spacer
    
    # --- Section 4: Hashtags & SEO Keywords ---
    seo_h = doc.add_heading(level=1)
    seo_h_run = seo_h.add_run("4. SEO & Social Optimization")
    seo_h_run.font.color.rgb = RGBColor(0x4F, 0x46, 0xE5)
    seo_h_run.font.size = Pt(16)
    
    # Hashtags
    hashtags = data.get("generated_hashtags", [])
    if isinstance(hashtags, str):
        try:
            hashtags = json.loads(hashtags)
        except Exception:
            hashtags = [hashtags]
            
    hash_p = doc.add_paragraph()
    hash_p.add_run("Suggested Hashtags: ").bold = True
    hash_p.add_run(" ".join([f"#{t.strip('#')}" for t in hashtags if t]))
    
    # Keywords
    keywords = data.get("generated_seo", [])
    if isinstance(keywords, str):
        try:
            keywords = json.loads(keywords)
        except Exception:
            keywords = [keywords]
            
    key_p = doc.add_paragraph()
    key_p.add_run("Target SEO Keywords: ").bold = True
    key_p.add_run(", ".join([str(k) for k in keywords if k]))
    
    # Save document
    doc.save(filepath)
