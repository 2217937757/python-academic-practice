# -*- coding: utf-8 -*-
"""构建方案：先把项目复制到纯英文临时路径，构建后再把 APK 拷回。"""
import os, subprocess, shutil, glob

SRC_BASE = r'D:\study_hz\Python随堂练 · 学业水平练习\android_app'
WORK = r'C:\build_xuetong'          # 纯英文路径
BT = r'C:\Users\X\AppData\Local\Android\Sdk\build-tools\36.1.0'
PLATFORM = r'C:\Users\X\AppData\Local\Android\Sdk\platforms\android-36'
JAVA = r'C:\Program Files\Java\jdk-17'

def run(cmd, label, cwd=None):
    print('\n===', label, '===')
    r = subprocess.run(cmd, capture_output=True, text=True, encoding='utf-8', errors='replace', cwd=cwd)
    if r.stdout: print(r.stdout[:1500])
    if r.returncode != 0:
        print('STDERR:', r.stderr[:2500])
        raise SystemExit(f'FAILED {label} code={r.returncode}')

# 1. 复制项目到英文路径
if os.path.exists(WORK): shutil.rmtree(WORK)
shutil.copytree(SRC_BASE, WORK, ignore=shutil.ignore_patterns('build','*.apk','*.jks','build*.ps1','build.bat','build.py','build_en.py'))
SRC = os.path.join(WORK, 'app', 'src', 'main')
OUT = os.path.join(WORK, 'build')
OBJ = os.path.join(OUT,'obj'); DEX = os.path.join(OUT,'dex'); CLS = os.path.join(OUT,'classes')
for d in [OUT,OBJ,DEX,CLS]: os.makedirs(d, exist_ok=True)

run([os.path.join(BT,'aapt2.exe'),'compile','--dir',os.path.join(SRC,'res'),'-o',os.path.join(OUT,'res.zip')], 'aapt2 compile')
run([os.path.join(BT,'aapt2.exe'),'link','-o',os.path.join(OUT,'base.apk'),
     '-I',os.path.join(PLATFORM,'android.jar'),'--manifest',os.path.join(SRC,'AndroidManifest.xml'),
     '-A',os.path.join(SRC,'assets'),'--java',OBJ,'--min-sdk-version','21',
     '--target-sdk-version','35',os.path.join(OUT,'res.zip')], 'aapt2 link')

srcs = glob.glob(os.path.join(SRC,'java','**','*.java'), recursive=True) + glob.glob(os.path.join(OBJ,'**','*.java'), recursive=True)
run([os.path.join(JAVA,'bin','javac.exe'),'-encoding','UTF-8','-source','8','-target','8',
     '-cp',os.path.join(PLATFORM,'android.jar'),'-d',CLS]+srcs, 'javac')

classes = glob.glob(os.path.join(CLS,'**','*.class'), recursive=True)
run([os.path.join(JAVA,'bin','java.exe'),'-cp',os.path.join(BT,'lib','d8.jar'),'com.android.tools.r8.D8',
     '--lib',os.path.join(PLATFORM,'android.jar'),'--min-api','21','--output',DEX]+classes, 'd8')

run([os.path.join(JAVA,'bin','jar.exe'),'uf','base.apk','-C',DEX,'classes.dex'], 'merge dex', cwd=OUT)
run([os.path.join(BT,'zipalign.exe'),'-f','-p','4',os.path.join(OUT,'base.apk'),os.path.join(OUT,'aligned.apk')], 'zipalign')

JKS = os.path.join(WORK,'xuetong.jks')
if not os.path.exists(JKS):
    run([os.path.join(JAVA,'bin','keytool.exe'),'-genkeypair','-v','-keystore',JKS,'-alias','xuetong',
         '-keyalg','RSA','-keysize','2048','-validity','10000','-storepass','123456','-keypass','123456',
         '-dname','CN=Xuetong, OU=Study, O=Personal, L=China, C=CN'], 'keytool')

APK = os.path.join(WORK,'xuetong.apk')
run([os.path.join(JAVA,'bin','java.exe'),'-jar',os.path.join(BT,'lib','apksigner.jar'),'sign',
     '--ks',JKS,'--ks-key-alias','xuetong','--ks-pass','pass:123456','--key-pass','pass:123456',
     '--out',APK,os.path.join(OUT,'aligned.apk')], 'apksigner sign')
run([os.path.join(JAVA,'bin','java.exe'),'-jar',os.path.join(BT,'lib','apksigner.jar'),'verify','--print-certs',APK], 'verify')

# 拷回中文项目目录
final = os.path.join(SRC_BASE,'xuetong.apk')
shutil.copyfile(APK, final)
print(f'\nSUCCESS! APK: {final} ({os.path.getsize(final)/(1024*1024):.2f} MB)')
