import time,w167_diag as d,panel210 as p
for i in range(60):
 if not d.find_mouse():
  try:print(p.perform('relay'));break
  except Exception as exc:
   if i%8==0:print(exc)
 time.sleep(1)
else:raise SystemExit(1)
