
undefined4 FUN_0e0bc47c(int param_1)

{
  if (*(ushort *)(param_1 + 0xe) < 0x80) {
    if (*DAT_0e0bc4ac == 0) {
      return 0;
    }
    if ((*DAT_0e0bc4b0 <= (int)*(char *)(param_1 + 0xe)) && ((*(byte *)(param_1 + 0xd) & 0x1f) == 0)
       ) {
      if (param_1 == DAT_0e0bc4b4) {
        return 0;
      }
      return 1;
    }
  }
  return 0;
}

