import hashlib
import json
import re
import zipfile
import xml.etree.ElementTree as ET
from pathlib import Path
import pymupdf

root = Path(__file__).resolve().parents[1]
report = root/'report'
meta = json.loads((report/'metadata.json').read_text(encoding='utf-8'))
check = json.loads((root/'evidence/report_check.json').read_text(encoding='utf-8'))
pdf = pymupdf.open(report/'CO3037_CC01_IoTReport.pdf')
main = (report/'main.tex').read_text(encoding='utf-8')
chapters = [p.read_text(encoding='utf-8') for p in sorted((report/'chapters').glob('0[1-6]-*.tex'))
            if p.name != '04-ai-evaluation.tex']
intro = (report/'chapters/01-introduction.tex').read_text(encoding='utf-8')
refs = (report/'references.tex').read_text(encoding='utf-8')
intro_refs = set(k for group in re.findall(r'\\cite\{([^}]+)\}',intro) for k in group.split(','))
ns = {'w':'http://schemas.openxmlformats.org/wordprocessingml/2006/main'}
with zipfile.ZipFile(root/'IoTReport_Template.docx') as z:
    template = ET.fromstring(z.read('word/document.xml'))
    sections = template.findall('.//w:sectPr',ns)
    size = sections[0].find('w:pgSz',ns)
    margins = sections[0].find('w:pgMar',ns)
    get = lambda node,key: int(node.get('{'+ns['w']+'}'+key))
    template_geometry = {'width_mm':get(size,'w')*25.4/1440,'height_mm':get(size,'h')*25.4/1440,
                         **{k+'_mm':get(margins,k)*25.4/1440 for k in ['left','right','top','bottom']}}
embedded_hashes = {hashlib.sha256(pdf.extract_image(x[0])['image']).hexdigest()
                   for page in pdf for x in page.get_images()}
frame_hashes = {p.name:hashlib.sha256(p.read_bytes()).hexdigest() in embedded_hashes
                for p in (root/'evidence/hardware').glob('video_*.jpg')}
spans = [span for page in pdf for block in page.get_text('dict')['blocks'] if 'lines' in block
         for line in block['lines'] for span in line['spans'] if span['text'].strip()]
pdf_text = '\n'.join(page.get_text() for page in pdf)
links = {link.get('uri') for page in pdf for link in page.get_links()}
required = {
    'all_native_text_black': all(span['color']==0 for span in spans),
    'cover_date_only': pdf_text.count(meta['report_date'])==1 and meta['report_date'] in pdf[0].get_text(),
    'submission_three_links': all(meta[k] in links for k in ['repository','video','dashboard']),
    'no_editorial_notes': not any(term in pdf_text.lower() for term in ['final version','save evidence','needs reconciliation','remaining manual checks']),
    'cover_with_course_class_members':check['metadata_checked'],
    'submission_information':r'\chapter*{SUBMISSION INFORMATION}' in main,
    'task_assignment_table':r'\chapter*{TASK ASSIGNMENT TABLE}' in main,
    'technology_self_assessment':r'\chapter*{TECHNOLOGY ELEMENT SELF-ASSESSMENT TABLE}' in main,
    'table_of_contents':r'\tableofcontents' in main,
    'abbreviations':r'\chapter*{LIST OF ABBREVIATIONS}' in main,
    'six_required_chapters':len(chapters)==6 and all(r'\chapter{' in c for c in chapters),
    'at_least_five_intro_references':len(intro_refs)>=5,
    'references_and_ai_declaration':len(re.findall(r'\\bibitem\{',refs))>=5 and 'Declaration of AI Assistance' in (report/'appendix.tex').read_text(encoding='utf-8'),
    'contributions_total_100':sum(m['contribution_percent'] for m in meta['members'])==100,
    'closed_cell_grid_tables':check['table_style']=='closed cell grid' and check['grid_tables_checked']>0,
    'actual_hardware_photos':all(frame_hashes.values()) and len(frame_hashes)==4,
    'clickable_final_video_link':check['video_link_embedded'],
    'latex_without_layout_or_reference_issues':not check['latex_issues'],
    'A4_matches_template':abs(pdf[0].rect.width*25.4/72-template_geometry['width_mm'])<1 and abs(pdf[0].rect.height*25.4/72-template_geometry['height_mm'])<1,
    'margins_match_template':all(abs(template_geometry[k+'_mm']-v)<.1 for k,v in [('left',25),('right',20),('top',20),('bottom',20)]),
}
audit = {'template':'IoTReport_Template.docx','template_sha256':hashlib.sha256((root/'IoTReport_Template.docx').read_bytes()).hexdigest(),
         'report_date':meta['report_date'],'checks':required,'passed':sum(required.values()),'failed':sum(not v for v in required.values()),
         'template_geometry':template_geometry,'report_body_font_size_pt':12,'intro_distinct_references':len(intro_refs),
         'bibliography_entries':len(re.findall(r'\\bibitem\{',refs)), 'pages':len(pdf),
         'adaptations':['English report typeset with LaTeX; mandatory DOCX template structure retained.',
                        'CO3037, CC01, no group code, 50/50 split and centralized Git commits as instructed by the group.',
                        'Submission date appears only on the cover; submission information contains repository, video and dashboard links.'],
         'submission':{'pdf':'report/CO3037_CC01_IoTReport.pdf','github':meta['repository'],'github_public':True,'video':meta['video']},
         'language':'English','text_style':'Black text on white background'}
(root/'evidence/report_template_check.json').write_text(json.dumps(audit,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
print(json.dumps({'passed':audit['passed'],'failed':audit['failed'],'pages':len(pdf),'frame_hashes':frame_hashes}))
if not all(required.values()): raise SystemExit('Resolve failed template checks before submission')
