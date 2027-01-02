
undefined4 FUN_230020c4(void)

{
  if (*DAT_230020ec == '\0') {
    if (*(uint *)(DAT_230020e8 + 0x54c) <= (uint)*DAT_230020f0) {
      return 1;
    }
  }
  else {
    *DAT_230020ec = '\0';
  }
  return 2;
}

