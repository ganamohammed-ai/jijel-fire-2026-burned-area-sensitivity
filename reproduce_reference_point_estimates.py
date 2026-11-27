from pathlib import Path
import csv,json,argparse
import numpy as np
from reference_workbook import read_sheet

def run(root):
 root=Path(root)
 rows=read_sheet(root/'reference_data/Jijel_Validation_Complete_v20.xlsx','Points')
 with (root/'reference_data/reference_counts_by_stratum.csv').open(encoding='utf-8-sig') as f:areas={int(r['sampling_stratum']):float(r['population_ha']) for r in csv.DictReader(f)}
 assert len(rows)==286 and len({r['Site_ID'] for r in rows})==286
 matrix=np.zeros((2,2));matrix_all=np.zeros((2,2));area=0
 for h,A in areas.items():
  g=[r for r in rows if int(r['sampling_stratum'])==h];n=len(g);y=np.array([int(r['reference_burned_any']) for r in g]);area+=A*y.mean()
  for r,z in zip(g,y):
   pred=int(int(r['map_class_composite20m'])>=3)
   if h!=0:matrix[pred,z]+=A/n
   matrix_all[pred,z]+=A/n
 g=[r for r in rows if r['dNBR_composite20m'] not in ('','nan')]
 n={h:sum(int(r['sampling_stratum'])==h for r in g) for h in areas}
 y=np.array([int(r['reference_burned_any']) for r in g]);s=np.array([float(r['dNBR_composite20m']) for r in g]);w=np.array([areas[int(r['sampling_stratum'])]/n[int(r['sampling_stratum'])] for r in g]);p=y==1;m=y==0
 auc=float((((s[p,None]>s[m])+0.5*(s[p,None]==s[m]))*w[p,None]*w[m]).sum()/(w[p].sum()*w[m].sum()))
 result={'retained_n':len(rows),'classified_n':len(g),'reference_burned_area_ha':float(area),'OA':float(np.trace(matrix)/matrix.sum()),'UA':float(matrix[1,1]/matrix[1].sum()),'PA_classified':float(matrix[1,1]/matrix[:,1].sum()),'PA_unknown_as_omission':float(matrix_all[1,1]/matrix_all[:,1].sum()),'AUC':auc,'scope':'Point estimates from supplied reference labels. No new labels or visits generated.'}
 assert abs(area-87258.9493015873)<1e-7 and abs(auc-.881004569465411)<1e-10
 (root/'analysis/reference_reproduction.json').write_text(json.dumps(result,indent=2),encoding='utf-8');print(json.dumps(result,indent=2));return result

if __name__=='__main__':
 a=argparse.ArgumentParser();a.add_argument('--package',default=str(Path(__file__).resolve().parents[1]));run(a.parse_args().package)
