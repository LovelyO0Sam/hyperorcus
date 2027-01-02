
/* WARNING: Globals starting with '_' overlap smaller symbols at the same address */

void FUN_0e08a470(int param_1,undefined4 param_2,undefined4 param_3,undefined4 param_4)

{
  byte bVar1;
  char cVar2;
  undefined1 *puVar3;
  uint uVar4;
  undefined4 uVar5;
  int unaff_r4;
  int iVar6;
  int iVar7;
  int unaff_r5;
  int iVar8;
  int unaff_r6;
  int iVar9;
  int iVar10;
  int unaff_r7;
  uint uVar11;
  code *UNRECOVERED_JUMPTABLE;
  
  *(char *)(param_1 + 0x14) = (char)param_1;
  *(undefined4 *)(unaff_r6 + 0x24) = param_4;
  *(char *)(unaff_r5 + 0xd) = (char)param_1;
  *(int *)(param_1 + 0x36) = param_1 + 0x26;
  *(int *)(unaff_r4 + 0x34) = unaff_r4;
  *(char *)(unaff_r5 + 0xd) = (char)unaff_r6;
  iVar9 = *(int *)(unaff_r4 + 0x44);
  *(int *)(unaff_r6 + 0x92) = unaff_r6 + 0x32;
  iVar6 = *(int *)(unaff_r5 + 0x44);
  iVar10 = iVar9 + 0x31;
  iVar8 = unaff_r5 * 2;
  *(int *)(iVar8 + 100) = unaff_r6 + 0x32;
  puVar3 = *(undefined1 **)(*(int *)(unaff_r7 + 0x74) + 0x40);
  *(int *)(iVar6 + 0x34) = iVar10;
  iVar7 = *(int *)(iVar8 + 0x34);
  *puVar3 = (char)puVar3;
  *(char *)(iVar8 + 9) = (char)iVar8;
  *(undefined1 **)(puVar3 + 0x54) = puVar3;
  *(undefined1 **)(puVar3 + 0x100) = puVar3 + 0x90;
  *(int *)(*(int *)(iVar9 + 0x45) + 0xa0) = *(int *)(iVar9 + 0x45) + 0x30;
  iVar6 = *(int *)(iVar9 + 0x45);
  *(int *)(iVar7 * 2 + 0x30) = iVar6;
  *(int *)(iVar6 + 0xa0) = iVar6 + 0x30;
  *(int *)(*(int *)(iVar9 + 0x45) + 0xa0) = *(int *)(iVar9 + 0x45) + 0x30;
  *(int *)(*(int *)(iVar9 + 0x45) + 0xa0) = *(int *)(iVar9 + 0x45) + 0x30;
  *(int *)(iVar8 + 0x24) = iVar7 + 0x38;
  bVar1 = *(byte *)(iVar8 + 1);
  uVar11 = (uint)bVar1;
  *(int *)(iVar8 + 0x14) = iVar8;
  *(undefined4 *)(uVar11 + 0x20) = *(undefined4 *)(iVar8 + 0x44);
  *(int *)(iVar8 + 0x14) = iVar8;
  *(undefined4 *)(uVar11 + 0x10) = *(undefined4 *)(iVar8 + 0x44);
  *(int *)(iVar8 + 0x14) = iVar8;
  uVar4 = *(int *)(iVar8 + 0x44) - 0x39U >> 4;
  *(byte *)(*(int *)(iVar8 + 0x44) + -0x2d) = bVar1;
  *(int *)(iVar8 + 0x14) = iVar8;
  uVar5 = *(undefined4 *)(iVar8 + 100);
  *(char *)(uVar4 + 0xc) = (char)uVar4;
  *(undefined4 *)(*(int *)(iVar8 + 0x74) + 0x34) = uVar5;
  iVar7 = *(int *)(iVar9 + 0x45);
  *(int *)(iVar9 + 0x85) = iVar10;
  *(uint *)(uVar4 + 0x60) = uVar4;
  *(char *)(iVar7 + 0xd) = (char)uVar5;
  *(int *)(iVar8 + 0x14) = iVar8;
  iVar6 = *(int *)(iVar8 + 100);
  *(uint *)(uVar4 + 0x60) = uVar4;
  *(char *)(iVar7 + 0xd) = (char)iVar6;
  *(int *)(iVar7 + 0x34) = iVar6;
  iVar7 = *(int *)(iVar9 + 0x45);
  *(int *)(iVar9 + 0x85) = iVar10;
  *(uint *)(uVar4 + 0x60) = uVar4;
  *(char *)(iVar7 + 0xd) = (char)(iVar6 + 0x2d);
  *(int *)(iVar7 + 0x34) = iVar6 + 0x2d;
  iVar7 = *(int *)(iVar9 + 0x45);
  *(int *)(iVar9 + 0x85) = iVar10;
  iVar6 = (uVar4 + 0x2d) * 0x10000;
  *(int *)(iVar9 + 0x45) = iVar6;
  *(byte *)(iVar7 + 9) = bVar1;
  *(byte *)(iVar8 + 0x15) = bVar1;
  cVar2 = (char)(iVar10 * 2);
  *(char *)(iVar9 + 0x4e) = cVar2;
  *(int *)(uVar11 + 0x10) = iVar6;
  *(char *)(iVar10 * 2 + 0x78) = cVar2 + 'd';
  *(undefined1 *)(iVar7 + 9) = 0;
  *(int *)(uVar11 + 0x30) = iVar6;
  *(byte *)((uVar4 + 0x2d) * 0x1000000 + 0x11) = bVar1;
  _Reserved6 = (uint)bRam00000005;
  uRam00000009 = 0x24;
  *(undefined4 *)((iVar10 * 0x10000000 - 0x32U & uVar11) + 0x54) = 0;
  *(undefined2 *)(iRam00000054 + _DAT_00000044) = 0;
  _MasterStackPointer = 0;
                    /* WARNING: Could not recover jumptable at 0x0e08a5ce. Too many branches */
                    /* WARNING: Treating indirect jump as call */
  (*UNRECOVERED_JUMPTABLE)();
  return;
}

