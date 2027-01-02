
/* WARNING: Control flow encountered bad instruction data */
/* WARNING: Globals starting with '_' overlap smaller symbols at the same address */

void FUN_0e08a5d2(int param_1)

{
  byte bVar1;
  char cVar2;
  undefined4 uVar3;
  int iVar4;
  int iVar5;
  int iVar6;
  uint uVar7;
  int iVar8;
  int unaff_r5;
  int iVar9;
  int *unaff_r6;
  undefined1 unaff_r7;
  int iVar10;
  code *UNRECOVERED_JUMPTABLE;
  int *unaff_r9;
  
  bVar1 = *(byte *)((int)unaff_r6 + 5);
  uVar7 = (uint)bVar1;
  *(byte *)((int)unaff_r6 + 0x1d) = bVar1;
  *(undefined1 *)(unaff_r5 + 9) = unaff_r7;
  *(byte *)(unaff_r5 + 5) = bVar1;
  *(int *)(param_1 * 2) = param_1;
  cVar2 = *(char *)(param_1 + unaff_r5);
  *(char *)(uVar7 + (int)cVar2) = (char)param_1;
  *(int *)(cVar2 + 0x14) = unaff_r5;
  uRam00000092 = 0x49;
  *(undefined1 *)(uVar7 + (int)*(char *)(unaff_r5 + 0x49)) = 0x49;
  uVar3 = _DAT_000000bd;
  *(int **)(unaff_r5 + 0x54) = unaff_r6;
  iVar5 = *unaff_r6;
  iVar6 = unaff_r6[2];
  iVar10 = unaff_r6[4];
  if (unaff_r9 <= unaff_r6) {
    *(ushort *)(unaff_r6[3] * -0x80000000 + 8) = (ushort)*(byte *)(unaff_r6[3] * -0x80000000 + 0x14)
    ;
                    /* WARNING: Bad instruction - Truncating control flow here */
    halt_baddata();
  }
  iVar4 = iVar5 * 2;
  iVar9 = iVar5 * 0x20000000;
  *(int *)(iVar9 + 0x34) = iVar4;
  *(char *)(uVar7 + 0x11) = (char)iVar10;
  *(uint *)(iVar9 + 0x34) = (uint)*(byte *)(iVar9 + 5);
  *(char *)(iVar9 + 9) = (char)uVar3;
  iVar8 = unaff_r5 * 2;
  *(int *)(iVar6 + 0x54) = iVar8;
  iVar10 = *(int *)(iVar9 + 0x54);
  iVar6 = *(int *)(iVar8 + 0x44);
  *(char *)(iVar5 * 4) = (char)iVar4;
  *(short *)(iVar10 + iVar6) = (short)iVar8;
  *(short *)(iVar8 + iVar4) = (short)iVar4;
                    /* WARNING: Could not recover jumptable at 0x0e08a5ce. Too many branches */
                    /* WARNING: Treating indirect jump as call */
  (*UNRECOVERED_JUMPTABLE)();
  return;
}

