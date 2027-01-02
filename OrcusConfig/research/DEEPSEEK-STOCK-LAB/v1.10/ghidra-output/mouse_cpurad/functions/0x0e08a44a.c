
/* WARNING: Globals starting with '_' overlap smaller symbols at the same address */

void FUN_0e08a44a(undefined4 *param_1,int param_2,undefined4 param_3,int param_4)

{
  byte bVar1;
  char cVar2;
  int *piVar3;
  int iVar4;
  undefined1 *puVar5;
  uint uVar6;
  undefined4 uVar7;
  int unaff_r4;
  int iVar8;
  int unaff_r5;
  int iVar9;
  int unaff_r6;
  int iVar10;
  int iVar11;
  int unaff_r7;
  uint uVar12;
  code *UNRECOVERED_JUMPTABLE;
  
  param_1 = (undefined4 *)*param_1;
  *(int *)(unaff_r5 + 0x44) = param_2;
  param_1 = (undefined4 *)*param_1;
  *(int *)(unaff_r5 + 0x44) = param_2;
  *(int *)(param_4 + 0x44) = unaff_r7;
  *(char *)(unaff_r4 + 0x19) = (char)unaff_r5;
  piVar3 = (int *)*param_1;
  *(int *)(unaff_r5 + 0x44) = param_2 + 0x5f;
  iVar4 = *piVar3;
  *(int *)(unaff_r5 + 0x44) = param_2 + 0xbe;
  *(int *)(param_4 + 0x44) = unaff_r7;
  *(char *)(unaff_r4 + 0x19) = (char)unaff_r5;
  iVar4 = *(int *)(iVar4 + 0x5f);
  *(int *)(unaff_r5 + 0x44) = param_2 + 0xbe;
  cVar2 = (char)iVar4 + '_';
  *(char *)(iVar4 + 0x73) = cVar2;
  *(int *)(unaff_r6 + 0x24) = param_4;
  *(char *)(unaff_r5 + 0xd) = cVar2;
  *(int *)(iVar4 + 0x95) = iVar4 + 0x85;
  *(int *)(unaff_r4 + 0x34) = unaff_r4;
  *(char *)(unaff_r5 + 0xd) = (char)unaff_r6;
  iVar10 = *(int *)(unaff_r4 + 0x44);
  *(int *)(unaff_r6 + 0x92) = unaff_r6 + 0x32;
  iVar4 = *(int *)(unaff_r5 + 0x44);
  iVar11 = iVar10 + 0x31;
  iVar9 = unaff_r5 * 2;
  *(int *)(iVar9 + 100) = unaff_r6 + 0x32;
  puVar5 = *(undefined1 **)(*(int *)(unaff_r7 + 0x74) + 0x40);
  *(int *)(iVar4 + 0x34) = iVar11;
  iVar8 = *(int *)(iVar9 + 0x34);
  *puVar5 = (char)puVar5;
  *(char *)(iVar9 + 9) = (char)iVar9;
  *(undefined1 **)(puVar5 + 0x54) = puVar5;
  *(undefined1 **)(puVar5 + 0x100) = puVar5 + 0x90;
  *(int *)(*(int *)(iVar10 + 0x45) + 0xa0) = *(int *)(iVar10 + 0x45) + 0x30;
  iVar4 = *(int *)(iVar10 + 0x45);
  *(int *)(iVar8 * 2 + 0x30) = iVar4;
  *(int *)(iVar4 + 0xa0) = iVar4 + 0x30;
  *(int *)(*(int *)(iVar10 + 0x45) + 0xa0) = *(int *)(iVar10 + 0x45) + 0x30;
  *(int *)(*(int *)(iVar10 + 0x45) + 0xa0) = *(int *)(iVar10 + 0x45) + 0x30;
  *(int *)(iVar9 + 0x24) = iVar8 + 0x38;
  bVar1 = *(byte *)(iVar9 + 1);
  uVar12 = (uint)bVar1;
  *(int *)(iVar9 + 0x14) = iVar9;
  *(undefined4 *)(uVar12 + 0x20) = *(undefined4 *)(iVar9 + 0x44);
  *(int *)(iVar9 + 0x14) = iVar9;
  *(undefined4 *)(uVar12 + 0x10) = *(undefined4 *)(iVar9 + 0x44);
  *(int *)(iVar9 + 0x14) = iVar9;
  uVar6 = *(int *)(iVar9 + 0x44) - 0x39U >> 4;
  *(byte *)(*(int *)(iVar9 + 0x44) + -0x2d) = bVar1;
  *(int *)(iVar9 + 0x14) = iVar9;
  uVar7 = *(undefined4 *)(iVar9 + 100);
  *(char *)(uVar6 + 0xc) = (char)uVar6;
  *(undefined4 *)(*(int *)(iVar9 + 0x74) + 0x34) = uVar7;
  iVar8 = *(int *)(iVar10 + 0x45);
  *(int *)(iVar10 + 0x85) = iVar11;
  *(uint *)(uVar6 + 0x60) = uVar6;
  *(char *)(iVar8 + 0xd) = (char)uVar7;
  *(int *)(iVar9 + 0x14) = iVar9;
  iVar4 = *(int *)(iVar9 + 100);
  *(uint *)(uVar6 + 0x60) = uVar6;
  *(char *)(iVar8 + 0xd) = (char)iVar4;
  *(int *)(iVar8 + 0x34) = iVar4;
  iVar8 = *(int *)(iVar10 + 0x45);
  *(int *)(iVar10 + 0x85) = iVar11;
  *(uint *)(uVar6 + 0x60) = uVar6;
  *(char *)(iVar8 + 0xd) = (char)(iVar4 + 0x2d);
  *(int *)(iVar8 + 0x34) = iVar4 + 0x2d;
  iVar8 = *(int *)(iVar10 + 0x45);
  *(int *)(iVar10 + 0x85) = iVar11;
  iVar4 = (uVar6 + 0x2d) * 0x10000;
  *(int *)(iVar10 + 0x45) = iVar4;
  *(byte *)(iVar8 + 9) = bVar1;
  *(byte *)(iVar9 + 0x15) = bVar1;
  cVar2 = (char)(iVar11 * 2);
  *(char *)(iVar10 + 0x4e) = cVar2;
  *(int *)(uVar12 + 0x10) = iVar4;
  *(char *)(iVar11 * 2 + 0x78) = cVar2 + 'd';
  *(undefined1 *)(iVar8 + 9) = 0;
  *(int *)(uVar12 + 0x30) = iVar4;
  *(byte *)((uVar6 + 0x2d) * 0x1000000 + 0x11) = bVar1;
  _Reserved6 = (uint)bRam00000005;
  uRam00000009 = 0x24;
  *(undefined4 *)((iVar11 * 0x10000000 - 0x32U & uVar12) + 0x54) = 0;
  *(undefined2 *)(iRam00000054 + _DAT_00000044) = 0;
  _MasterStackPointer = 0;
                    /* WARNING: Could not recover jumptable at 0x0e08a5ce. Too many branches */
                    /* WARNING: Treating indirect jump as call */
  (*UNRECOVERED_JUMPTABLE)();
  return;
}

