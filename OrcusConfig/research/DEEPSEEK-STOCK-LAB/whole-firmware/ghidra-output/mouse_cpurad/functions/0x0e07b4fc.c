
void FUN_0e07b4fc(void)

{
  undefined4 *puVar1;
  int iVar2;
  code *UNRECOVERED_JUMPTABLE;
  
  iVar2 = FUN_0e085088(DAT_0e07b56c,0xb2);
  if (((iVar2 << 0x1b < 0) && ((int)(DAT_0e07b570[3] << 0x1d) < 0)) &&
     ((code *)*DAT_0e07b570 != (code *)0x0)) {
    (*(code *)*DAT_0e07b570)(1,DAT_0e07b570[1]);
  }
  if (((iVar2 << 0x1a < 0) && ((int)(DAT_0e07b570[3] << 0x1c) < 0)) &&
     ((code *)*DAT_0e07b570 != (code *)0x0)) {
    (*(code *)*DAT_0e07b570)(2,DAT_0e07b570[1]);
  }
  if (iVar2 << 0x18 < 0) {
    if (((DAT_0e07b570[3] & 0x10) == 0) && ((code *)*DAT_0e07b570 != (code *)0x0)) {
      (*(code *)*DAT_0e07b570)(0,DAT_0e07b570[1]);
    }
  }
  if (iVar2 << 0x1e < 0) {
    *(undefined4 *)(DAT_0e07b56c + 0x500) = 0;
    puVar1 = DAT_0e07b570;
    *(undefined1 *)(DAT_0e07b570 + 2) = 1;
    UNRECOVERED_JUMPTABLE = (code *)*puVar1;
    if (UNRECOVERED_JUMPTABLE != (code *)0x0) {
                    /* WARNING: Could not recover jumptable at 0x0e07b568. Too many branches */
                    /* WARNING: Treating indirect jump as call */
      (*UNRECOVERED_JUMPTABLE)(3,puVar1[1]);
      return;
    }
  }
  return;
}

