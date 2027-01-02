
undefined4 FUN_0e0c3a46(int param_1)

{
  short sVar1;
  undefined1 uVar2;
  undefined1 uVar3;
  undefined4 uVar4;
  uint uVar5;
  uint uVar6;
  int iVar7;
  int unaff_r4;
  int iVar8;
  int unaff_r5;
  int iVar9;
  int unaff_r6;
  undefined4 uVar10;
  undefined1 unaff_r7;
  int iVar11;
  undefined4 uVar12;
  
  *(int *)(unaff_r6 + 0x14) = param_1;
  *(undefined1 *)(unaff_r4 + 9) = unaff_r7;
  *(undefined1 *)(unaff_r5 + 0x15) = unaff_r7;
  uVar2 = (undefined1)param_1;
  *(undefined1 *)(unaff_r5 + 1) = uVar2;
  sVar1 = *(short *)(unaff_r5 + 0x24);
  iVar7 = (int)sVar1;
  iVar8 = *(int *)(unaff_r6 + 0x74);
  *(undefined1 *)(iVar7 + 0xd) = 0;
  uVar3 = (undefined1)sVar1;
  uRam0000000d = uVar2;
  *(undefined1 *)(iVar8 + 0x11) = uVar3;
  iVar11 = *(int *)(unaff_r5 + 0x74);
  iVar8 = *(int *)(unaff_r6 + 0x14);
  *(int *)(unaff_r5 + 0x74) = unaff_r6;
  *(char *)(iVar8 + 1) = (char)unaff_r5;
  *(short *)(param_1 + unaff_r5) = (short)iVar11;
  *(undefined4 *)(iVar8 + 0x20) = 0x72;
  iVar9 = *(int *)(unaff_r6 + 0x14);
  *(int *)(iVar9 + 0x44) = iVar8;
  *(undefined1 *)(iVar8 + 0xd) = uVar3;
  *(char *)(iVar9 + 0x18) = (char)iVar9;
  SysTick = 0x30;
  *(undefined1 *)(iVar11 + 0xd) = uVar2;
  uVar12 = *(undefined4 *)(unaff_r6 + 0x74);
  uVar5 = *(uint *)(unaff_r6 + 0x34);
  uVar4 = *(undefined4 *)(iVar9 + 0x60);
  iVar9 = *(int *)(unaff_r6 + 0x44);
  uVar10 = *(undefined4 *)(iVar8 + 0x44);
  *(undefined4 *)(iVar9 + 0x14) = uVar12;
  if (((unaff_r6 << 1 == 0) || (uVar5 == 0)) || (iVar11 = thunk_FUN_0e0bc9f8(0x18), iVar11 == 0)) {
    uVar4 = 0;
  }
  else {
    uVar10 = thunk_FUN_0e0c2814(iVar11 + 6,0,0x12,iVar11 + 6,iVar7,iVar8,iVar9,uVar10,uVar12);
    uVar6 = uVar5;
    if (0xf < uVar5) {
      uVar6 = 0x10;
    }
    *(char *)(iVar11 + 4) = (char)uVar5;
    *(char *)(iVar11 + 5) = (char)uVar4;
    thunk_FUN_0e0c27fa(uVar10,unaff_r6 << 1,uVar6);
    thunk_FUN_0e0c2154(DAT_0e0c3b04,iVar11);
    uVar4 = 1;
  }
  return uVar4;
}

