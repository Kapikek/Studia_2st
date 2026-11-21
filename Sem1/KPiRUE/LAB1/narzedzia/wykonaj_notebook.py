"""Wykonaj komórki notebooka kolejno i zachowaj rzeczywiste wydruki i wykresy."""
from pathlib import Path
import os, json, io, contextlib, base64, traceback, platform
BASE=Path(__file__).resolve().parents[1]
os.chdir(BASE)
os.environ.setdefault('MPLBACKEND','Agg')
import matplotlib.pyplot as plt
path=BASE/'KPiRUE_lab1.ipynb'
nb=json.loads(path.read_text())
ns={'__name__':'__main__'}
count=0
for idx,cell in enumerate(nb['cells']):
    if cell['cell_type']!='code':continue
    count+=1;outputs=[];out=io.StringIO()
    def show(*args,**kwargs):
        data=io.BytesIO();plt.gcf().savefig(data,format='png',dpi=120,bbox_inches='tight')
        outputs.append({'output_type':'display_data','data':{'image/png':base64.b64encode(data.getvalue()).decode()},'metadata':{}})
    plt.show=show
    try:
        with contextlib.redirect_stdout(out),contextlib.redirect_stderr(out):
            exec(compile(''.join(cell['source']),f'notebook_cell_{idx}','exec'),ns)
    except Exception:
        print(out.getvalue());traceback.print_exc();raise
    if out.getvalue():outputs.insert(0,{'output_type':'stream','name':'stdout','text':out.getvalue().splitlines(True)})
    cell['outputs']=outputs;cell['execution_count']=count
    print(f'Komórka {idx}: OK',flush=True)
nb['metadata']['language_info']['version'] = platform.python_version()
path.write_text(json.dumps(nb,ensure_ascii=False,indent=1)+'\n')
# Eksport czytelnego kodu do załącznika.
py='''# KPiRUE LAB1 — kod wyeksportowany z notebooka\n'''
for c in nb['cells']:
    if c['cell_type']=='code':py+='\n# %%\n'+''.join(c['source'])+'\n'
(BASE/'KPiRUE_lab1.py').write_text(py)
