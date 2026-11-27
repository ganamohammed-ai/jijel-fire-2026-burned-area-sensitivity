"""Read the public reference workbook using the Python standard library."""
from pathlib import Path
from zipfile import ZipFile
from xml.etree import ElementTree as ET
import posixpath

def read_sheet(path, name):
 ns={'m':'http://schemas.openxmlformats.org/spreadsheetml/2006/main'}
 with ZipFile(path) as z:
  strings=[]
  if 'xl/sharedStrings.xml' in z.namelist():
   strings=[''.join(x.itertext()) for x in ET.fromstring(z.read('xl/sharedStrings.xml')).findall('m:si',ns)]
  rels={x.attrib['Id']:x.attrib['Target'] for x in ET.fromstring(z.read('xl/_rels/workbook.xml.rels'))}
  sh=next(x for x in ET.fromstring(z.read('xl/workbook.xml')).findall('m:sheets/m:sheet',ns) if x.attrib['name']==name)
  target=rels[sh.attrib['{http://schemas.openxmlformats.org/officeDocument/2006/relationships}id']]
  target=target.lstrip('/') if target.startswith('/') else posixpath.normpath('xl/'+target)
  rows=[]
  for row in ET.fromstring(z.read(target)).findall('m:sheetData/m:row',ns):
   values={}
   for c in row.findall('m:c',ns):
    letters=''.join(t for t in c.attrib['r'] if t.isalpha());col=0
    for t in letters: col=col*26+ord(t)-64
    kind=c.get('t');v=c.find('m:v',ns)
    text=v.text if v is not None and v.text is not None else ''
    if kind=='s':text=strings[int(text)]
    elif kind=='inlineStr':text=''.join(c.find('m:is',ns).itertext())
    values[col-1]=text
   rows.append(values)
  headers=[rows[0].get(i,'') for i in range(max(rows[0])+1)]
  return [{h:row.get(i,'') for i,h in enumerate(headers)} for row in rows[1:]]
