
/* WARNING: Globals starting with '_' overlap smaller symbols at the same address */

void FUN_0e044b62(int param_1,int param_2,undefined1 param_3)

{
  short sVar1;
  undefined1 uVar2;
  undefined4 uVar3;
  int iVar4;
  int iVar5;
  int unaff_r5;
  int iVar6;
  int unaff_r6;
  int iVar7;
  undefined1 unaff_r7;
  undefined4 uVar8;
  code *UNRECOVERED_JUMPTABLE;
  
  *(undefined1 *)(param_2 + 0xc) = unaff_r7;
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
  iVar4 = (param_1 + 0x2d) * 0x1000000;
  *(int *)(unaff_r6 + 0x14) = (param_1 + 0x2d) * 0x10000;
  *(undefined1 *)(iVar5 + 9) = unaff_r7;
  *(undefined1 *)(unaff_r5 + 0x15) = unaff_r7;
  *(int *)(unaff_r6 + 0x14) = unaff_r5;
  *(undefined1 *)(unaff_r6 + 0x11) = param_3;
  iVar6 = unaff_r5 + 100;
  DAT_0000003d = 0x24;
  DAT_00000031 = (undefined1)unaff_r6;
  *(undefined1 *)(iVar4 + 0xd) = 0;
  uVar3 = _DAT_00000088;
  iVar5 = _DAT_00000068;
  DAT_0000002d = (undefined1)iVar6;
  iVar7 = *(int *)(unaff_r6 + 0x14);
  uVar8 = *(undefined4 *)(iVar4 + 4);
  _DAT_00000078 = iVar4;
  *(undefined1 *)(_DAT_00000068 + 9) = DAT_0000002d;
  uVar2 = (undefined1)uVar8;
  *(undefined1 *)(iVar4 + 0x11) = uVar2;
  *(char *)(iVar5 + 0xd) = (char)uVar3;
  sVar1 = *(short *)(iVar6 * 2);
  *(undefined4 *)(unaff_r5 + 0xa8) = uVar3;
  iVar4 = _MemManage;
  *(int *)(iVar7 + 0x34) = _MemManage;
  *(undefined1 *)(sVar1 + 0x11) = uVar2;
  *(uint *)(iVar7 + 0x34) = (uint)*(byte *)(iVar7 + 5);
  *(char *)(iVar7 + 9) = (char)iVar5;
  iVar6 = iVar6 * 2;
  iVar7 = *(int *)(iVar7 + 0x54);
  iVar5 = *(int *)(iVar6 + 0x44);
  iRam00000054 = iVar6;
  *(char *)(iVar4 * 2) = (char)iVar4;
  *(short *)(iVar7 + iVar5) = (short)iVar6;
  *(short *)(iVar6 + iVar4) = (short)iVar4;
                    /* WARNING: Could not recover jumptable at 0x0e044c10. Too many branches */
                    /* WARNING: Treating indirect jump as call */
  (*UNRECOVERED_JUMPTABLE)();
  return;
}

