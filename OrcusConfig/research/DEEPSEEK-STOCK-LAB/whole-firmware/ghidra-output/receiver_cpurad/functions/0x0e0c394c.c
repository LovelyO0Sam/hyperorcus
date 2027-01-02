
/* WARNING: Globals starting with '_' overlap smaller symbols at the same address */

undefined4 FUN_0e0c394c(undefined4 *param_1,int param_2,int param_3,int param_4)

{
  undefined1 uVar1;
  char cVar2;
  int *piVar3;
  int iVar4;
  undefined4 uVar5;
  int iVar6;
  int iVar7;
  undefined2 *puVar8;
  uint uVar9;
  int unaff_r4;
  int iVar10;
  int unaff_r5;
  int iVar11;
  undefined4 *unaff_r6;
  uint uVar12;
  undefined4 uVar13;
  undefined4 unaff_r7;
  uint uVar14;
  undefined4 uVar15;
  
  param_1 = (undefined4 *)*param_1;
  *(int *)(unaff_r5 + 0x44) = param_2;
  *(undefined4 *)(param_4 + 0x44) = unaff_r7;
  uVar1 = (undefined1)unaff_r5;
  *(undefined1 *)(unaff_r4 + 0x19) = uVar1;
  param_1 = (undefined4 *)*param_1;
  *(int *)(unaff_r5 + 0x44) = param_2;
  param_1 = (undefined4 *)*param_1;
  *(int *)(unaff_r5 + 0x44) = param_2;
  *(undefined4 *)(param_4 + 0x44) = unaff_r7;
  *(undefined1 *)(unaff_r4 + 0x19) = uVar1;
  piVar3 = (int *)*param_1;
  *(int *)(unaff_r5 + 0x44) = param_2 + 0x5f;
  iVar4 = *piVar3;
  *(int *)(unaff_r5 + 0x44) = param_2 + 0xbe;
  *(undefined4 *)(param_4 + 0x44) = unaff_r7;
  *(undefined1 *)(unaff_r4 + 0x19) = uVar1;
  iVar4 = *(int *)(iVar4 + 0x5f);
  *(int *)(unaff_r5 + 0x44) = param_2 + 0xbe;
  cVar2 = (char)iVar4 + '_';
  *(char *)(iVar4 + 0x73) = cVar2;
  unaff_r6[9] = param_4;
  *(char *)(unaff_r5 + 0xd) = cVar2;
  unaff_r6[0x19] = param_4;
  _Reserved3 = *(int *)(unaff_r5 + 0x44);
  uVar5 = *unaff_r6;
  uVar12 = (uint)*(byte *)(_Reserved3 + 1);
  uVar14 = unaff_r5 * 2;
  *(int *)(unaff_r5 + 100) = _Reserved3;
  *(char *)(uVar12 + 9) = (char)uVar5;
  *(uint *)(unaff_r5 + 0x74) = uVar12;
  *(int *)(uVar12 + 0x14) = param_3 + 0xef;
  *(char *)(_Reserved3 + 1) = (char)uVar14;
  *(char *)(_Reserved3 + 1) = (char)uVar14;
  *(uint *)(uVar14 + 0x30) = uVar12 ^ uVar14;
  iVar6 = *(int *)(*(int *)(*(int *)((uVar12 ^ uVar14) + 0xb8) + 0xe2) + 0xe1);
  iVar7 = iVar6 + 0x69;
  *(char *)(iVar6 + 0x75) = (char)iVar7;
  iVar4 = iRam00000064;
  *(char *)(iVar6 + 0x75) = (char)iVar7;
  *(int *)(uRam00000074 + 0x34) = iVar4;
  iVar10 = *(int *)(uVar12 + 0x14);
  *(uint *)(uVar12 + 0x54) = uVar12;
  *(int *)(iVar6 + 0xc9) = iVar7;
  *(char *)(iVar10 + 0xd) = (char)iVar4;
  iVar4 = iRam00000064;
  _BusFault = 0;
  *(int *)(iVar6 + 0xc9) = iVar7;
  *(char *)(iVar10 + 0xd) = (char)iVar4;
  *(int *)(iVar10 + 0x34) = iVar4;
  iVar10 = *(int *)(uVar12 + 0x14);
  *(uint *)(uVar12 + 0x54) = uVar12;
  *(int *)(iVar6 + 0xc9) = iVar7;
  *(char *)(iVar10 + 0xd) = (char)(iVar4 + 0x2d);
  *(int *)(iVar10 + 0x34) = iVar4 + 0x2d;
  iVar4 = *(int *)(uVar12 + 0x14);
  *(uint *)(uVar12 + 0x54) = uVar12;
  puVar8 = (undefined2 *)((iVar6 + 0x96) * 0x10000);
  *(undefined2 **)(uVar12 + 0x14) = puVar8;
  *(undefined1 *)(iVar4 + 9) = uRam00000001;
  iVar4 = _Reserved3;
  _BusFault = CONCAT11(uRam00000001,BusFault);
  uRam00000001 = 0;
  iVar7 = (int)_Reserved3;
  iVar6 = *(int *)(uVar12 + 0x74);
  *(undefined1 *)(iVar7 + 0xd) = 0;
  uRam0000000d = 0;
  *(char *)(iVar6 + 0x11) = (char)iVar4;
  iVar6 = uRam00000074;
  iVar10 = *(int *)(uVar12 + 0x14);
  uRam00000074 = uVar12;
  *(undefined1 *)(iVar10 + 1) = 0;
  *puVar8 = (short)iVar6;
  *(undefined4 *)(iVar10 + 0x20) = 0x72;
  iVar11 = *(int *)(uVar12 + 0x14);
  *(int *)(iVar11 + 0x44) = iVar10;
  *(char *)(iVar10 + 0xd) = (char)iVar4;
  *(char *)(iVar11 + 0x18) = (char)iVar11;
  SysTick = 0x30;
  *(undefined1 *)(iVar6 + 0xd) = 0;
  uVar15 = *(undefined4 *)(uVar12 + 0x74);
  uVar14 = *(uint *)(uVar12 + 0x34);
  uVar5 = *(undefined4 *)(iVar11 + 0x60);
  iVar4 = *(int *)(uVar12 + 0x44);
  uVar13 = *(undefined4 *)(iVar10 + 0x44);
  *(undefined4 *)(iVar4 + 0x14) = uVar15;
  if (((uVar12 == 0) || (uVar14 == 0)) || (iVar6 = thunk_FUN_0e0bc9f8(0x18), iVar6 == 0)) {
    uVar5 = 0;
  }
  else {
    uVar13 = thunk_FUN_0e0c2814(iVar6 + 6,0,0x12,iVar6 + 6,iVar7,iVar10,iVar4,uVar13,uVar15);
    uVar9 = uVar14;
    if (0xf < uVar14) {
      uVar9 = 0x10;
    }
    *(char *)(iVar6 + 4) = (char)uVar14;
    *(char *)(iVar6 + 5) = (char)uVar5;
    thunk_FUN_0e0c27fa(uVar13,uVar12 << 1,uVar9);
    thunk_FUN_0e0c2154(DAT_0e0c3b04,iVar6);
    uVar5 = 1;
  }
  return uVar5;
}

