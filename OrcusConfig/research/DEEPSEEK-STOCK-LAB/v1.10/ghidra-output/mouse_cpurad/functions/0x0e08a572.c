
/* WARNING: Globals starting with '_' overlap smaller symbols at the same address */

void FUN_0e08a572(undefined4 param_1,undefined4 param_2,int param_3,int param_4)

{
  undefined1 uVar1;
  char cVar2;
  int unaff_r4;
  int unaff_r5;
  int unaff_r6;
  uint unaff_r7;
  code *UNRECOVERED_JUMPTABLE;
  
  *(undefined4 *)(unaff_r6 + 0x14) = param_1;
  uVar1 = (undefined1)unaff_r7;
  *(undefined1 *)(unaff_r4 + 9) = uVar1;
  *(undefined1 *)(unaff_r5 + 0x15) = uVar1;
  cVar2 = (char)(unaff_r6 * 2);
  *(char *)(unaff_r6 + 0x1d) = cVar2;
  *(undefined4 *)(unaff_r7 + 0x10) = param_1;
  *(char *)(unaff_r6 * 2 + 0x78) = cVar2 + 'd';
  *(char *)(unaff_r4 + 9) = (char)param_1;
  *(undefined4 *)(unaff_r7 + 0x30) = param_1;
  *(undefined1 *)(param_4 + 0x11) = uVar1;
  _Reserved6 = (uint)bRam00000005;
  uRam00000009 = 0x24;
  *(undefined4 *)((param_3 - 0x32U & unaff_r7) + 0x54) = 0;
  *(undefined2 *)(iRam00000054 + _DAT_00000044) = 0;
  _MasterStackPointer = 0;
                    /* WARNING: Could not recover jumptable at 0x0e08a5ce. Too many branches */
                    /* WARNING: Treating indirect jump as call */
  (*UNRECOVERED_JUMPTABLE)();
  return;
}

