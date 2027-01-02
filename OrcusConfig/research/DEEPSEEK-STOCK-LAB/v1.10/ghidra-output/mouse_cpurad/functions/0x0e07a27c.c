
int FUN_0e07a27c(int param_1,undefined4 param_2,undefined4 param_3,undefined4 param_4)

{
  code *UNRECOVERED_JUMPTABLE;
  int iVar1;
  int *piVar2;
  uint uVar3;
  undefined4 unaff_r4;
  int iVar4;
  undefined4 unaff_r5;
  uint *puVar5;
  
  FUN_0e075850(0x1c6,1,0);
  FUN_0e07580c(0x1c6);
  iVar4 = *(int *)(param_1 + 4);
  FUN_0e084d4e(*(undefined4 *)(iVar4 + 0xc),1);
  iVar1 = **(int **)(param_1 + 4);
  *(undefined4 *)(iVar1 + 0x524) = *(undefined4 *)(iVar4 + 0x14);
  *(uint *)(iVar1 + 0x56c) =
       (uint)(ushort)(*(ushort *)(iVar4 + 0x1c) | *(ushort *)(iVar4 + 0x1e) |
                      *(ushort *)(iVar4 + 0x20) | *(ushort *)(iVar4 + 0x22)) |
       (uint)(byte)(*(byte *)(iVar4 + 0x19) | *(byte *)(iVar4 + 0x1a) | *(byte *)(iVar4 + 0x18));
  piVar2 = *(int **)(param_1 + 4);
  iVar1 = *piVar2;
  *(undefined4 *)(iVar1 + 0x500) = 8;
  *(int *)(iVar1 + 0x73c) = piVar2[9];
  *(undefined4 *)(iVar1 + 0x740) = 0;
  *(undefined4 *)(iVar1 + 0x50) = 1;
  do {
  } while (*(int *)(iVar1 + 0x168) == 0);
  *(undefined4 *)(iVar1 + 0x168) = 0;
  *(undefined4 *)(iVar1 + 0x54) = 1;
  *(undefined4 *)(iVar1 + 0x304) = 0x4000000;
  do {
  } while (*(int *)(iVar1 + 0x130) == 0);
  *(undefined4 *)(iVar1 + 0x500) = 0;
  UNRECOVERED_JUMPTABLE = DAT_0e07a318;
  puVar5 = *(uint **)(param_1 + 0x24);
  if (puVar5 != (uint *)0x0) {
    param_4 = 3;
    *(undefined1 *)(puVar5 + 1) = 3;
  }
  iVar1 = FUN_0e08125a(param_1,UNRECOVERED_JUMPTABLE,0,param_4,unaff_r4,unaff_r5);
  if (iVar1 != 0) {
    iVar1 = (*UNRECOVERED_JUMPTABLE)(param_1,3);
    if ((iVar1 < 0) && (iVar1 != -0x86)) {
      return iVar1;
    }
    if (puVar5 == (uint *)0x0) {
                    /* WARNING: Could not recover jumptable at 0x0e0812ac. Too many branches */
                    /* WARNING: Treating indirect jump as call */
      iVar1 = (*UNRECOVERED_JUMPTABLE)(param_1);
      return iVar1;
    }
    *(undefined1 *)(puVar5 + 1) = 1;
    uVar3 = *puVar5;
    if (-1 < (int)(uVar3 << 0x18)) {
      iVar1 = (*UNRECOVERED_JUMPTABLE)(param_1);
      *(char *)(puVar5 + 1) = (char)((uVar3 & 0xff) >> 7);
      return iVar1;
    }
  }
  return 0;
}

