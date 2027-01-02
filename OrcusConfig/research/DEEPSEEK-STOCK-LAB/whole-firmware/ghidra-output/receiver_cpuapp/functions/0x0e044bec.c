
void FUN_0e044bec(int param_1,undefined4 param_2,int param_3,int param_4)

{
  int iVar1;
  int iVar2;
  int iVar3;
  undefined1 unaff_r4;
  int iVar4;
  int unaff_r5;
  int unaff_r6;
  undefined1 unaff_r7;
  code *UNRECOVERED_JUMPTABLE;
  
  iVar1 = *(int *)(param_1 + 0x10);
  *(int *)(unaff_r6 + 0x34) = iVar1;
  *(undefined1 *)(param_4 + 0x11) = unaff_r7;
  *(uint *)(unaff_r6 + 0x34) = (uint)*(byte *)(unaff_r6 + 5);
  *(undefined1 *)(unaff_r6 + 9) = unaff_r4;
  iVar4 = unaff_r5 * 2;
  *(int *)(param_3 + 0x54) = iVar4;
  iVar3 = *(int *)(unaff_r6 + 0x54);
  iVar2 = *(int *)(iVar4 + 0x44);
  *(char *)(iVar1 * 2) = (char)iVar1;
  *(short *)(iVar3 + iVar2) = (short)iVar4;
  *(short *)(iVar4 + iVar1) = (short)iVar1;
                    /* WARNING: Could not recover jumptable at 0x0e044c10. Too many branches */
                    /* WARNING: Treating indirect jump as call */
  (*UNRECOVERED_JUMPTABLE)();
  return;
}

