
/* WARNING: Globals starting with '_' overlap smaller symbols at the same address */

void FUN_0e08a588(int param_1,undefined4 param_2,int param_3,int param_4)

{
  int unaff_r4;
  undefined2 *puVar1;
  int unaff_r5;
  uint unaff_r7;
  code *UNRECOVERED_JUMPTABLE;
  
  *(char *)(param_1 + 0x14) = (char)param_1;
  *(char *)(unaff_r4 + 9) = (char)param_2;
  *(undefined4 *)(unaff_r7 + 0x30) = param_2;
  *(char *)(param_4 + 0x11) = (char)unaff_r7;
  _Reserved6 = (uint)bRam00000005;
  uRam00000009 = 0x24;
  puVar1 = (undefined2 *)(unaff_r5 * 2);
  *(undefined2 **)((param_3 - 0x32U & unaff_r7) + 0x54) = puVar1;
  MasterStackPointer = 0;
  *(short *)(iRam00000054 + *(int *)(puVar1 + 0x22)) = (short)puVar1;
  *puVar1 = 0;
                    /* WARNING: Could not recover jumptable at 0x0e08a5ce. Too many branches */
                    /* WARNING: Treating indirect jump as call */
  (*UNRECOVERED_JUMPTABLE)();
  return;
}

