
/* WARNING: Control flow encountered bad instruction data */
/* WARNING: Globals starting with '_' overlap smaller symbols at the same address */

void FUN_0e08a5ea(int param_1,undefined4 param_2,undefined4 param_3,int param_4)

{
  undefined4 uVar1;
  int iVar2;
  int iVar3;
  int iVar4;
  int iVar5;
  int unaff_r5;
  int iVar6;
  int *unaff_r6;
  int iVar7;
  code *UNRECOVERED_JUMPTABLE;
  int *unaff_r9;
  
  *(int *)(param_1 * 2) = param_1;
  *(char *)(param_4 + *(char *)(param_1 + unaff_r5)) = (char)param_1;
  uVar1 = _DAT_000000bd;
  *(int **)(unaff_r5 + 0x54) = unaff_r6;
  iVar3 = *unaff_r6;
  iVar4 = unaff_r6[2];
  iVar7 = unaff_r6[4];
  if (unaff_r9 <= unaff_r6) {
    *(ushort *)(unaff_r6[3] * -0x80000000 + 8) = (ushort)*(byte *)(unaff_r6[3] * -0x80000000 + 0x14)
    ;
                    /* WARNING: Bad instruction - Truncating control flow here */
    halt_baddata();
  }
  iVar2 = iVar3 * 2;
  iVar6 = iVar3 * 0x20000000;
  *(int *)(iVar6 + 0x34) = iVar2;
  *(char *)(param_4 + 0x11) = (char)iVar7;
  *(uint *)(iVar6 + 0x34) = (uint)*(byte *)(iVar6 + 5);
  *(char *)(iVar6 + 9) = (char)uVar1;
  iVar5 = unaff_r5 * 2;
  *(int *)(iVar4 + 0x54) = iVar5;
  iVar7 = *(int *)(iVar6 + 0x54);
  iVar4 = *(int *)(iVar5 + 0x44);
  *(char *)(iVar3 * 4) = (char)iVar2;
  *(short *)(iVar7 + iVar4) = (short)iVar5;
  *(short *)(iVar5 + iVar2) = (short)iVar2;
                    /* WARNING: Could not recover jumptable at 0x0e08a5ce. Too many branches */
                    /* WARNING: Treating indirect jump as call */
  (*UNRECOVERED_JUMPTABLE)();
  return;
}

