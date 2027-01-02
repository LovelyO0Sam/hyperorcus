import io

p = r'D:\code\ViperV4Pro-OpenConfig\OrcusConfig\h20-driver\SensorLockPage.cs'
s = io.open(p, encoding='utf-8').read()
old = ("                } else if (z.Schema==0x233) {")
new = ("                if (z.Schema==0x23E && z.Words.Length==13) {\n"
       "                    int streak=(int)((uint)z.Words[12]&0xffff);\n"
       "                    rStats.Text+=\"\\nW250 停滞看门狗: \"+(streak==0 ? \"正常（未检测到传感器停滞）\" :\n"
       "                        \"停滞 \"+streak+\"×16 tick，已自动回退连续模式\");\n"
       "                } else if (z.Schema==0x233) {")
assert old in s
s = s.replace(old, new, 1)
io.open(p, 'w', encoding='utf-8').write(s)
print('watchdog display added')
