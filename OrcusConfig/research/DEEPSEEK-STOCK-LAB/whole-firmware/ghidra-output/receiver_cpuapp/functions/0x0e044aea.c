
/* WARNING: Globals starting with '_' overlap smaller symbols at the same address */

void FUN_0e044aea(undefined1 *param_1)

{
  byte bVar1;
  short sVar2;
  undefined1 uVar3;
  uint uVar4;
  undefined4 uVar5;
  int iVar6;
  int unaff_r4;
  int iVar7;
  int unaff_r5;
  int iVar8;
  int unaff_r6;
  int iVar9;
  undefined4 uVar10;
  code *UNRECOVERED_JUMPTABLE;
  
  *param_1 = (char)param_1;
  *(char *)(unaff_r5 + 9) = (char)unaff_r5;
  *(undefined1 **)(param_1 + 0x54) = param_1;
  *(undefined1 **)(param_1 + 0x100) = param_1 + 0x90;
  *(int *)(*(int *)(unaff_r6 + 0x14) + 0xa0) = *(int *)(unaff_r6 + 0x14) + 0x30;
  *(int *)(*(int *)(unaff_r6 + 0x14) + 0xa0) = *(int *)(unaff_r6 + 0x14) + 0x30;
  *(int *)(unaff_r5 + 0x24) = unaff_r4 + 0x38;
  bVar1 = *(byte *)(unaff_r5 + 1);
  *(int *)(unaff_r5 + 0x14) = unaff_r5;
  *(undefined4 *)(bVar1 + 0x10) = *(undefined4 *)(unaff_r5 + 0x44);
  *(int *)(unaff_r5 + 0x14) = unaff_r5;
  *(undefined4 *)(bVar1 + 0x20) = *(undefined4 *)(unaff_r5 + 0x44);
  *(int *)(unaff_r5 + 0x14) = unaff_r5;
  uVar4 = *(int *)(unaff_r5 + 0x44) - 0x39U >> 4;
  *(byte *)(*(int *)(unaff_r5 + 0x44) + -0x2d) = bVar1;
  *(int *)(unaff_r5 + 0x14) = unaff_r5;
  uVar5 = *(undefined4 *)(unaff_r5 + 100);
  *(char *)(uVar4 + 0xc) = (char)uVar4;
  *(undefined4 *)(*(int *)(unaff_r5 + 0x74) + 0x34) = uVar5;
  iVar7 = *(int *)(unaff_r6 + 0x14);
  *(int *)(unaff_r6 + 0x54) = unaff_r6;
  *(uint *)(uVar4 + 0x60) = uVar4;
  *(char *)(iVar7 + 0xd) = (char)uVar5;
  *(int *)(unaff_r5 + 0x14) = unaff_r5;
  iVar6 = *(int *)(unaff_r5 + 100);
  *(uint *)(uVar4 + 0x60) = uVar4;
  *(char *)(iVar7 + 0xd) = (char)iVar6;
  *(int *)(iVar7 + 0x34) = iVar6;
  iVar7 = *(int *)(unaff_r6 + 0x14);
  *(int *)(unaff_r6 + 0x54) = unaff_r6;
  *(uint *)(uVar4 + 0x60) = uVar4;
  *(char *)(iVar7 + 0xd) = (char)(iVar6 + 0x2d);
  *(int *)(iVar7 + 0x34) = iVar6 + 0x2d;
  iVar7 = *(int *)(unaff_r6 + 0x14);
  *(int *)(unaff_r6 + 0x54) = unaff_r6;
  iVar6 = (uVar4 + 0x2d) * 0x1000000;
  *(uint *)(unaff_r6 + 0x14) = (uVar4 + 0x2d) * 0x10000;
  *(byte *)(iVar7 + 9) = bVar1;
  *(byte *)(unaff_r5 + 0x15) = bVar1;
  *(int *)(unaff_r6 + 0x14) = unaff_r5;
  *(undefined1 *)(unaff_r6 + 0x11) = 0;
  iVar8 = unaff_r5 + 100;
  DAT_0000003d = 0x24;
  DAT_00000031 = (undefined1)unaff_r6;
  *(undefined1 *)(iVar6 + 0xd) = 0;
  uVar5 = _DAT_00000088;
  iVar7 = _DAT_00000068;
  DAT_0000002d = (undefined1)iVar8;
  iVar9 = *(int *)(unaff_r6 + 0x14);
  uVar10 = *(undefined4 *)(iVar6 + 4);
  _DAT_00000078 = iVar6;
  *(undefined1 *)(_DAT_00000068 + 9) = DAT_0000002d;
  uVar3 = (undefined1)uVar10;
  *(undefined1 *)(iVar6 + 0x11) = uVar3;
  *(char *)(iVar7 + 0xd) = (char)uVar5;
  sVar2 = *(short *)(iVar8 * 2);
  *(undefined4 *)(unaff_r5 + 0xa8) = uVar5;
  iVar6 = _MemManage;
  *(int *)(iVar9 + 0x34) = _MemManage;
  *(undefined1 *)(sVar2 + 0x11) = uVar3;
  *(uint *)(iVar9 + 0x34) = (uint)*(byte *)(iVar9 + 5);
  *(char *)(iVar9 + 9) = (char)iVar7;
  iVar8 = iVar8 * 2;
  iVar9 = *(int *)(iVar9 + 0x54);
  iVar7 = *(int *)(iVar8 + 0x44);
  iRam00000054 = iVar8;
  *(char *)(iVar6 * 2) = (char)iVar6;
  *(short *)(iVar9 + iVar7) = (short)iVar8;
  *(short *)(iVar8 + iVar6) = (short)iVar6;
                    /* WARNING: Could not recover jumptable at 0x0e044c10. Too many branches */
                    /* WARNING: Treating indirect jump as call */
  (*UNRECOVERED_JUMPTABLE)();
  return;
}

