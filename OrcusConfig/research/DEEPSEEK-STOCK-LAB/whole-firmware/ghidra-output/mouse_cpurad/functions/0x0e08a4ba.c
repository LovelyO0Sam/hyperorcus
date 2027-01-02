
void FUN_0e08a4ba(int param_1,undefined4 param_2,int param_3,int param_4)

{
  int iVar1;
  int iVar2;
  undefined1 unaff_r4;
  int iVar3;
  int unaff_r5;
  int unaff_r6;
  undefined1 unaff_r7;
  code *UNRECOVERED_JUMPTABLE;
  
  *(int *)(unaff_r6 + 0x34) = param_1;
  *(undefined1 *)(param_4 + 0x11) = unaff_r7;
  *(uint *)(unaff_r6 + 0x34) = (uint)*(byte *)(unaff_r6 + 5);
  *(undefined1 *)(unaff_r6 + 9) = unaff_r4;
  iVar3 = unaff_r5 * 2;
  *(int *)(param_3 + 0x54) = iVar3;
  iVar2 = *(int *)(unaff_r6 + 0x54);
  iVar1 = *(int *)(iVar3 + 0x44);
  *(char *)(param_1 * 2) = (char)param_1;
  *(short *)(iVar2 + iVar1) = (short)iVar3;
  *(short *)(iVar3 + param_1) = (short)param_1;
                    /* WARNING: Could not recover jumptable at 0x0e08a4de. Too many branches */
                    /* WARNING: Treating indirect jump as call */
  (*UNRECOVERED_JUMPTABLE)();
  return;
}

