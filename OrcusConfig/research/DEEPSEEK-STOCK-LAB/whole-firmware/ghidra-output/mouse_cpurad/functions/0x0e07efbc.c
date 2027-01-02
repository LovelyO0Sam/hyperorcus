
void FUN_0e07efbc(void)

{
  char *pcVar1;
  undefined4 *puVar2;
  int iVar3;
  char extraout_r1;
  
  pcVar1 = DAT_0e07f050;
  if (((*DAT_0e07f050 != '\0') && (*DAT_0e07f054 == 0)) && (*DAT_0e07f058 == 0)) {
    if (((*DAT_0e07f05c & 0xf7) != 0xb7) || (*DAT_0e07f060 == '\x01')) {
      if ((code *)*DAT_0e07f06c != (code *)0x0) {
        (*(code *)*DAT_0e07f06c)();
      }
      FUN_0e087d88(DAT_0e07f058,1);
      FUN_0e087d88(DAT_0e07f064,0);
      *pcVar1 = extraout_r1;
      FUN_0e07eeb4();
      return;
    }
    FUN_0e087d88(DAT_0e07f064,1);
    iVar3 = FUN_0e06dc34(0x16,6);
    puVar2 = DAT_0e07f070;
    if (iVar3 == 0) {
      if (1 < (byte)(*DAT_0e07f068 + 1)) {
        *DAT_0e07f068 = 0;
        if ((code *)*puVar2 != (code *)0x0) {
          (*(code *)*puVar2)();
        }
        if ((code *)*DAT_0e07f074 != (code *)0x0) {
          (*(code *)*DAT_0e07f074)();
        }
        FUN_0e087d88(DAT_0e07f064,0);
        return;
      }
      *DAT_0e07f068 = *DAT_0e07f068 + 1;
    }
    else {
      *DAT_0e07f068 = 0;
    }
  }
  return;
}

