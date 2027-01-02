
/* WARNING: Globals starting with '_' overlap smaller symbols at the same address */

void FUN_0e08a4a2(undefined1 *param_1)

{
  byte bVar1;
  char cVar2;
  int iVar3;
  uint uVar4;
  undefined4 uVar5;
  int unaff_r4;
  int iVar6;
  int unaff_r5;
  int unaff_r6;
  uint uVar7;
  code *UNRECOVERED_JUMPTABLE;
  
  *param_1 = (char)param_1;
  *(char *)(unaff_r5 + 9) = (char)unaff_r5;
  *(undefined1 **)(param_1 + 0x54) = param_1;
  *(undefined1 **)(param_1 + 0x100) = param_1 + 0x90;
  *(int *)(*(int *)(unaff_r6 + 0x14) + 0xa0) = *(int *)(unaff_r6 + 0x14) + 0x30;
  iVar3 = *(int *)(unaff_r6 + 0x14);
  *(int *)(unaff_r4 * 2 + 0x30) = iVar3;
  *(int *)(iVar3 + 0xa0) = iVar3 + 0x30;
  *(int *)(*(int *)(unaff_r6 + 0x14) + 0xa0) = *(int *)(unaff_r6 + 0x14) + 0x30;
  *(int *)(*(int *)(unaff_r6 + 0x14) + 0xa0) = *(int *)(unaff_r6 + 0x14) + 0x30;
  *(int *)(unaff_r5 + 0x24) = unaff_r4 + 0x38;
  bVar1 = *(byte *)(unaff_r5 + 1);
  uVar7 = (uint)bVar1;
  *(int *)(unaff_r5 + 0x14) = unaff_r5;
  *(undefined4 *)(uVar7 + 0x20) = *(undefined4 *)(unaff_r5 + 0x44);
  *(int *)(unaff_r5 + 0x14) = unaff_r5;
  *(undefined4 *)(uVar7 + 0x10) = *(undefined4 *)(unaff_r5 + 0x44);
  *(int *)(unaff_r5 + 0x14) = unaff_r5;
  uVar4 = *(int *)(unaff_r5 + 0x44) - 0x39U >> 4;
  *(byte *)(*(int *)(unaff_r5 + 0x44) + -0x2d) = bVar1;
  *(int *)(unaff_r5 + 0x14) = unaff_r5;
  uVar5 = *(undefined4 *)(unaff_r5 + 100);
  *(char *)(uVar4 + 0xc) = (char)uVar4;
  *(undefined4 *)(*(int *)(unaff_r5 + 0x74) + 0x34) = uVar5;
  iVar6 = *(int *)(unaff_r6 + 0x14);
  *(int *)(unaff_r6 + 0x54) = unaff_r6;
  *(uint *)(uVar4 + 0x60) = uVar4;
  *(char *)(iVar6 + 0xd) = (char)uVar5;
  *(int *)(unaff_r5 + 0x14) = unaff_r5;
  iVar3 = *(int *)(unaff_r5 + 100);
  *(uint *)(uVar4 + 0x60) = uVar4;
  *(char *)(iVar6 + 0xd) = (char)iVar3;
  *(int *)(iVar6 + 0x34) = iVar3;
  iVar6 = *(int *)(unaff_r6 + 0x14);
  *(int *)(unaff_r6 + 0x54) = unaff_r6;
  *(uint *)(uVar4 + 0x60) = uVar4;
  *(char *)(iVar6 + 0xd) = (char)(iVar3 + 0x2d);
  *(int *)(iVar6 + 0x34) = iVar3 + 0x2d;
  iVar6 = *(int *)(unaff_r6 + 0x14);
  *(int *)(unaff_r6 + 0x54) = unaff_r6;
  iVar3 = (uVar4 + 0x2d) * 0x10000;
  *(int *)(unaff_r6 + 0x14) = iVar3;
  *(byte *)(iVar6 + 9) = bVar1;
  *(byte *)(unaff_r5 + 0x15) = bVar1;
  cVar2 = (char)(unaff_r6 * 2);
  *(char *)(unaff_r6 + 0x1d) = cVar2;
  *(int *)(uVar7 + 0x10) = iVar3;
  *(char *)(unaff_r6 * 2 + 0x78) = cVar2 + 'd';
  *(undefined1 *)(iVar6 + 9) = 0;
  *(int *)(uVar7 + 0x30) = iVar3;
  *(byte *)((uVar4 + 0x2d) * 0x1000000 + 0x11) = bVar1;
  _Reserved6 = (uint)bRam00000005;
  uRam00000009 = 0x24;
  *(undefined4 *)((unaff_r6 * 0x10000000 - 0x32U & uVar7) + 0x54) = 0;
  *(undefined2 *)(iRam00000054 + _DAT_00000044) = 0;
  _MasterStackPointer = 0;
                    /* WARNING: Could not recover jumptable at 0x0e08a5ce. Too many branches */
                    /* WARNING: Treating indirect jump as call */
  (*UNRECOVERED_JUMPTABLE)();
  return;
}

