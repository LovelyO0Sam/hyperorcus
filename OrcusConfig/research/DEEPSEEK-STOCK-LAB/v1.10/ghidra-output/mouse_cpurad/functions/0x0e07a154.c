
int FUN_0e07a154(int param_1)

{
  code *UNRECOVERED_JUMPTABLE;
  uint uVar1;
  int iVar2;
  uint *puVar3;
  
  FUN_0e075850(0x1a4,1,0);
  iVar2 = *(int *)(param_1 + 4);
  FUN_0e084bca(*(undefined4 *)(iVar2 + 0x38),1);
  iVar2 = FUN_0e07b424(iVar2,iVar2 + 8,DAT_0e07a194,*(undefined4 *)(param_1 + 0x10));
  UNRECOVERED_JUMPTABLE = DAT_0e07a19c;
  if (iVar2 != DAT_0e07a198) {
    return -0x10;
  }
  puVar3 = *(uint **)(param_1 + 0x24);
  if (puVar3 != (uint *)0x0) {
    *(undefined1 *)(puVar3 + 1) = 3;
  }
  iVar2 = FUN_0e08125a(param_1);
  if (iVar2 != 0) {
    iVar2 = (*UNRECOVERED_JUMPTABLE)(param_1,3);
    if ((iVar2 < 0) && (iVar2 != -0x86)) {
      return iVar2;
    }
    if (puVar3 == (uint *)0x0) {
                    /* WARNING: Could not recover jumptable at 0x0e0812ac. Too many branches */
                    /* WARNING: Treating indirect jump as call */
      iVar2 = (*UNRECOVERED_JUMPTABLE)(param_1);
      return iVar2;
    }
    *(undefined1 *)(puVar3 + 1) = 1;
    uVar1 = *puVar3;
    if (-1 < (int)(uVar1 << 0x18)) {
      iVar2 = (*UNRECOVERED_JUMPTABLE)(param_1);
      *(char *)(puVar3 + 1) = (char)((uVar1 & 0xff) >> 7);
      return iVar2;
    }
  }
  return 0;
}

