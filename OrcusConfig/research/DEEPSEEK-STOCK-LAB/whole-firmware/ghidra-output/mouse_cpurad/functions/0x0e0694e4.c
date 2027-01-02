
undefined4 FUN_0e0694e4(void)

{
  if (*DAT_0e069510 == '\0') {
    if (*DAT_0e069514 < 0x10) {
      *DAT_0e069514 = *DAT_0e069514 + 1;
    }
  }
  else {
    if (*DAT_0e069510 != '\x02') {
      return 0;
    }
    *DAT_0e069510 = '\x03';
  }
  FUN_0e07d750(DAT_0e069518);
  return 0;
}

