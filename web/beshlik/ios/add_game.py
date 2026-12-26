"""add_game.py <shell.ipa> <match.html> <out.ipa> : puts the real game into the app built on GitHub's Mac"""
import sys,zipfile
a,g,o=sys.argv[1:]; A='Payload/RivalBall.app/game.html'; z=zipfile.ZipFile(a); assert A in z.namelist()
with zipfile.ZipFile(o,'w',zipfile.ZIP_DEFLATED,compresslevel=9) as w:
    for i in z.infolist(): w.writestr(i,open(g,'rb').read() if i.filename==A else z.read(i),zipfile.ZIP_DEFLATED if not i.is_dir() else zipfile.ZIP_STORED)
print('ok')
