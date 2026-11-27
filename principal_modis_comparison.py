"""Read-only source audit and reproducible principal-composite/MODIS comparison."""
from pathlib import Path
import os,sys,json,csv,hashlib,argparse
os.environ['GDAL_PAM_ENABLED']='NO'
import numpy as np
import rasterio
from rasterio.warp import reproject,Resampling

def run(root):
 root=Path(root); ras=root/'derived_rasters';out=root/'analysis';out.mkdir(exist_ok=True)
 with rasterio.open(ras/'Severity_composite20m_original.tif') as r:
  cl=r.read(1);pr=r.profile.copy();tr=r.transform;crs=r.crs
 layers=[]
 for name in ['MODIS_BurnDate_Aug2026.tif','MODIS_QA_Aug2026.tif']:
  target=np.full(cl.shape,-9999,dtype='int32')
  with rasterio.open(root/'modis_inputs'/name) as r:
   reproject(rasterio.band(r,1),target,src_transform=r.transform,src_crs=r.crs,src_nodata=r.nodata,dst_transform=tr,dst_crs=crs,dst_nodata=-9999,resampling=Resampling.nearest)
  layers.append(target)
 day,qa=layers;valid=cl>0;pixel_ha=abs(tr.a*tr.e)/10000
 land=(qa>=0)&((qa&1)==1);data=(qa>=0)&((qa&2)==2);full=(qa>=0)&((qa&4)==0)
 # QA special-condition bits 5–7 flag unreliable unburned interpretations.
 special=((qa>>5)&7)==0
 meaningful=(day==0)|((day>=213)&(day<=243))
 good=land&data&full&special&meaningful;support=valid&good
 s=cl>=3;m=(day>=213)&(day<=243)
 tp=int((support&s&m).sum());fp=int((support&s&~m).sum());fn=int((support&~s&m).sum());tn=int((support&~s&~m).sum());n=tp+fp+fn+tn
 oa=(tp+tn)/n;pe=((tp+fp)*(tp+fn)+(fn+tn)*(fp+tn))/n**2
 summary={'pixel_ha':pixel_ha,'principal_classified_ha':float(valid.sum()*pixel_ha),'qa_comparison_support_ha':n*pixel_ha,'excluded_from_classified_ha':float((valid&~good).sum()*pixel_ha),
 'excluded_water_or_invalid_ha':float((valid&~(land&data)).sum()*pixel_ha),'excluded_shortened_ha':float((valid&~full).sum()*pixel_ha),'excluded_special_condition_ha':float((valid&~special).sum()*pixel_ha),
 'optical_burned_on_support_ha':(tp+fp)*pixel_ha,'modis_burned_on_support_ha':(tp+fn)*pixel_ha,'both_ha':tp*pixel_ha,'optical_only_ha':fp*pixel_ha,'modis_only_ha':fn*pixel_ha,'neither_ha':tn*pixel_ha,
 'overall_agreement':oa,'kappa':(oa-pe)/(1-pe),'dice':2*tp/(2*tp+fp+fn),'jaccard':tp/(tp+fp+fn),'optical_burn_inside_modis_fraction':tp/(tp+fp),'modis_burn_inside_optical_fraction':tp/(tp+fn),
 'qa_rules':{'land_bit0':1,'valid_bit1':1,'shortened_mapping_bit2':0,'special_condition_bits5to7':0,'burn_days':[213,243]},
 'scope':'August 2026 MCD64A1 on principal 20 m classified support. Product agreement, not ecological accuracy. Native MODIS support remains approximately 500 m. FirstDay/LastDay layers were not separately available; full-month screening uses QA bit 2.'}
 rows=[]
 for k in range(1,7):
  z=support&(cl==k);count=int(z.sum());rows.append({'class':k,'principal_class_area_ha':float((valid&(cl==k)).sum()*pixel_ha),'qa_support_area_ha':count*pixel_ha,'inside_modis_burned_pct':100*float((z&m).sum())/count})
 for name,rr in [('principal_modis_class_overlap.csv',rows),('principal_modis_burn_dates.csv',[{'doy':int(t),'mapped_ha':float((support&m&(day==t)).sum()*pixel_ha),'percent_modis_burned':100*float((support&m&(day==t)).sum())/(tp+fn)} for t in np.unique(day[support&m])])]:
  with (out/name).open('w',newline='',encoding='utf-8') as f:
   w=csv.DictWriter(f,fieldnames=list(rr[0]));w.writeheader();w.writerows(rr)
 display=np.zeros(cl.shape,dtype='uint8');display[support]=1;display[support&s&~m]=2;display[support&~s&m]=3;display[support&s&m]=4
 pp=pr.copy();pp.update(dtype='uint8',nodata=0,compress='deflate',count=1)
 with rasterio.open(out/'principal_modis_comparison20m.tif','w',**pp) as r:r.write(display,1)
 (out/'principal_modis_summary.json').write_text(json.dumps(summary,indent=2),encoding='utf-8')
 print(json.dumps(summary,indent=2));return summary,rows

if __name__=='__main__':
 ap=argparse.ArgumentParser();ap.add_argument('--package',default=str(Path(__file__).resolve().parents[1]));args=ap.parse_args();run(args.package)
