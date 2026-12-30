import time,w167_diag as d,panel210 as p
for i in range(90):
 if d.find_mouse():
  try:
   m=d.Mouse()
   try:w=d.read(m,7)
   finally:m.close()
   if w[0]&255==3:
    print(p.perform('wired'));break
  except Exception as ex:print(ex)
 time.sleep(.5)
else:raise SystemExit(1)
