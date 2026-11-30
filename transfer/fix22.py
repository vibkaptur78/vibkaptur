import json,os,shutil,sys,time
ROOT='/var/www/vibkaptur'; SRC='/root/relsum_carga'
if len(sys.argv)>2: ROOT,SRC=sys.argv[1],sys.argv[2]
J=SRC+'/relsum.json'
if not os.path.isfile(J): print('NO ENCUENTRO',J,'-> copia antes la carpeta relsum_carga al servidor'); sys.exit()
try: d=json.load(open(J,encoding='utf-8'))
except Exception as e: print('NO HE TOCADO NADA: relsum.json no se puede leer:',e); sys.exit()
if d.get('id')!='relsum' or not d.get('plants'): print('NO HE TOCADO NADA: el archivo no es el de Relsum'); sys.exit()
DD=ROOT+'/private/data'; RR=ROOT+'/reports'
ref=[f for f in sorted(os.listdir(DD)) if f.endswith('.json') and f!='relsum.json']
if not ref: print('NO HE TOCADO NADA: no encuentro los datos de los otros clientes'); sys.exit()
st=os.stat(os.path.join(DD,ref[0]))
dst=DD+'/relsum.json'
if os.path.exists(dst):
    b=ROOT+'/private/backups'; os.makedirs(b,exist_ok=True); shutil.copy2(dst,b+'/relsum.'+time.strftime('%Y%m%d-%H%M%S')+'.bak'); print('Ya existia Relsum: copia guardada antes de sustituir')
tmp=dst+'.tmp'; shutil.copyfile(J,tmp); json.load(open(tmp,encoding='utf-8')); os.replace(tmp,dst); os.chown(dst,st.st_uid,st.st_gid); os.chmod(dst,st.st_mode)
rs=os.stat(RR); n=0
base=RR+'/relsum'; os.makedirs(base,exist_ok=True)
for root,ds,fs in os.walk(SRC+'/reports'):
    rel=os.path.relpath(root,SRC+'/reports'); t=base if rel=='.' else os.path.join(base,rel); os.makedirs(t,exist_ok=True)
    for f in fs: shutil.copyfile(os.path.join(root,f),os.path.join(t,f)); n+=1
for root,ds,fs in os.walk(base):
    os.chown(root,rs.st_uid,rs.st_gid); os.chmod(root,0o755)
    for f in fs: p=os.path.join(root,f); os.chown(p,rs.st_uid,rs.st_gid); os.chmod(p,0o644)
print('RELSUM CARGADO:',len(d['plants']),'plantas,',sum(len(a['machines']) for p in d['plants'] for a in p['areas']),'maquinas,',n,'archivos de informes')
for p in d['plants']:
    q=''
    try: q=open(os.path.join(base,p['id'],'periodo.txt')).read().strip()
    except Exception: pass
    print('   %-26s %2d maquinas | informe PDF: %s'%(p['name'],sum(len(a['machines']) for a in p['areas']),q or 'no hay'))
