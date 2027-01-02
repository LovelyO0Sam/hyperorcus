
void FUN_0e08a5a4(int param_1,undefined4 param_2,int param_3,int param_4)

{
  int iVar1;
  int iVar2;
  undefined1 unaff_r4;
  int iVar3;
  int unaff_r5;
  int iVar4;
  undefined1 unaff_r7;
  code *UNRECOVERED_JUMPTABLE;
  
  iVar1 = param_1 * 2;
  iVar4 = param_1 * 0x20000000;
  *(int *)(iVar4 + 0x34) = iVar1;
  *(undefined1 *)(param_4 + 0x11) = unaff_r7;
  *(uint *)(iVar4 + 0x34) = (uint)*(byte *)(iVar4 + 5);
  *(undefined1 *)(iVar4 + 9) = unaff_r4;
  iVar3 = unaff_r5 * 2;
  *(int *)(param_3 + 0x54) = iVar3;
  iVar2 = *(int *)(iVar4 + 0x54);
  iVar4 = *(int *)(iVar3 + 0x44);
  *(char *)(param_1 * 4) = (char)iVar1;
  *(short *)(iVar2 + iVar4) = (short)iVar3;
  *(short *)(iVar3 + iVar1) = (short)iVar1;
                    /* WARNING: Could not recover jumptable at 0x0e08a5ce. Too many branches */
                    /* WARNING: Treating indirect jump as call */
  (*UNRECOVERED_JUMPTABLE)();
  return;
}

