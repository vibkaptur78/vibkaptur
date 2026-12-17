import json,os,shutil,sys,time,subprocess,glob
ROOT='/var/www/vibkaptur'; SRC='/root/tortosa_carga'; CID='kronospantortosa'
J=SRC+'/'+CID+'.json'
if not os.path.isfile(J): print('NO HE TOCADO NADA: no encuentro',J,'-> copia antes la carpeta tortosa_carga al servidor'); sys.exit()
try: d=json.load(open(J,encoding='utf-8'))
except Exception as e: print('NO HE TOCADO NADA: el archivo de datos no se puede leer:',e); sys.exit()
if d.get('id')!=CID or not d.get('plants'): print('NO HE TOCADO NADA: el archivo no es el de Kronospan Tortosa'); sys.exit()
if not os.path.isfile(SRC+'/reports/'+CID+'/informe.pdf'): print('NO HE TOCADO NADA: faltan los informes PDF en la carpeta'); sys.exit()
DD=ROOT+'/private/data'; RR=ROOT+'/reports'
if not os.path.isfile(DD+'/kronospan.json'): print('NO HE TOCADO NADA: no encuentro los datos de los otros clientes'); sys.exit()
# 1) copia de seguridad de todo el servidor ANTES del cambio
print('Haciendo copia de seguridad del servidor (puede tardar un minuto)...'); sys.stdout.flush()
antes=set(glob.glob('/root/vibk_backups/*.enc'))
r=subprocess.run(['/root/vibk_backup.sh'],capture_output=True,text=True)
nuevas=sorted(set(glob.glob('/root/vibk_backups/*.enc'))-antes,key=os.path.getmtime)
if r.returncode!=0 or not nuevas:
    print('NO HE TOCADO NADA: la copia de seguridad no se ha podido hacer.',(r.stdout+r.stderr)[-300:]); sys.exit()
bk=nuevas[-1]; print('Copia hecha:',os.path.basename(bk),'(%d MB)'%(os.path.getsize(bk)//1000000))
# 2) alta del cliente nuevo (no se toca ningun otro cliente)
import hashlib
def h(p): return hashlib.md5(open(p,'rb').read()).hexdigest()
hk=h(DD+'/kronospan.json')
st=os.stat(DD+'/kronospan.json'); dst=DD+'/'+CID+'.json'
if os.path.exists(dst):
    b=ROOT+'/private/backups'; os.makedirs(b,exist_ok=True); shutil.copy2(dst,b+'/'+CID+'.'+time.strftime('%Y%m%d-%H%M%S')+'.bak'); print('Ya existia Kronospan Tortosa: copia guardada antes de sustituir')
tmp=dst+'.tmp'; shutil.copyfile(J,tmp); json.load(open(tmp,encoding='utf-8')); os.replace(tmp,dst); os.chown(dst,st.st_uid,st.st_gid); os.chmod(dst,st.st_mode)
rs=os.stat(RR); n=0; base=RR+'/'+CID; os.makedirs(base,exist_ok=True)
for root,ds,fs in os.walk(SRC+'/reports/'+CID):
    rel=os.path.relpath(root,SRC+'/reports/'+CID); t=base if rel=='.' else os.path.join(base,rel); os.makedirs(t,exist_ok=True)
    for f in fs: shutil.copyfile(os.path.join(root,f),os.path.join(t,f)); n+=1
for root,ds,fs in os.walk(base):
    os.chown(root,rs.st_uid,rs.st_gid); os.chmod(root,0o755)
    for f in fs: p=os.path.join(root,f); os.chown(p,rs.st_uid,rs.st_gid); os.chmod(p,0o644)
P=d['plants'][0]
print('KRONOSPAN TORTOSA CARGADO:',sum(len(a['machines']) for a in P['areas']),'maquinas,',n-1,'informes PDF')
for a in P['areas']: print('   %-14s %2d maquinas'%(a['name'],len(a['machines'])))
print('   Burgos (Kronospan) sin cambios:', 'SI' if h(DD+'/kronospan.json')==hk else 'NO -> AVISAR')
# 3) paquete para bajar al PC: la copia de seguridad y los programas actuales (solo codigo, sin datos ni claves)
B='/root/vibk_bajar'; shutil.rmtree(B,ignore_errors=True); os.makedirs(B)
try: os.link(bk,B+'/'+os.path.basename(bk))
except Exception: shutil.copy2(bk,B+'/'+os.path.basename(bk))
subprocess.run(['tar','czf',B+'/vibk_fuentes_'+time.strftime('%Y%m%d')+'.tgz','-C',ROOT,'--exclude=*.key','--exclude=users.php','--exclude=*.log','--exclude=*.json','public/api','scripts','private/vk_comun.php','private/vk_log.php','private/guard.php'],capture_output=True)
print('LISTO PARA BAJAR:',', '.join(sorted(os.listdir(B))))
