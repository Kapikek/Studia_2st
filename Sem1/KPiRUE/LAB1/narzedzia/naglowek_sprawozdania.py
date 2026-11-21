"""Wstaw nagłówek z wydziałowego DOCX, zachowując komórki i style tabeli."""
from copy import deepcopy
from pathlib import Path
from tempfile import TemporaryDirectory
from zipfile import ZipFile
import os
import subprocess
from lxml import etree as E

NS={'o':'urn:oasis:names:tc:opendocument:xmlns:office:1.0',
    's':'urn:oasis:names:tc:opendocument:xmlns:style:1.0',
    't':'urn:oasis:names:tc:opendocument:xmlns:text:1.0',
    'tb':'urn:oasis:names:tc:opendocument:xmlns:table:1.0',
    'f':'urn:oasis:names:tc:opendocument:xmlns:xsl-fo-compatible:1.0'}
def q(k,n):return '{'+NS[k]+'}'+n

def wstaw_naglowek(files, content_root, source):
    bundled=Path.home()/'.cache/codex-runtimes/codex-primary-runtime/dependencies/bin/override/soffice'
    binary=os.environ.get('SOFFICE_BIN', str(bundled))
    with TemporaryDirectory(prefix='kpirue-header-') as directory:
        tmp=Path(directory)
        subprocess.run([binary, '-env:UserInstallation='+ (tmp/'profile').as_uri(),
            '--headless','--convert-to','odt','--outdir',str(tmp),str(source)],
            check=True,capture_output=True,text=True)
        with ZipFile(tmp/(source.stem+'.odt')) as z:
            source_content=E.fromstring(z.read('content.xml'))
            source_styles=E.fromstring(z.read('styles.xml'))
    dest_styles=E.fromstring(files['styles.xml'])
    src_auto=source_content.find('o:automatic-styles',NS)
    src_named=source_styles.find('o:styles',NS)
    auto=content_root.find('o:automatic-styles',NS)
    named=dest_styles.find('o:styles',NS)
    # Oddzielna przestrzeń nazw chroni pozostałe strony sprawozdania.
    styles=[e for e in src_named if e.get(q('s','name'))]+list(src_auto)
    mapping={e.get(q('s','name')):'Naglowek_'+e.get(q('s','name'))
             for e in styles if e.get(q('s','name'))}
    def remap(e):
        for node in e.iter():
            for key,val in list(node.attrib.items()):
                local=E.QName(key).localname
                if (local=='name' or local.endswith('style-name')) and val in mapping:
                    node.set(key,mapping[val])
                if key==q('s','display-name'):node.set(key,'Nagłówek '+val)
        return e
    # Ustal domyślne właściwości wyłącznie wewnątrz importowanego stylu Standard.
    default=source_styles.find('o:styles/s:default-style[@s:family="paragraph"]',NS)
    for item in src_named:
        if not item.get(q('s','name')):continue
        imported=deepcopy(item)
        if item.get(q('s','name'))=='Standard' and default is not None:
            for props in default:
                existing=imported.find(props.tag)
                if existing is None:imported.insert(0,deepcopy(props))
                else:
                    for key,val in props.attrib.items():
                        if key not in existing.attrib:existing.set(key,val)
        named.append(remap(imported))
    for item in src_auto:auto.append(remap(deepcopy(item)))
    for tree,src in [(content_root,source_content),(dest_styles,source_styles)]:
        fonts=tree.find('o:font-face-decls',NS)
        if fonts is None:
            fonts=E.Element(q('o','font-face-decls'));tree.insert(0,fonts)
        existing={e.get(q('s','name')) for e in fonts}
        src_fonts=src.find('o:font-face-decls',NS)
        if src_fonts is not None:
            for font in src_fonts:
                if font.get(q('s','name')) not in existing:fonts.append(deepcopy(font))
    table=deepcopy(source_content.find('.//tb:table',NS))
    for paragraph in table.iter(q('t','h')):
        paragraph.tag=q('t','p')
        paragraph.attrib.pop(q('t','outline-level'),None)
    rows=table.findall('tb:table-row',NS)
    def fill(row,cell,text):
        target=rows[row].findall('tb:table-cell',NS)[cell]
        ps=target.findall('t:p',NS)
        first=ps[0]
        source_span=first.find(q('t','span'))
        run_attributes=dict(source_span.attrib) if source_span is not None else {}
        for old in list(target):
            if old is not first:target.remove(old)
        for old in list(first):first.remove(old)
        first.text=None
        span=E.SubElement(first,q('t','span'),run_attributes)
        lines=text.split('\n');span.text=lines[0]
        for line in lines[1:]:E.SubElement(span,q('t','line-break')).tail=line
    fill(2,0,'Temat: Ćwiczenie 1\nZaawansowane metody analizy obwodów prądu stałego i zmiennego')
    fill(3,2,'Rok: I\n2026/2027')
    fill(4,0,'Wykonał:\nKacper Wróbel\nnr albumu 53683')
    fill(4,2,'Data wykonania:\n21.11.2026')
    table=remap(table)
    body=content_root.find('o:body/o:text',NS)
    # Usuń poprzednią stronę tytułową; zachowaj treść od pierwszego rozdziału.
    for child in list(body):
        if child.tag==q('t','h'):break
        if child.tag!=q('t','sequence-decls'):body.remove(child)
    insert_at=1 if len(body) and body[0].tag==q('t','sequence-decls') else 0
    body.insert(insert_at,table)
    # Writer wymaga akapitu po tabeli przed rozdziałem z podziałem strony.
    gap=E.Element(q('t','p'),{q('t','style-name'):'LabSmall'})
    body.insert(insert_at+1,gap)
    files['styles.xml']=E.tostring(dest_styles,xml_declaration=True,encoding='UTF-8')
