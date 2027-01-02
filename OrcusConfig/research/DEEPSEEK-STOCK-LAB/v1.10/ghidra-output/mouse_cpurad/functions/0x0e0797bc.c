
int FUN_0e0797bc(int param_1)

{
  code *UNRECOVERED_JUMPTABLE;
  int iVar1;
  uint uVar2;
  int iVar3;
  uint *puVar4;
  
  if (*(int *)(*(int *)(param_1 + 4) + 0x10) != 0) {
    iVar3 = *(int *)(param_1 + 4) + 0x10;
    iVar1 = FUN_0e07aecc(iVar3);
    if (iVar1 == 0) {
      iVar1 = FUN_0e07ae28(iVar3,0);
      if (iVar1 != DAT_0e079808) {
        return -5;
      }
      FUN_0e07add0(iVar3,DAT_0e07980c,0);
      FUN_0e075850(0x69,1,0);
    }
  }
  UNRECOVERED_JUMPTABLE = DAT_0e079810;
  puVar4 = *(uint **)(param_1 + 0x24);
  if (puVar4 != (uint *)0x0) {
    *(undefined1 *)(puVar4 + 1) = 3;
  }
  iVar1 = FUN_0e08125a(param_1);
  if (iVar1 != 0) {
    iVar1 = (*UNRECOVERED_JUMPTABLE)(param_1,3);
    if ((iVar1 < 0) && (iVar1 != -0x86)) {
      return iVar1;
    }
    if (puVar4 == (uint *)0x0) {
                    /* WARNING: Could not recover jumptable at 0x0e0812ac. Too many branches */
                    /* WARNING: Treating indirect jump as call */
      iVar1 = (*UNRECOVERED_JUMPTABLE)(param_1);
      return iVar1;
    }
    *(undefined1 *)(puVar4 + 1) = 1;
    uVar2 = *puVar4;
    if (-1 < (int)(uVar2 << 0x18)) {
      iVar1 = (*UNRECOVERED_JUMPTABLE)(param_1);
      *(char *)(puVar4 + 1) = (char)((uVar2 & 0xff) >> 7);
      return iVar1;
    }
  }
  return 0;
}

