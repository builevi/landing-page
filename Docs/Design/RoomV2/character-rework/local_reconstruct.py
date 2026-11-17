"""Free local TripoSR candidate, using the approved image. No remote inference or paid API.
Source: VAST-AI-Research/TripoSR (MIT). CPU extraction uses scikit-image's marching cubes.
This produces an UNAPPROVED authoring PLY, never a Unity/runtime export.
"""
import os,sys,json,time,hashlib,types,argparse
from pathlib import Path
P=Path(__file__).resolve().parent
os.environ.setdefault('HF_HOME','/workspace/models/hf-cache')
os.environ.setdefault('U2NET_HOME','/workspace/models/rembg')
os.environ.setdefault('NUMBA_CACHE_DIR','/workspace/models/numba-cache')
import numpy as np
from PIL import Image
import torch,rembg
from skimage.measure import marching_cubes
def cpu_mc(level,threshold):
 v,f,_,_=marching_cubes(level.detach().cpu().numpy(),level=float(threshold))
 return torch.from_numpy(v[:,[2,1,0]].copy()),torch.from_numpy(f.astype(np.int64).copy())
shim=types.ModuleType('torchmcubes');shim.marching_cubes=cpu_mc;sys.modules['torchmcubes']=shim
sys.path.insert(0,os.environ.get('TRIPOSR_SOURCE','/workspace/tools/TripoSR'))
from tsr.system import TSR
from tsr.utils import remove_background,resize_foreground
parser=argparse.ArgumentParser();parser.add_argument('--prepare-only',action='store_true');parser.add_argument('--resolution',type=int,default=192);args=parser.parse_args()
source=P.parent/'images/character.png';P.mkdir(parents=True,exist_ok=True)
prepared=P/'conditioning.png'
if not prepared.exists():
 print('Preparing approved reference locally',flush=True)
 session=rembg.new_session('u2netp',providers=['CPUExecutionProvider'])
 image=resize_foreground(remove_background(Image.open(source),session),.85)
 rgba=np.array(image).astype(np.float32)/255.;rgb=rgba[:,:,:3]*rgba[:,:,3:4]+(1-rgba[:,:,3:4])*.5
 Image.fromarray((rgb*255).astype(np.uint8)).save(prepared)
 print('Local conditioning saved; original image unchanged',flush=True)
if args.prepare_only:sys.exit(0)
modeldir=Path('/workspace/models/TripoSR');verified=json.loads((modeldir/'verified.json').read_text())
h=hashlib.sha256()
with (modeldir/'model.ckpt').open('rb') as f:
 for block in iter(lambda:f.read(1024*1024),b''):h.update(block)
if h.hexdigest()!=verified['sha256']:raise RuntimeError('Model checksum differs from official verified LFS digest')
torch.set_num_threads(4);torch.set_num_interop_threads(2)
t=time.time();print('Loading verified MIT-licensed TripoSR on CPU',flush=True)
model=TSR.from_pretrained(str(modeldir),config_name='config.yaml',weight_name='model.ckpt');model.eval();model.renderer.set_chunk_size(32768)
print('Model loaded',round(time.time()-t,2),'s',flush=True)
cache=P/'scene-code.pt'
with torch.inference_mode():
 if cache.exists():codes=torch.load(cache,map_location='cpu',weights_only=True)
 else:
  t=time.time();print('Reconstructing from approved reference',flush=True);codes=model([Image.open(prepared).convert('RGB')],device='cpu');torch.save(codes,cache);print('Inference',round(time.time()-t,2),'s',flush=True)
 print('Extracting source mesh at',args.resolution,flush=True);t=time.time();mesh=model.extract_mesh(codes,True,resolution=args.resolution)[0];mesh.fix_normals();out=P/'reconstruction-candidate.ply';mesh.export(str(out));print('Source mesh extracted',round(time.time()-t,2),'s',len(mesh.vertices),'vertices',len(mesh.faces),'triangles',flush=True)
provenance={'method':'Local TripoSR CPU reconstruction, MIT, scikit-image marching cubes','sourceImage':'../images/character.png','sourceSha256':hashlib.sha256(source.read_bytes()).hexdigest(),'codeCommit':'107cefdc244c39106fa830359024f6a2f1c78871','weights':verified,'resolution':args.resolution,'paidCalls':0,'imageUploaded':False,'candidateOnly':True,'runtimeExported':False,'meshSha256':hashlib.sha256(out.read_bytes()).hexdigest(),'vertices':len(mesh.vertices),'triangles':len(mesh.faces),'limitations':['Single image cannot establish unseen facial/profile geometry.','Raw candidate requires likeness and topology review in Blender before acceptance.']}
(P/'provenance.json').write_text(json.dumps(provenance,indent=2)+'\n')
print('LOCAL_CANDIDATE_READY — not approved',flush=True)
