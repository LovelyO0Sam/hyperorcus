
void FUN_0e07eff4(void)

{
  char *pcVar1;
  undefined4 *puVar2;
  int iVar3;
  char extraout_r1;
  
  pcVar1 = DAT_0e07f088;
  if (((*DAT_0e07f088 != '\0') && (*DAT_0e07f08c == 0)) && (*DAT_0e07f090 == 0)) {
    if (((*DAT_0e07f094 & 0xf7) != 0xb7) || (*DAT_0e07f098 == '\x01')) {
      if ((code *)*DAT_0e07f0a4 != (code *)0x0) {
        (*(code *)*DAT_0e07f0a4)();
      }
      FUN_0e087df4(DAT_0e07f090,1);
      FUN_0e087df4(DAT_0e07f09c,0);
      *pcVar1 = extraout_r1;
      FUN_0e07eeec();
      return;
    }
    FUN_0e087df4(DAT_0e07f09c,1);
    iVar3 = FUN_0e06dc58(0x16,6);
    puVar2 = DAT_0e07f0a8;
    if (iVar3 == 0) {
      if (1 < (byte)(*DAT_0e07f0a0 + 1)) {
        *DAT_0e07f0a0 = 0;
        if ((code *)*puVar2 != (code *)0x0) {
          (*(code *)*puVar2)();
        }
        if ((code *)*DAT_0e07f0ac != (code *)0x0) {
          (*(code *)*DAT_0e07f0ac)();
        }
        FUN_0e087df4(DAT_0e07f09c,0);
        return;
      }
      *DAT_0e07f0a0 = *DAT_0e07f0a0 + 1;
    }
    else {
      *DAT_0e07f0a0 = 0;
    }
  }
  return;
}

