import csv,json
from pathlib import Path
import numpy as np
from scipy.interpolate import RegularGridInterpolator
run=Path(r'D:\sim_runs\T077\pe2_thin_G0wr_r25\it12'); prev=Path(r'D:\sim_runs\T077\pe2_thin_G0wr\it11')
meta=json.loads((run/'source'/'source_meta.json').read_text(encoding='utf-8')); pm=json.loads((prev/'source'/'source_meta.json').read_text(encoding='utf-8'))
with (run/'budget.csv').open(newline='') as f: final=list(csv.DictReader(f))[-1]
fb=np.load(run/'surface_transmission.npz'); p=np.load(prev/'source'/'target_source.npz'); tg=np.asarray(p['t']); rg=np.asarray(p['r']); tt,rr=np.meshgrid(tg,rg,indexing='ij'); pts=np.stack([tt,np.maximum(rr,rg[0])],-1)
new=RegularGridInterpolator((fb['t'],fb['r']),fb['trans'],bounds_error=False,fill_value=1.0)(pts); old=np.asarray(p['trans_used'],float); tau=float(np.linalg.norm(new-old)/max(np.linalg.norm(new),1e-300))
oldm=float(pm['vaporised_mass_kg'])+float(pm.get('pe_mass_kg',0)); mass=float(meta['vaporised_mass_kg'])+float(meta.get('pe_mass_kg',0)); h=float(final['E_targ_abs']); tar=float(meta['budget_J']['abs'])
e={'iteration':12,'run_dir':str(run),'returncode':0,'t_ns':float(final['t_ns']),'target_abs_J':tar,'hydro_E_targ_abs_J':h,'abs_diff_pct':100*(h/tar-1),'total_source_mass_kg':mass,'mass_change_pct':100*(mass/oldm-1),'pe_target_kg':float(meta.get('pe_mass_kg',0)),'M_pe_pluto_kg':float(final.get('M_pe',0)),'M_pe_suppressed_kg':float(final.get('M_pe_suppressed',0)),'pe_blocked_J':float(meta['budget_J'].get('pe_blocked',0)),'pwall_rel_l2':float(meta.get('pwall_rel_l2',float('nan'))),'tau_rel_l2':tau,'pwall_max_diff_Pa':meta.get('pwall_max_diff_Pa'),'passes':abs(h/tar-1)<.05 and abs(mass/oldm-1)<.10 and float(meta.get('pwall_rel_l2',1))<.10 and tau<.10,'E_gas_abs_over_E_inc':float(final['E_gas_abs'])/float(final['E_inc']),'picard_relax':0.25}
out=Path(__file__).parent/'it12b'/'convergence_check.json'; out.parent.mkdir(parents=True,exist_ok=True); out.write_text(json.dumps([e],indent=2)+'\n',encoding='utf-8'); print(json.dumps(e,indent=2))
