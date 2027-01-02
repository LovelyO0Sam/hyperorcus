
/* WARNING: Globals starting with '_' overlap smaller symbols at the same address */

void FUN_0e044ba2(undefined4 param_1,undefined4 param_2,undefined1 param_3,int param_4)

{
  short sVar1;
  undefined1 uVar2;
  int iVar3;
  undefined4 uVar4;
  int iVar5;
  int unaff_r4;
  int unaff_r5;
  int iVar6;
  int unaff_r6;
  int iVar7;
  undefined1 unaff_r7;
  undefined4 uVar8;
  code *UNRECOVERED_JUMPTABLE;
  
  *(undefined4 *)(unaff_r6 + 0x14) = param_1;
  *(undefined1 *)(unaff_r4 + 9) = unaff_r7;
  *(undefined1 *)(unaff_r5 + 0x15) = unaff_r7;
  *(int *)(unaff_r6 + 0x14) = unaff_r5;
  *(undefined1 *)(unaff_r6 + 0x11) = param_3;
  iVar6 = unaff_r5 + 100;
  DAT_0000003d = 0x24;
  DAT_00000031 = (undefined1)unaff_r6;
  *(undefined1 *)(param_4 + 0xd) = 0;
  uVar4 = _DAT_00000088;
  iVar5 = _DAT_00000068;
  DAT_0000002d = (undefined1)iVar6;
  iVar7 = *(int *)(unaff_r6 + 0x14);
  uVar8 = *(undefined4 *)(param_4 + 4);
  _DAT_00000078 = param_4;
  *(undefined1 *)(_DAT_00000068 + 9) = DAT_0000002d;
  uVar2 = (undefined1)uVar8;
  *(undefined1 *)(param_4 + 0x11) = uVar2;
  *(char *)(iVar5 + 0xd) = (char)uVar4;
  sVar1 = *(short *)(iVar6 * 2);
  *(undefined4 *)(unaff_r5 + 0xa8) = uVar4;
  iVar3 = _MemManage;
  *(int *)(iVar7 + 0x34) = _MemManage;
  *(undefined1 *)(sVar1 + 0x11) = uVar2;
  *(uint *)(iVar7 + 0x34) = (uint)*(byte *)(iVar7 + 5);
  *(char *)(iVar7 + 9) = (char)iVar5;
  iVar6 = iVar6 * 2;
  iVar7 = *(int *)(iVar7 + 0x54);
  iVar5 = *(int *)(iVar6 + 0x44);
  iRam00000054 = iVar6;
  *(char *)(iVar3 * 2) = (char)iVar3;
  *(short *)(iVar7 + iVar5) = (short)iVar6;
  *(short *)(iVar6 + iVar3) = (short)iVar3;
                    /* WARNING: Could not recover jumptable at 0x0e044c10. Too many branches */
                    /* WARNING: Treating indirect jump as call */
  (*UNRECOVERED_JUMPTABLE)();
  return;
}

