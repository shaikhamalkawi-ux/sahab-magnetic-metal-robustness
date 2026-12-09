from pathlib import Path
import csv, zipfile, io
import xml.etree.ElementTree as ET
from artifact_tool import Workbook, SpreadsheetFile
ROOT=Path(__file__).resolve().parents[2]
EX=ROOT/'app/v21/examples'; OUT=ROOT/'docs/templates'
OUT.mkdir(exist_ok=True)
def build(name, sheetname, rows):
    wb=Workbook.create(); ws=wb.worksheets.add(sheetname)
    ws.get_range_by_indexes(0,0,len(rows),len(rows[0])).values=rows
    ws.get_range('A:A').format.column_width=20
    if len(rows[0])==2: ws.get_range('B:B').format.column_width=18
    ws.get_range_by_indexes(0,0,1,len(rows[0])).format={'fill':'#185D60','font':{'bold':True,'color':'#FFFFFF'},'row_height':22}
    # No data-cell number formats: strict importer requires General style 0.
    path=OUT/name
    SpreadsheetFile.export_xlsx(wb).save(str(path))
    # Normalize artifact_tool's literal t=str serialization to the existing
    # bounded importer's accepted inlineStr representation. No value changes.
    ns='http://schemas.openxmlformats.org/spreadsheetml/2006/main'
    ET.register_namespace('x',ns)
    tag=lambda k:'{'+ns+'}'+k
    result=io.BytesIO()
    with zipfile.ZipFile(path) as src, zipfile.ZipFile(result,'w',zipfile.ZIP_DEFLATED) as dst:
        for entry in src.infolist():
            raw=src.read(entry.filename)
            if entry.filename=='xl/worksheets/sheet1.xml':
                root=ET.fromstring(raw)
                for cell in root.iter(tag('c')):
                    if cell.get('t')=='str':
                        assert cell.find(tag('f')) is None
                        v=cell.find(tag('v')); text=v.text; cell.remove(v)
                        cell.set('t','inlineStr'); ET.SubElement(ET.SubElement(cell,tag('is')),tag('t')).text=text
                raw=ET.tostring(root,encoding='utf-8',xml_declaration=True)
            dst.writestr(entry,raw)
    path.write_bytes(result.getvalue())
def source(name):
    with (EX/name).open(newline='') as f: rows=list(csv.reader(f))
    return [rows[0]]+[[r[0],float(r[1])] for r in rows[1:]]
build('Sahab_Training_Roster_48_SYNTHETIC.xlsx','Training roster',source('training_roster.csv'))
build('Sahab_Blank_Roster.xlsx','Blank roster',[['id','aux']])
build('Sahab_Training_Lab_Results_24_SYNTHETIC.xlsx','Training results',source('training_returned_chemistry.csv'))
