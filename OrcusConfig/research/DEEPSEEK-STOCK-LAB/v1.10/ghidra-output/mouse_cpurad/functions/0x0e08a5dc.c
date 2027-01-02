
/* WARNING: Control flow encountered bad instruction data */
/* WARNING: Globals starting with '_' overlap smaller symbols at the same address */

void FUN_0e08a5dc(int param_1,undefined4 param_2,undefined4 param_3,int param_4)

{
  char cVar1;
  undefined4 uVar2;
  int iVar3;
  int iVar4;
  int iVar5;
  int iVar6;
  int unaff_r5;
  int iVar7;
  int *unaff_r6;
  int iVar8;
  code *UNRECOVERED_JUMPTABLE;
  int *unaff_r9;
  
  *(int *)(param_1 * 2) = param_1;
  cVar1 = *(char *)(param_1 + unaff_r5);
  *(char *)(param_4 + cVar1) = (char)param_1;
  *(int *)(cVar1 + 0x14) = unaff_r5;
  uRam00000092 = 0x49;
  *(undefined1 *)(param_4 + *(char *)(unaff_r5 + 0x49)) = 0x49;
  uVar2 = _DAT_000000bd;
  *(int **)(unaff_r5 + 0x54) = unaff_r6;
  iVar4 = *unaff_r6;
  iVar5 = unaff_r6[2];
  iVar8 = unaff_r6[4];
  if (unaff_r9 <= unaff_r6) {
    *(ushort *)(unaff_r6[3] * -0x80000000 + 8) = (ushort)*(byte *)(unaff_r6[3] * -0x80000000 + 0x14)
    ;
                    /* WARNING: Bad instruction - Truncating control flow here */
    halt_baddata();
  }
  iVar3 = iVar4 * 2;
  iVar7 = iVar4 * 0x20000000;
  *(int *)(iVar7 + 0x34) = iVar3;
  *(char *)(param_4 + 0x11) = (char)iVar8;
  *(uint *)(iVar7 + 0x34) = (uint)*(byte *)(iVar7 + 5);
  *(char *)(iVar7 + 9) = (char)uVar2;
  iVar6 = unaff_r5 * 2;
  *(int *)(iVar5 + 0x54) = iVar6;
  iVar8 = *(int *)(iVar7 + 0x54);
  iVar5 = *(int *)(iVar6 + 0x44);
  *(char *)(iVar4 * 4) = (char)iVar3;
  *(short *)(iVar8 + iVar5) = (short)iVar6;
  *(short *)(iVar6 + iVar3) = (short)iVar3;
                    /* WARNING: Could not recover jumptable at 0x0e08a5ce. Too many branches */
                    /* WARNING: Treating indirect jump as call */
  (*UNRECOVERED_JUMPTABLE)();
  return;
}

