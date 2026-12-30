# extract zstd (method 93) entries from a PCSX2 savestate: p2sx.py state.p2s outdir [names...]
import zipfile,struct,subprocess,sys,os
p,out=sys.argv[1],sys.argv[2]; names=sys.argv[3:]
z=zipfile.ZipFile(p); f=open(p,'rb')
for i in z.infolist():
    if names and i.filename not in names: continue
    f.seek(i.header_offset); h=f.read(30)
    n,e=struct.unpack_from('<HH',h,26)
    f.seek(i.header_offset+30+n+e); raw=f.read(i.compress_size)
    data=raw if i.compress_type==0 else subprocess.run(['zstd','-dc'],input=raw,capture_output=True,check=True).stdout
    open(os.path.join(out,i.filename),'wb').write(data)
