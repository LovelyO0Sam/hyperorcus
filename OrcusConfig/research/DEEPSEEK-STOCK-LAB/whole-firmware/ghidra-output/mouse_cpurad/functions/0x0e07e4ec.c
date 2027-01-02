
undefined4 FUN_0e07e4ec(int param_1)

{
  if (*(ushort *)(param_1 + 0xe) < 0x80) {
    if (*DAT_0e07e51c == 0) {
      return 0;
    }
    if ((*DAT_0e07e520 <= (int)*(char *)(param_1 + 0xe)) && ((*(byte *)(param_1 + 0xd) & 0x1f) == 0)
       ) {
      if (param_1 == DAT_0e07e524) {
        return 0;
      }
      return 1;
    }
  }
  return 0;
}

