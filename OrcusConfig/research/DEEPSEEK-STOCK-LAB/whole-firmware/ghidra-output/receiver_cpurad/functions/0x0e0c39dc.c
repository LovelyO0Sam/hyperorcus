
undefined4 FUN_0e0c39dc(int param_1)

{
  undefined1 uVar1;
  short sVar2;
  int iVar3;
  int iVar4;
  undefined4 uVar5;
  int iVar6;
  uint uVar7;
  uint uVar8;
  undefined4 unaff_r4;
  int iVar9;
  int unaff_r5;
  int unaff_r6;
  undefined4 uVar10;
  undefined4 uVar11;
  
  iVar3 = *(int *)(param_1 + 0x50);
  *(undefined4 *)(unaff_r5 + 0x24) = unaff_r4;
  iVar3 = *(int *)(iVar3 + 0xe2);
  *(undefined4 *)(unaff_r5 + 0x24) = unaff_r4;
  iVar3 = *(int *)(iVar3 + 0xe1);
  *(undefined4 *)(unaff_r5 + 0x24) = unaff_r4;
  uVar1 = *(undefined1 *)(unaff_r5 + 1);
  iVar4 = iVar3 + 0x69;
  *(char *)(iVar3 + 0x75) = (char)iVar4;
  *(int *)(unaff_r5 + 0x14) = unaff_r5;
  uVar5 = *(undefined4 *)(unaff_r5 + 100);
  *(char *)(iVar3 + 0x75) = (char)iVar4;
  *(undefined4 *)(*(int *)(unaff_r5 + 0x74) + 0x34) = uVar5;
  iVar9 = *(int *)(unaff_r6 + 0x14);
  *(int *)(unaff_r6 + 0x54) = unaff_r6;
  *(int *)(iVar3 + 0xc9) = iVar4;
  *(char *)(iVar9 + 0xd) = (char)uVar5;
  *(int *)(unaff_r5 + 0x14) = unaff_r5;
  iVar6 = *(int *)(unaff_r5 + 100);
  *(int *)(iVar3 + 0xc9) = iVar4;
  *(char *)(iVar9 + 0xd) = (char)iVar6;
  *(int *)(iVar9 + 0x34) = iVar6;
  iVar9 = *(int *)(unaff_r6 + 0x14);
  *(int *)(unaff_r6 + 0x54) = unaff_r6;
  *(int *)(iVar3 + 0xc9) = iVar4;
  *(char *)(iVar9 + 0xd) = (char)(iVar6 + 0x2d);
  *(int *)(iVar9 + 0x34) = iVar6 + 0x2d;
  iVar4 = *(int *)(unaff_r6 + 0x14);
  *(int *)(unaff_r6 + 0x54) = unaff_r6;
  iVar3 = (iVar3 + 0x96) * 0x10000;
  *(int *)(unaff_r6 + 0x14) = iVar3;
  *(undefined1 *)(iVar4 + 9) = uVar1;
  *(undefined1 *)(unaff_r5 + 0x15) = uVar1;
  *(undefined1 *)(unaff_r5 + 1) = 0;
  sVar2 = *(short *)(unaff_r5 + 0x24);
  iVar4 = (int)sVar2;
  iVar6 = *(int *)(unaff_r6 + 0x74);
  *(undefined1 *)(iVar4 + 0xd) = 0;
  uRam0000000d = 0;
  uVar1 = (undefined1)sVar2;
  *(undefined1 *)(iVar6 + 0x11) = uVar1;
  iVar9 = *(int *)(unaff_r5 + 0x74);
  iVar6 = *(int *)(unaff_r6 + 0x14);
  *(int *)(unaff_r5 + 0x74) = unaff_r6;
  *(char *)(iVar6 + 1) = (char)unaff_r5;
  *(short *)(iVar3 + unaff_r5) = (short)iVar9;
  *(undefined4 *)(iVar6 + 0x20) = 0x72;
  iVar3 = *(int *)(unaff_r6 + 0x14);
  *(int *)(iVar3 + 0x44) = iVar6;
  *(undefined1 *)(iVar6 + 0xd) = uVar1;
  *(char *)(iVar3 + 0x18) = (char)iVar3;
  SysTick = 0x30;
  *(undefined1 *)(iVar9 + 0xd) = 0;
  uVar11 = *(undefined4 *)(unaff_r6 + 0x74);
  uVar7 = *(uint *)(unaff_r6 + 0x34);
  uVar5 = *(undefined4 *)(iVar3 + 0x60);
  iVar3 = *(int *)(unaff_r6 + 0x44);
  uVar10 = *(undefined4 *)(iVar6 + 0x44);
  *(undefined4 *)(iVar3 + 0x14) = uVar11;
  if (((unaff_r6 << 1 == 0) || (uVar7 == 0)) || (iVar9 = thunk_FUN_0e0bc9f8(0x18), iVar9 == 0)) {
    uVar5 = 0;
  }
  else {
    uVar10 = thunk_FUN_0e0c2814(iVar9 + 6,0,0x12,iVar9 + 6,iVar4,iVar6,iVar3,uVar10,uVar11);
    uVar8 = uVar7;
    if (0xf < uVar7) {
      uVar8 = 0x10;
    }
    *(char *)(iVar9 + 4) = (char)uVar7;
    *(char *)(iVar9 + 5) = (char)uVar5;
    thunk_FUN_0e0c27fa(uVar10,unaff_r6 << 1,uVar8);
    thunk_FUN_0e0c2154(DAT_0e0c3b04,iVar9);
    uVar5 = 1;
  }
  return uVar5;
}

