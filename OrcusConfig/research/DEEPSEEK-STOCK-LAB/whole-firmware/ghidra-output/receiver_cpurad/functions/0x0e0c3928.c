
/* WARNING: Globals starting with '_' overlap smaller symbols at the same address */

undefined4 FUN_0e0c3928(undefined4 *param_1,int param_2,int param_3)

{
  undefined1 uVar1;
  char cVar2;
  int *piVar3;
  int iVar4;
  undefined4 uVar5;
  undefined2 *puVar6;
  uint uVar7;
  int iVar8;
  int unaff_r4;
  int iVar9;
  int unaff_r5;
  int iVar10;
  undefined4 *unaff_r6;
  uint uVar11;
  undefined4 uVar12;
  int unaff_r7;
  int iVar13;
  uint uVar14;
  undefined4 uVar15;
  int unaff_r8;
  
  *(char *)((int)param_1 + unaff_r4) = (char)param_1;
  *(short *)(param_2 + unaff_r5) = (short)param_1;
  *(short *)(param_2 * 2) = (short)(-param_3 * unaff_r7);
  *(char *)((int)param_1 * 2 + 1) = (char)param_2;
  iVar13 = -param_3 * unaff_r7 + 0x36;
  iVar9 = -(int)param_1;
  iVar8 = (int)unaff_r6 + unaff_r8 + 0x32;
  param_1 = (undefined4 *)*param_1;
  *(int *)(unaff_r8 + 0x44) = iVar9;
  *(int *)(iVar8 + 0x44) = iVar13;
  uVar1 = (undefined1)unaff_r8;
  *(undefined1 *)(unaff_r4 + 0x19) = uVar1;
  param_1 = (undefined4 *)*param_1;
  *(int *)(unaff_r8 + 0x44) = iVar9;
  param_1 = (undefined4 *)*param_1;
  *(int *)(unaff_r8 + 0x44) = iVar9;
  *(int *)(iVar8 + 0x44) = iVar13;
  *(undefined1 *)(unaff_r4 + 0x19) = uVar1;
  piVar3 = (int *)*param_1;
  *(int *)(unaff_r8 + 0x44) = iVar9 + 0x5f;
  iVar4 = *piVar3;
  *(int *)(unaff_r8 + 0x44) = iVar9 + 0xbe;
  *(int *)(iVar8 + 0x44) = iVar13;
  *(undefined1 *)(unaff_r4 + 0x19) = uVar1;
  iVar4 = *(int *)(iVar4 + 0x5f);
  *(int *)(unaff_r8 + 0x44) = iVar9 + 0xbe;
  cVar2 = (char)iVar4 + '_';
  *(char *)(iVar4 + 0x73) = cVar2;
  unaff_r6[9] = iVar8;
  *(char *)(unaff_r8 + 0xd) = cVar2;
  unaff_r6[0x19] = iVar8;
  _Reserved3 = *(int *)(unaff_r8 + 0x44);
  uVar5 = *unaff_r6;
  uVar11 = (uint)*(byte *)(_Reserved3 + 1);
  uVar14 = unaff_r8 * 2;
  *(int *)(unaff_r8 + 100) = _Reserved3;
  *(char *)(uVar11 + 9) = (char)uVar5;
  *(uint *)(unaff_r8 + 0x74) = uVar11;
  *(int *)(uVar11 + 0x14) = param_3 + 0xef;
  *(char *)(_Reserved3 + 1) = (char)uVar14;
  *(char *)(_Reserved3 + 1) = (char)uVar14;
  *(uint *)(uVar14 + 0x30) = uVar11 ^ uVar14;
  iVar4 = *(int *)(*(int *)(*(int *)((uVar11 ^ uVar14) + 0xb8) + 0xe2) + 0xe1);
  iVar8 = iVar4 + 0x69;
  *(char *)(iVar4 + 0x75) = (char)iVar8;
  iVar9 = iRam00000064;
  *(char *)(iVar4 + 0x75) = (char)iVar8;
  *(int *)(uRam00000074 + 0x34) = iVar9;
  iVar13 = *(int *)(uVar11 + 0x14);
  *(uint *)(uVar11 + 0x54) = uVar11;
  *(int *)(iVar4 + 0xc9) = iVar8;
  *(char *)(iVar13 + 0xd) = (char)iVar9;
  iVar9 = iRam00000064;
  _BusFault = 0;
  *(int *)(iVar4 + 0xc9) = iVar8;
  *(char *)(iVar13 + 0xd) = (char)iVar9;
  *(int *)(iVar13 + 0x34) = iVar9;
  iVar13 = *(int *)(uVar11 + 0x14);
  *(uint *)(uVar11 + 0x54) = uVar11;
  *(int *)(iVar4 + 0xc9) = iVar8;
  *(char *)(iVar13 + 0xd) = (char)(iVar9 + 0x2d);
  *(int *)(iVar13 + 0x34) = iVar9 + 0x2d;
  iVar9 = *(int *)(uVar11 + 0x14);
  *(uint *)(uVar11 + 0x54) = uVar11;
  puVar6 = (undefined2 *)((iVar4 + 0x96) * 0x10000);
  *(undefined2 **)(uVar11 + 0x14) = puVar6;
  *(undefined1 *)(iVar9 + 9) = uRam00000001;
  iVar9 = _Reserved3;
  _BusFault = CONCAT11(uRam00000001,BusFault);
  uRam00000001 = 0;
  iVar8 = (int)_Reserved3;
  iVar4 = *(int *)(uVar11 + 0x74);
  *(undefined1 *)(iVar8 + 0xd) = 0;
  uRam0000000d = 0;
  *(char *)(iVar4 + 0x11) = (char)iVar9;
  iVar4 = uRam00000074;
  iVar13 = *(int *)(uVar11 + 0x14);
  uRam00000074 = uVar11;
  *(undefined1 *)(iVar13 + 1) = 0;
  *puVar6 = (short)iVar4;
  *(undefined4 *)(iVar13 + 0x20) = 0x72;
  iVar10 = *(int *)(uVar11 + 0x14);
  *(int *)(iVar10 + 0x44) = iVar13;
  *(char *)(iVar13 + 0xd) = (char)iVar9;
  *(char *)(iVar10 + 0x18) = (char)iVar10;
  SysTick = 0x30;
  *(undefined1 *)(iVar4 + 0xd) = 0;
  uVar15 = *(undefined4 *)(uVar11 + 0x74);
  uVar14 = *(uint *)(uVar11 + 0x34);
  uVar5 = *(undefined4 *)(iVar10 + 0x60);
  iVar9 = *(int *)(uVar11 + 0x44);
  uVar12 = *(undefined4 *)(iVar13 + 0x44);
  *(undefined4 *)(iVar9 + 0x14) = uVar15;
  if (((uVar11 == 0) || (uVar14 == 0)) || (iVar4 = thunk_FUN_0e0bc9f8(0x18), iVar4 == 0)) {
    uVar5 = 0;
  }
  else {
    uVar12 = thunk_FUN_0e0c2814(iVar4 + 6,0,0x12,iVar4 + 6,iVar8,iVar13,iVar9,uVar12,uVar15);
    uVar7 = uVar14;
    if (0xf < uVar14) {
      uVar7 = 0x10;
    }
    *(char *)(iVar4 + 4) = (char)uVar14;
    *(char *)(iVar4 + 5) = (char)uVar5;
    thunk_FUN_0e0c27fa(uVar12,uVar11 << 1,uVar7);
    thunk_FUN_0e0c2154(DAT_0e0c3b04,iVar4);
    uVar5 = 1;
  }
  return uVar5;
}

