import docx
from docx.shared import Inches, Pt, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.oxml import parse_xml
from docx.oxml.ns import nsdecls

def create_document():
    doc = docx.Document()
    
    # 1 inch margins
    for section in doc.sections:
        section.top_margin = Inches(1)
        section.bottom_margin = Inches(1)
        section.left_margin = Inches(1)
        section.right_margin = Inches(1)
        
    style = doc.styles['Normal']
    font = style.font
    font.name = 'Calibri'
    font.size = Pt(11)
    font.color.rgb = RGBColor(0x00, 0x00, 0x00)
    
    # Title
    p_title = doc.add_paragraph()
    p_title.paragraph_format.space_before = Pt(0)
    p_title.paragraph_format.space_after = Pt(2)
    r1 = p_title.add_run("MSc. in Computing")
    r1.font.size = Pt(18)
    r1.font.bold = True
    
    p_sub = doc.add_paragraph()
    p_sub.paragraph_format.space_before = Pt(0)
    p_sub.paragraph_format.space_after = Pt(12)
    r2 = p_sub.add_run("Practicum Approval Form")
    r2.font.size = Pt(14)
    r2.font.bold = True
    
    # Section 1 Heading
    p_s1 = doc.add_paragraph()
    p_s1.paragraph_format.space_before = Pt(6)
    p_s1.paragraph_format.space_after = Pt(6)
    r_s1 = p_s1.add_run("Section 1: Student Details")
    r_s1.font.size = Pt(12)
    r_s1.font.bold = True
    
    # Section 1 Table
    table_data = [
        ("Project Title:", "Dublin City 3D Urban Digital Twin: An Interactive Geospatial Platform for Building Analysis, Property Boundaries and Urban Infrastructure"),
        ("Student ID:", ""),
        ("Student name:", "Vaishnavi S. Kale  Shrushti S. Kumatkar"),
        ("Student email", "shrushtishivaji.kumatkar2@mail.dcu.ie"),
        ("Chosen major:", "Msc in Computing – Data Analytics"),
        ("Supervisor", "Gerard Marks"),
        ("Date of Submission", "")
    ]
    
    table = doc.add_table(rows=len(table_data), cols=2)
    table.alignment = WD_TABLE_ALIGNMENT.CENTER
    table.autofit = False
    
    col_widths = [Inches(1.8), Inches(4.7)]
    for row_idx, (k, v) in enumerate(table_data):
        row = table.rows[row_idx]
        c0 = row.cells[0]
        c0.width = col_widths[0]
        c0.text = ""
        p0 = c0.paragraphs[0]
        p0.paragraph_format.space_before = Pt(3)
        p0.paragraph_format.space_after = Pt(3)
        r0 = p0.add_run(k)
        r0.font.bold = True
        
        c1 = row.cells[1]
        c1.width = col_widths[1]
        c1.text = ""
        p1 = c1.paragraphs[0]
        p1.paragraph_format.space_before = Pt(3)
        p1.paragraph_format.space_after = Pt(3)
        p1.add_run(v)
        
    # Table borders
    tblPr = table._tbl.tblPr
    borders = parse_xml(f'<w:tblBorders {nsdecls("w")}><w:top w:val="single" w:sz="4" w:space="0" w:color="CCCCCC"/><w:bottom w:val="single" w:sz="4" w:space="0" w:color="CCCCCC"/><w:insideH w:val="single" w:sz="4" w:space="0" w:color="EEEEEE"/><w:insideV w:val="single" w:sz="4" w:space="0" w:color="EEEEEE"/><w:left w:val="single" w:sz="4" w:space="0" w:color="CCCCCC"/><w:right w:val="single" w:sz="4" w:space="0" w:color="CCCCCC"/></w:tblBorders>')
    tblPr.append(borders)
    
    # Section 2 Heading
    p_s2 = doc.add_paragraph()
    p_s2.paragraph_format.space_before = Pt(14)
    p_s2.paragraph_format.space_after = Pt(2)
    r_s2 = p_s2.add_run("Section 2: About your Practicum")
    r_s2.font.size = Pt(12)
    r_s2.font.bold = True
    
    p_inst = doc.add_paragraph()
    p_inst.paragraph_format.space_before = Pt(0)
    p_inst.paragraph_format.space_after = Pt(10)
    r_inst = p_inst.add_run("Please answer all questions below. Please pay special attention to the word counts in all cases.")
    r_inst.font.italic = True
    
    # Q1: Topic
    p_q1 = doc.add_paragraph()
    p_q1.paragraph_format.space_before = Pt(6)
    p_q1.paragraph_format.space_after = Pt(3)
    r_q1 = p_q1.add_run("What is the topic of your proposed practicum? (100 words)")
    r_q1.font.bold = True
    
    p_a1 = doc.add_paragraph()
    p_a1.paragraph_format.space_before = Pt(0)
    p_a1.paragraph_format.space_after = Pt(10)
    p_a1.paragraph_format.line_spacing = 1.15
    p_a1.add_run("Our proposed practicum focuses on developing an interactive 3d digital representation of Dublin City using real-world geographical data. The users will be able to explore various parts of Dublin City, study building dimensions and information that is currently accessible and look at spatial relationship between buildings, property boundaries and other urban characteristics. We aim to use data analytics and spatial analysis methods in addition to 3D visualisation to identify possible geometric conflicts and evaluate the quality of geographic data. In addition, we intend to look into how inconsistent or missing the data may impact analysis conclusions. The project integrates interactive visualisation, analytical techniques, and geospatial data processing.")
    
    # Q2: Papers
    p_q2 = doc.add_paragraph()
    p_q2.paragraph_format.space_before = Pt(6)
    p_q2.paragraph_format.space_after = Pt(4)
    r_q2 = p_q2.add_run("Please provide details of the papers you have read on this topic (details of 5 papers expected).")
    r_q2.font.bold = True
    
    papers = [
        "1. Biljecki, F., Stoter, J., Ledoux, H., Zlatanova, S., & Çöltekin, A. (2015). Applications of 3D city models: State of the art review. ISPRS International Journal of Geo-Information, 4(4), 2842–2889.",
        "2. Kalogianni, E., Dimopoulou, E., Thompson, R. J., Lemmen, C., Ying, S., & van Oosterom, P. (2020). Development of 3D spatial profiles to support the full lifecycle of 3D objects. Land Use Policy, 98, 104177.",
        "3. Fan, H., Zipf, A., Fu, Q., & Neis, P. (2014). Quality assessment for building footprints data on OpenStreetMap. International Journal of Geographical Information Science, 28(4), 682–700.",
        "4. Atazadeh, K., Kalantari, M., Rajabifard, A., & Ho, S. (2017). Modelling building ownership boundaries within BIM at LOD: An approach for 3D digital cadastre. Computers, Environment and Urban Systems, 62, 24–37.",
        "5. Schrotter, G., & Hürzeler, C. (2020). The Digital Twin of the City of Zurich for Urban Planning and Public Engagement. PFG – Journal of Photogrammetry, Remote Sensing and Geoinformation Science, 88(1), 99–112."
    ]
    for paper in papers:
        p_p = doc.add_paragraph()
        p_p.paragraph_format.space_before = Pt(2)
        p_p.paragraph_format.space_after = Pt(3)
        p_p.paragraph_format.line_spacing = 1.15
        p_p.add_run(paper)
        
    # Q3: Relate to existing work
    p_q3 = doc.add_paragraph()
    p_q3.paragraph_format.space_before = Pt(10)
    p_q3.paragraph_format.space_after = Pt(3)
    r_q3 = p_q3.add_run("How does your proposal relate to existing work on this topic described in these papers? (200 words)")
    r_q3.font.bold = True
    
    p_a3_1 = doc.add_paragraph()
    p_a3_1.paragraph_format.space_before = Pt(0)
    p_a3_1.paragraph_format.space_after = Pt(4)
    p_a3_1.paragraph_format.line_spacing = 1.15
    p_a3_1.add_run("Existing literature shows that 3D city models have evolved from visual representations to analytical tools for urban planning and municipal management (Biljecki et al., 2015). Research on 3D cadastres and the Land Administration Domain Model (LADM ISO 19152) establishes how legal property boundaries and multi-level rights can be formalized alongside physical objects (Kalogianni et al., 2020; Atazadeh et al., 2017). Furthermore, studies on OpenStreetMap evaluate the completeness, positional accuracy, and geometric quality of open building datasets compared to authoritative sources (Fan et al., 2014). Digital twin research also demonstrates how multi-layer urban data can support municipal decision-making (Schrotter & Hürzeler, 2020).")
    
    p_a3_2 = doc.add_paragraph()
    p_a3_2.paragraph_format.space_before = Pt(0)
    p_a3_2.paragraph_format.space_after = Pt(10)
    p_a3_2.paragraph_format.line_spacing = 1.15
    p_a3_2.add_run("Our proposed practicum directly builds on these areas by combining open geographic data, property boundaries, and municipal infrastructure for Dublin City into an interactive 3D digital platform. While existing studies frequently evaluate datasets in isolation or focus solely on legal modeling, our project applies spatial data analytics to evaluate geographic data quality, reconcile inconsistencies, and detect geometric overlaps and boundary conflicts. By integrating interactive 3D exploration with automated spatial analysis, our work applies the principles established in these papers to a practical urban case study of Dublin City.")
    
    # Q4: Research questions
    p_q4 = doc.add_paragraph()
    p_q4.paragraph_format.space_before = Pt(8)
    p_q4.paragraph_format.space_after = Pt(3)
    r_q4 = p_q4.add_run("What are the research questions that you will attempt to answer? (200 words)")
    r_q4.font.bold = True
    
    p_rq_intro = doc.add_paragraph()
    p_rq_intro.paragraph_format.space_before = Pt(0)
    p_rq_intro.paragraph_format.space_after = Pt(3)
    p_rq_intro.paragraph_format.line_spacing = 1.15
    p_rq_intro.add_run("Our practicum will address the following research questions:")
    
    rqs = [
        "1. How complete, accurate, and consistent are accessible open geographic datasets (such as OpenStreetMap, Dublin City Council data, and national boundary records) when representing buildings and infrastructure in Dublin City?",
        "2. To what extent do missing or inconsistent attributes (such as building heights, floor counts, or boundary alignments) affect the reliability of spatial analyses and urban assessments?",
        "3. How effectively can spatial analysis and computational geometry algorithms be applied to detect geometric conflicts, overlaps, and boundary encroachments between buildings, property folios, and urban infrastructure layers?",
        "4. How can heterogeneous spatial datasets (including 2D footprints, height estimates, and multi-layer urban networks) be unified and presented in an interactive 3D platform to support effective urban exploration, data quality assessment, and decision-making?"
    ]
    for rq in rqs:
        p_rq = doc.add_paragraph()
        p_rq.paragraph_format.space_before = Pt(1)
        p_rq.paragraph_format.space_after = Pt(2)
        p_rq.paragraph_format.line_spacing = 1.15
        p_rq.add_run(rq)
        
    p_rq_concl = doc.add_paragraph()
    p_rq_concl.paragraph_format.space_before = Pt(3)
    p_rq_concl.paragraph_format.space_after = Pt(10)
    p_rq_concl.paragraph_format.line_spacing = 1.15
    p_rq_concl.add_run("These questions explore both the analytical quality of urban geospatial data and the practical utility of 3D visualization techniques for identifying spatial conflicts and supporting urban analysis in Dublin City.")

    # Q5: How will you explore these questions?
    p_q5 = doc.add_paragraph()
    p_q5.paragraph_format.space_before = Pt(8)
    p_q5.paragraph_format.space_after = Pt(2)
    r_q5 = p_q5.add_run("How will you explore these questions?")
    r_q5.font.bold = True
    
    p_q5_sub = doc.add_paragraph()
    p_q5_sub.paragraph_format.space_before = Pt(0)
    p_q5_sub.paragraph_format.space_after = Pt(8)
    r_q5_sub = p_q5_sub.add_run("(Please address the following points. Note that three or four sentences on each will suffice.)")
    r_q5_sub.font.italic = True
    
    points = [
        ("- What software and programming environment will you use?",
         "For data processing and spatial analysis, we intend to use python. Geographic data will be cleaned, managed and analysed using libraries like python, GeoPandas, NumPy and shapely. While CesiumJs will be investigated for creating the dynamic 3d city visualisation, QGIS will assist in viewing and analysing spatial datasets. If a spatial database is needed, we could alternatively utilise PostgreSQL with PostGIS."),
         
        ("- What coding/development will you do?",
         "To gather, clean, and merge geographic datasets from various sources, we will create Python scripts. Building footprints, accessible measurements, and any overlaps or geometric conflicts with pertinent boundary and urban feature layers will all be examined using spatial analysis tools. Additionally, we will provide an interactive 3D platform that allows users to browse available building data and analysis findings while exploring Dublin City."),
         
        ("- What data will be used for your investigations?",
         "We will be using building-related geographic data, such as building footprints, accessible height data, and other building characteristics. When appropriate data is available, we will additionally investigate roadway networks, property boundary information, and other pertinent urban infrastructure layers. The spatial linkages between buildings and the surrounding urban features in Dublin City will be examined with the aid of these databases."),
         
        ("- Is this data currently available, it not, where will it come from?",
         "We will look into publicly accessible datasets from places like GeoHive, OpenStreetMap, Dublin City Council Open Data, and Tailte Éireann. We will verify the coverage, format and quality of the available datasets before selecting the data for our project. We will take into account appropriate alternative datasets and make clear their limits if some information, such building heights or property boundaries, is unavailable."),
         
        ("- What experiments do you expect to run?",
         "We will conduct comparative data quality experiments to evaluate the completeness, positional alignment, and attribute accuracy of OpenStreetMap building footprints against municipal datasets for Dublin. We will execute spatial conflict detection experiments to measure the frequency and severity of geometric overlaps between building envelopes, property boundaries, and infrastructure corridors. Additionally, we will test heuristic and statistical estimation methods for imputing missing building heights and compare the estimates against known landmark measurements. Finally, we will run performance tests to assess loading times and rendering frame rates across different areas of the 3D city model."),
         
        ("- What output do you expect to gather?",
         "The primary output will be an interactive 3D digital platform of Dublin City that displays building footprints, height representations, and surrounding infrastructure layers. We will generate analytical reports and summary matrices documenting identified geometric conflicts, boundary overlaps, and data inconsistencies. In addition, the project will produce cleaned and integrated geospatial datasets in standard formats containing processed building and property information. Finally, we will compile detailed analytical charts and visual findings that demonstrate the impact of missing data on spatial analyses."),
         
        ("- How will the results be evaluated?",
         "The results will be evaluated by comparing analyzed building attributes and boundary alignments against reference datasets to assess data accuracy and consistency. Spatial conflict detection results will be evaluated by verifying identified overlaps against available ground-truth maps and planning documentation to assess detection precision. The performance of the 3D visualization platform will be measured through responsiveness, rendering smoothness, and user interaction efficiency during spatial querying. Finally, the overall practical utility of the platform will be evaluated based on how clearly it highlights data quality issues and supports spatial exploration of Dublin City.")
    ]
    
    for title, body in points:
        p_t = doc.add_paragraph()
        p_t.paragraph_format.space_before = Pt(6)
        p_t.paragraph_format.space_after = Pt(2)
        r_t = p_t.add_run(title)
        r_t.font.bold = True
        
        p_b = doc.add_paragraph()
        p_b.paragraph_format.space_before = Pt(0)
        p_b.paragraph_format.space_after = Pt(6)
        p_b.paragraph_format.line_spacing = 1.15
        p_b.add_run(body)
        
    out_path = "d:/dublin-3d-cadastre/docs/MSc_Practicum_Approval_Form_Completed.docx"
    doc.save(out_path)
    print(f"Updated DOCX saved successfully at {out_path}")

if __name__ == "__main__":
    create_document()
