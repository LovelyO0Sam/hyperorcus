
undefined4 FUN_0e0c3a26(int param_1,int param_2)

{
  short sVar1;
  undefined1 uVar2;
  undefined4 uVar3;
  uint uVar4;
  uint uVar5;
  int unaff_r4;
  int iVar6;
  int iVar7;
  int iVar8;
  int unaff_r5;
  int unaff_r6;
  undefined4 uVar9;
  undefined1 unaff_r7;
  int iVar10;
  undefined4 uVar11;
  
  *(int *)(param_1 + 0x60) = param_1;
  *(char *)(unaff_r4 + 0xd) = (char)param_2;
  *(int *)(unaff_r4 + 0x34) = param_2;
  iVar6 = *(int *)(unaff_r6 + 0x14);
  *(int *)(unaff_r6 + 0x54) = unaff_r6;
  *(int *)(param_1 + 0x60) = param_1;
  *(char *)(iVar6 + 0xd) = (char)(param_2 + 0x2d);
  *(int *)(iVar6 + 0x34) = param_2 + 0x2d;
  iVar7 = *(int *)(unaff_r6 + 0x14);
  *(int *)(unaff_r6 + 0x54) = unaff_r6;
  iVar6 = (param_1 + 0x2d) * 0x10000;
  *(int *)(unaff_r6 + 0x14) = iVar6;
  *(undefined1 *)(iVar7 + 9) = unaff_r7;
  *(undefined1 *)(unaff_r5 + 0x15) = unaff_r7;
  *(undefined1 *)(unaff_r5 + 1) = 0;
  sVar1 = *(short *)(unaff_r5 + 0x24);
  iVar7 = (int)sVar1;
  iVar8 = *(int *)(unaff_r6 + 0x74);
  *(undefined1 *)(iVar7 + 0xd) = 0;
  uRam0000000d = 0;
  uVar2 = (undefined1)sVar1;
  *(undefined1 *)(iVar8 + 0x11) = uVar2;
  iVar10 = *(int *)(unaff_r5 + 0x74);
  iVar8 = *(int *)(unaff_r6 + 0x14);
  *(int *)(unaff_r5 + 0x74) = unaff_r6;
  *(char *)(iVar8 + 1) = (char)unaff_r5;
  *(short *)(iVar6 + unaff_r5) = (short)iVar10;
  *(undefined4 *)(iVar8 + 0x20) = 0x72;
  iVar6 = *(int *)(unaff_r6 + 0x14);
  *(int *)(iVar6 + 0x44) = iVar8;
  *(undefined1 *)(iVar8 + 0xd) = uVar2;
  *(char *)(iVar6 + 0x18) = (char)iVar6;
  SysTick = 0x30;
  *(undefined1 *)(iVar10 + 0xd) = 0;
  uVar11 = *(undefined4 *)(unaff_r6 + 0x74);
  uVar4 = *(uint *)(unaff_r6 + 0x34);
  uVar3 = *(undefined4 *)(iVar6 + 0x60);
  iVar6 = *(int *)(unaff_r6 + 0x44);
  uVar9 = *(undefined4 *)(iVar8 + 0x44);
  *(undefined4 *)(iVar6 + 0x14) = uVar11;
  if (((unaff_r6 << 1 == 0) || (uVar4 == 0)) || (iVar10 = thunk_FUN_0e0bc9f8(0x18), iVar10 == 0)) {
    uVar3 = 0;
  }
  else {
    uVar9 = thunk_FUN_0e0c2814(iVar10 + 6,0,0x12,iVar10 + 6,iVar7,iVar8,iVar6,uVar9,uVar11);
    uVar5 = uVar4;
    if (0xf < uVar4) {
      uVar5 = 0x10;
    }
    *(char *)(iVar10 + 4) = (char)uVar4;
    *(char *)(iVar10 + 5) = (char)uVar3;
    thunk_FUN_0e0c27fa(uVar9,unaff_r6 << 1,uVar5);
    thunk_FUN_0e0c2154(DAT_0e0c3b04,iVar10);
    uVar3 = 1;
  }
  return uVar3;
}

