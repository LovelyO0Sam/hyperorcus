
/* WARNING: Globals starting with '_' overlap smaller symbols at the same address */

undefined4 FUN_0e0c38fc(undefined4 param_1,int param_2)

{
  byte bVar1;
  undefined1 uVar2;
  char cVar3;
  undefined4 *puVar4;
  int *piVar5;
  int iVar6;
  undefined2 *puVar7;
  int iVar8;
  uint uVar9;
  undefined4 uVar10;
  int iVar11;
  int unaff_r4;
  int unaff_r5;
  int iVar12;
  undefined4 *unaff_r6;
  uint uVar13;
  undefined4 uVar14;
  int unaff_r7;
  int iVar15;
  uint uVar16;
  undefined4 uVar17;
  int unaff_r8;
  
  param_2 = param_2 + 0xd9;
  uVar10 = unaff_r6[0x10];
  *(int *)(unaff_r5 + 0x54) = unaff_r5;
  iVar12 = *(int *)(unaff_r5 + 0x74);
  bVar1 = *(byte *)((int)unaff_r6 + 5);
  iVar8 = bVar1 + 0x40;
  *(undefined4 **)(unaff_r4 + 0x9d) = unaff_r6;
  iVar6 = _FUN_0e0c3a34;
  *(short *)((int)unaff_r6 + iVar12) = (short)param_2;
  *(short *)(iVar8 + param_2) = (short)uVar10 + 0x31;
  iVar12 = FUN_0e0c3a26;
  puVar4 = (undefined4 *)((int)unaff_r6 + 0x5f);
  *(char *)((int)puVar4 + iVar6) = (char)puVar4;
  *(short *)(param_2 + iVar12) = (short)puVar4;
  iVar15 = -iVar8 * unaff_r7;
  *(short *)(param_2 * 2) = (short)iVar15;
  *(char *)((int)puVar4 * 2 + 1) = (char)param_2;
  iVar15 = iVar15 + 0x36;
  iVar12 = -(int)puVar4;
  iVar11 = (int)unaff_r6 + unaff_r8 + 0x32;
  puVar4 = (undefined4 *)*puVar4;
  *(int *)(unaff_r8 + 0x44) = iVar12;
  *(int *)(iVar11 + 0x44) = iVar15;
  uVar2 = (undefined1)unaff_r8;
  *(undefined1 *)(iVar6 + 0x19) = uVar2;
  puVar4 = (undefined4 *)*puVar4;
  *(int *)(unaff_r8 + 0x44) = iVar12;
  puVar4 = (undefined4 *)*puVar4;
  *(int *)(unaff_r8 + 0x44) = iVar12;
  *(int *)(iVar11 + 0x44) = iVar15;
  *(undefined1 *)(iVar6 + 0x19) = uVar2;
  piVar5 = (int *)*puVar4;
  *(int *)(unaff_r8 + 0x44) = iVar12 + 0x5f;
  iVar8 = *piVar5;
  *(int *)(unaff_r8 + 0x44) = iVar12 + 0xbe;
  *(int *)(iVar11 + 0x44) = iVar15;
  *(undefined1 *)(iVar6 + 0x19) = uVar2;
  iVar6 = *(int *)(iVar8 + 0x5f);
  *(int *)(unaff_r8 + 0x44) = iVar12 + 0xbe;
  cVar3 = (char)iVar6 + '_';
  *(char *)(iVar6 + 0x73) = cVar3;
  unaff_r6[9] = iVar11;
  *(char *)(unaff_r8 + 0xd) = cVar3;
  unaff_r6[0x19] = iVar11;
  _Reserved3 = *(int *)(unaff_r8 + 0x44);
  uVar10 = *unaff_r6;
  uVar13 = (uint)*(byte *)(_Reserved3 + 1);
  uVar16 = unaff_r8 * 2;
  *(int *)(unaff_r8 + 100) = _Reserved3;
  *(char *)(uVar13 + 9) = (char)uVar10;
  *(uint *)(unaff_r8 + 0x74) = uVar13;
  *(uint *)(uVar13 + 0x14) = bVar1 + 0x12f;
  *(char *)(_Reserved3 + 1) = (char)uVar16;
  *(char *)(_Reserved3 + 1) = (char)uVar16;
  *(uint *)(uVar16 + 0x30) = uVar13 ^ uVar16;
  iVar6 = *(int *)(*(int *)(*(int *)((uVar13 ^ uVar16) + 0xb8) + 0xe2) + 0xe1);
  iVar8 = iVar6 + 0x69;
  *(char *)(iVar6 + 0x75) = (char)iVar8;
  iVar12 = iRam00000064;
  *(char *)(iVar6 + 0x75) = (char)iVar8;
  *(int *)(uRam00000074 + 0x34) = iVar12;
  iVar11 = *(int *)(uVar13 + 0x14);
  *(uint *)(uVar13 + 0x54) = uVar13;
  *(int *)(iVar6 + 0xc9) = iVar8;
  *(char *)(iVar11 + 0xd) = (char)iVar12;
  iVar12 = iRam00000064;
  _BusFault = 0;
  *(int *)(iVar6 + 0xc9) = iVar8;
  *(char *)(iVar11 + 0xd) = (char)iVar12;
  *(int *)(iVar11 + 0x34) = iVar12;
  iVar11 = *(int *)(uVar13 + 0x14);
  *(uint *)(uVar13 + 0x54) = uVar13;
  *(int *)(iVar6 + 0xc9) = iVar8;
  *(char *)(iVar11 + 0xd) = (char)(iVar12 + 0x2d);
  *(int *)(iVar11 + 0x34) = iVar12 + 0x2d;
  iVar12 = *(int *)(uVar13 + 0x14);
  *(uint *)(uVar13 + 0x54) = uVar13;
  puVar7 = (undefined2 *)((iVar6 + 0x96) * 0x10000);
  *(undefined2 **)(uVar13 + 0x14) = puVar7;
  *(undefined1 *)(iVar12 + 9) = uRam00000001;
  iVar12 = _Reserved3;
  _BusFault = CONCAT11(uRam00000001,BusFault);
  uRam00000001 = 0;
  iVar8 = (int)_Reserved3;
  iVar6 = *(int *)(uVar13 + 0x74);
  *(undefined1 *)(iVar8 + 0xd) = 0;
  uRam0000000d = 0;
  *(char *)(iVar6 + 0x11) = (char)iVar12;
  iVar6 = uRam00000074;
  iVar11 = *(int *)(uVar13 + 0x14);
  uRam00000074 = uVar13;
  *(undefined1 *)(iVar11 + 1) = 0;
  *puVar7 = (short)iVar6;
  *(undefined4 *)(iVar11 + 0x20) = 0x72;
  iVar15 = *(int *)(uVar13 + 0x14);
  *(int *)(iVar15 + 0x44) = iVar11;
  *(char *)(iVar11 + 0xd) = (char)iVar12;
  *(char *)(iVar15 + 0x18) = (char)iVar15;
  SysTick = 0x30;
  *(undefined1 *)(iVar6 + 0xd) = 0;
  uVar17 = *(undefined4 *)(uVar13 + 0x74);
  uVar16 = *(uint *)(uVar13 + 0x34);
  uVar10 = *(undefined4 *)(iVar15 + 0x60);
  iVar12 = *(int *)(uVar13 + 0x44);
  uVar14 = *(undefined4 *)(iVar11 + 0x44);
  *(undefined4 *)(iVar12 + 0x14) = uVar17;
  if (((uVar13 == 0) || (uVar16 == 0)) || (iVar6 = thunk_FUN_0e0bc9f8(0x18), iVar6 == 0)) {
    uVar10 = 0;
  }
  else {
    uVar14 = thunk_FUN_0e0c2814(iVar6 + 6,0,0x12,iVar6 + 6,iVar8,iVar11,iVar12,uVar14,uVar17);
    uVar9 = uVar16;
    if (0xf < uVar16) {
      uVar9 = 0x10;
    }
    *(char *)(iVar6 + 4) = (char)uVar16;
    *(char *)(iVar6 + 5) = (char)uVar10;
    thunk_FUN_0e0c27fa(uVar14,uVar13 << 1,uVar9);
    thunk_FUN_0e0c2154(DAT_0e0c3b04,iVar6);
    uVar10 = 1;
  }
  return uVar10;
}

