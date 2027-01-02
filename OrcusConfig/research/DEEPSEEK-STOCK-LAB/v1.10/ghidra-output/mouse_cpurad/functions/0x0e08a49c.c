
/* WARNING: Globals starting with '_' overlap smaller symbols at the same address */

void FUN_0e08a49c(int param_1)

{
  byte bVar1;
  char cVar2;
  undefined1 *puVar3;
  int iVar4;
  uint uVar5;
  undefined4 uVar6;
  int unaff_r4;
  int iVar7;
  int unaff_r5;
  int unaff_r6;
  uint uVar8;
  code *UNRECOVERED_JUMPTABLE;
  
  puVar3 = *(undefined1 **)(param_1 + 0x40);
  *(int *)(unaff_r4 + 0x34) = unaff_r6;
  iVar7 = *(int *)(unaff_r5 + 0x34);
  *puVar3 = (char)puVar3;
  *(char *)(unaff_r5 + 9) = (char)unaff_r5;
  *(undefined1 **)(puVar3 + 0x54) = puVar3;
  *(undefined1 **)(puVar3 + 0x100) = puVar3 + 0x90;
  *(int *)(*(int *)(unaff_r6 + 0x14) + 0xa0) = *(int *)(unaff_r6 + 0x14) + 0x30;
  iVar4 = *(int *)(unaff_r6 + 0x14);
  *(int *)(iVar7 * 2 + 0x30) = iVar4;
  *(int *)(iVar4 + 0xa0) = iVar4 + 0x30;
  *(int *)(*(int *)(unaff_r6 + 0x14) + 0xa0) = *(int *)(unaff_r6 + 0x14) + 0x30;
  *(int *)(*(int *)(unaff_r6 + 0x14) + 0xa0) = *(int *)(unaff_r6 + 0x14) + 0x30;
  *(int *)(unaff_r5 + 0x24) = iVar7 + 0x38;
  bVar1 = *(byte *)(unaff_r5 + 1);
  uVar8 = (uint)bVar1;
  *(int *)(unaff_r5 + 0x14) = unaff_r5;
  *(undefined4 *)(uVar8 + 0x20) = *(undefined4 *)(unaff_r5 + 0x44);
  *(int *)(unaff_r5 + 0x14) = unaff_r5;
  *(undefined4 *)(uVar8 + 0x10) = *(undefined4 *)(unaff_r5 + 0x44);
  *(int *)(unaff_r5 + 0x14) = unaff_r5;
  uVar5 = *(int *)(unaff_r5 + 0x44) - 0x39U >> 4;
  *(byte *)(*(int *)(unaff_r5 + 0x44) + -0x2d) = bVar1;
  *(int *)(unaff_r5 + 0x14) = unaff_r5;
  uVar6 = *(undefined4 *)(unaff_r5 + 100);
  *(char *)(uVar5 + 0xc) = (char)uVar5;
  *(undefined4 *)(*(int *)(unaff_r5 + 0x74) + 0x34) = uVar6;
  iVar7 = *(int *)(unaff_r6 + 0x14);
  *(int *)(unaff_r6 + 0x54) = unaff_r6;
  *(uint *)(uVar5 + 0x60) = uVar5;
  *(char *)(iVar7 + 0xd) = (char)uVar6;
  *(int *)(unaff_r5 + 0x14) = unaff_r5;
  iVar4 = *(int *)(unaff_r5 + 100);
  *(uint *)(uVar5 + 0x60) = uVar5;
  *(char *)(iVar7 + 0xd) = (char)iVar4;
  *(int *)(iVar7 + 0x34) = iVar4;
  iVar7 = *(int *)(unaff_r6 + 0x14);
  *(int *)(unaff_r6 + 0x54) = unaff_r6;
  *(uint *)(uVar5 + 0x60) = uVar5;
  *(char *)(iVar7 + 0xd) = (char)(iVar4 + 0x2d);
  *(int *)(iVar7 + 0x34) = iVar4 + 0x2d;
  iVar7 = *(int *)(unaff_r6 + 0x14);
  *(int *)(unaff_r6 + 0x54) = unaff_r6;
  iVar4 = (uVar5 + 0x2d) * 0x10000;
  *(int *)(unaff_r6 + 0x14) = iVar4;
  *(byte *)(iVar7 + 9) = bVar1;
  *(byte *)(unaff_r5 + 0x15) = bVar1;
  cVar2 = (char)(unaff_r6 * 2);
  *(char *)(unaff_r6 + 0x1d) = cVar2;
  *(int *)(uVar8 + 0x10) = iVar4;
  *(char *)(unaff_r6 * 2 + 0x78) = cVar2 + 'd';
  *(undefined1 *)(iVar7 + 9) = 0;
  *(int *)(uVar8 + 0x30) = iVar4;
  *(byte *)((uVar5 + 0x2d) * 0x1000000 + 0x11) = bVar1;
  _Reserved6 = (uint)bRam00000005;
  uRam00000009 = 0x24;
  *(undefined4 *)((unaff_r6 * 0x10000000 - 0x32U & uVar8) + 0x54) = 0;
  *(undefined2 *)(iRam00000054 + _DAT_00000044) = 0;
  _MasterStackPointer = 0;
                    /* WARNING: Could not recover jumptable at 0x0e08a5ce. Too many branches */
                    /* WARNING: Treating indirect jump as call */
  (*UNRECOVERED_JUMPTABLE)();
  return;
}

