
/* WARNING: Globals starting with '_' overlap smaller symbols at the same address */

void FUN_0e08a532(int param_1,int param_2,int param_3)

{
  undefined1 uVar1;
  char cVar2;
  undefined4 uVar3;
  int iVar4;
  int iVar5;
  int unaff_r5;
  int unaff_r6;
  uint unaff_r7;
  code *UNRECOVERED_JUMPTABLE;
  
  uVar1 = (undefined1)unaff_r7;
  *(undefined1 *)(param_2 + 0xc) = uVar1;
  *(int *)(unaff_r5 + 0x14) = unaff_r5;
  uVar3 = *(undefined4 *)(unaff_r5 + 100);
  *(char *)(param_1 + 0xc) = (char)param_1;
  *(undefined4 *)(*(int *)(unaff_r5 + 0x74) + 0x34) = uVar3;
  iVar5 = *(int *)(unaff_r6 + 0x14);
  *(int *)(unaff_r6 + 0x54) = unaff_r6;
  *(int *)(param_1 + 0x60) = param_1;
  *(char *)(iVar5 + 0xd) = (char)uVar3;
  *(int *)(unaff_r5 + 0x14) = unaff_r5;
  iVar4 = *(int *)(unaff_r5 + 100);
  *(int *)(param_1 + 0x60) = param_1;
  *(char *)(iVar5 + 0xd) = (char)iVar4;
  *(int *)(iVar5 + 0x34) = iVar4;
  iVar5 = *(int *)(unaff_r6 + 0x14);
  *(int *)(unaff_r6 + 0x54) = unaff_r6;
  *(int *)(param_1 + 0x60) = param_1;
  *(char *)(iVar5 + 0xd) = (char)(iVar4 + 0x2d);
  *(int *)(iVar5 + 0x34) = iVar4 + 0x2d;
  iVar5 = *(int *)(unaff_r6 + 0x14);
  *(int *)(unaff_r6 + 0x54) = unaff_r6;
  iVar4 = (param_1 + 0x2d) * 0x10000;
  *(int *)(unaff_r6 + 0x14) = iVar4;
  *(undefined1 *)(iVar5 + 9) = uVar1;
  *(undefined1 *)(unaff_r5 + 0x15) = uVar1;
  cVar2 = (char)(unaff_r6 * 2);
  *(char *)(unaff_r6 + 0x1d) = cVar2;
  *(int *)(unaff_r7 + 0x10) = iVar4;
  *(char *)(unaff_r6 * 2 + 0x78) = cVar2 + 'd';
  *(undefined1 *)(iVar5 + 9) = 0;
  *(int *)(unaff_r7 + 0x30) = iVar4;
  *(undefined1 *)((param_1 + 0x2d) * 0x1000000 + 0x11) = uVar1;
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

