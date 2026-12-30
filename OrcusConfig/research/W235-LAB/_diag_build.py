import hashlib
import test235 as t
for i in range(8):
    try:
        b,im=t.B.build()
        print(i, hex(b.symbols['motion_watch']), hashlib.sha256(b.image.data).hexdigest()[:12])
    except Exception as e:
        print(i,'ERR',str(e)[:160])
