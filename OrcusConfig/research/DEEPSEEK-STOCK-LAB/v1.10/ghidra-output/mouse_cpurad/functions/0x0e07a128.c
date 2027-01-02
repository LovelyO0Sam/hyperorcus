
int FUN_0e07a128(int param_1)

{
  code *UNRECOVERED_JUMPTABLE;
  int iVar1;
  uint uVar2;
  uint *puVar3;
  
  UNRECOVERED_JUMPTABLE = DAT_0e07a130;
  puVar3 = *(uint **)(param_1 + 0x24);
  if (puVar3 != (uint *)0x0) {
    *(undefined1 *)(puVar3 + 1) = 3;
  }
  iVar1 = FUN_0e08125a(param_1);
  if (iVar1 != 0) {
    iVar1 = (*UNRECOVERED_JUMPTABLE)(param_1,3);
    if ((iVar1 < 0) && (iVar1 != -0x86)) {
      return iVar1;
    }
    if (puVar3 == (uint *)0x0) {
                    /* WARNING: Could not recover jumptable at 0x0e0812ac. Too many branches */
                    /* WARNING: Treating indirect jump as call */
      iVar1 = (*UNRECOVERED_JUMPTABLE)(param_1);
      return iVar1;
    }
    *(undefined1 *)(puVar3 + 1) = 1;
    uVar2 = *puVar3;
    if (-1 < (int)(uVar2 << 0x18)) {
      iVar1 = (*UNRECOVERED_JUMPTABLE)(param_1);
      *(char *)(puVar3 + 1) = (char)((uVar2 & 0xff) >> 7);
      return iVar1;
    }
  }
  return 0;
}

