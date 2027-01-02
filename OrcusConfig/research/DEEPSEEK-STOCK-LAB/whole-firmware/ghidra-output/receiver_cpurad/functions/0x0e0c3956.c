
/* WARNING: Globals starting with '_' overlap smaller symbols at the same address */

undefined4 FUN_0e0c3956(undefined4 *param_1,int param_2,int param_3,int param_4)

{
  char cVar1;
  int *piVar2;
  int iVar3;
  undefined4 uVar4;
  int iVar5;
  int iVar6;
  undefined2 *puVar7;
  uint uVar8;
  int unaff_r4;
  int iVar9;
  int unaff_r5;
  int iVar10;
  undefined4 *unaff_r6;
  uint uVar11;
  undefined4 uVar12;
  undefined4 unaff_r7;
  uint uVar13;
  undefined4 uVar14;
  
  param_1 = (undefined4 *)*param_1;
  *(int *)(unaff_r5 + 0x44) = param_2;
  param_1 = (undefined4 *)*param_1;
  *(int *)(unaff_r5 + 0x44) = param_2;
  *(undefined4 *)(param_4 + 0x44) = unaff_r7;
  *(char *)(unaff_r4 + 0x19) = (char)unaff_r5;
  piVar2 = (int *)*param_1;
  *(int *)(unaff_r5 + 0x44) = param_2 + 0x5f;
  iVar3 = *piVar2;
  *(int *)(unaff_r5 + 0x44) = param_2 + 0xbe;
  *(undefined4 *)(param_4 + 0x44) = unaff_r7;
  *(char *)(unaff_r4 + 0x19) = (char)unaff_r5;
  iVar3 = *(int *)(iVar3 + 0x5f);
  *(int *)(unaff_r5 + 0x44) = param_2 + 0xbe;
  cVar1 = (char)iVar3 + '_';
  *(char *)(iVar3 + 0x73) = cVar1;
  unaff_r6[9] = param_4;
  *(char *)(unaff_r5 + 0xd) = cVar1;
  unaff_r6[0x19] = param_4;
  _Reserved3 = *(int *)(unaff_r5 + 0x44);
  uVar4 = *unaff_r6;
  uVar11 = (uint)*(byte *)(_Reserved3 + 1);
  uVar13 = unaff_r5 * 2;
  *(int *)(unaff_r5 + 100) = _Reserved3;
  *(char *)(uVar11 + 9) = (char)uVar4;
  *(uint *)(unaff_r5 + 0x74) = uVar11;
  *(int *)(uVar11 + 0x14) = param_3 + 0x90;
  *(char *)(_Reserved3 + 1) = (char)uVar13;
  *(char *)(_Reserved3 + 1) = (char)uVar13;
  *(uint *)(uVar13 + 0x30) = uVar11 ^ uVar13;
  iVar5 = *(int *)(*(int *)(*(int *)((uVar11 ^ uVar13) + 0xb8) + 0xe2) + 0xe1);
  iVar6 = iVar5 + 0x69;
  *(char *)(iVar5 + 0x75) = (char)iVar6;
  iVar3 = iRam00000064;
  *(char *)(iVar5 + 0x75) = (char)iVar6;
  *(int *)(uRam00000074 + 0x34) = iVar3;
  iVar9 = *(int *)(uVar11 + 0x14);
  *(uint *)(uVar11 + 0x54) = uVar11;
  *(int *)(iVar5 + 0xc9) = iVar6;
  *(char *)(iVar9 + 0xd) = (char)iVar3;
  iVar3 = iRam00000064;
  _BusFault = 0;
  *(int *)(iVar5 + 0xc9) = iVar6;
  *(char *)(iVar9 + 0xd) = (char)iVar3;
  *(int *)(iVar9 + 0x34) = iVar3;
  iVar9 = *(int *)(uVar11 + 0x14);
  *(uint *)(uVar11 + 0x54) = uVar11;
  *(int *)(iVar5 + 0xc9) = iVar6;
  *(char *)(iVar9 + 0xd) = (char)(iVar3 + 0x2d);
  *(int *)(iVar9 + 0x34) = iVar3 + 0x2d;
  iVar3 = *(int *)(uVar11 + 0x14);
  *(uint *)(uVar11 + 0x54) = uVar11;
  puVar7 = (undefined2 *)((iVar5 + 0x96) * 0x10000);
  *(undefined2 **)(uVar11 + 0x14) = puVar7;
  *(undefined1 *)(iVar3 + 9) = uRam00000001;
  iVar3 = _Reserved3;
  _BusFault = CONCAT11(uRam00000001,BusFault);
  uRam00000001 = 0;
  iVar6 = (int)_Reserved3;
  iVar5 = *(int *)(uVar11 + 0x74);
  *(undefined1 *)(iVar6 + 0xd) = 0;
  uRam0000000d = 0;
  *(char *)(iVar5 + 0x11) = (char)iVar3;
  iVar5 = uRam00000074;
  iVar9 = *(int *)(uVar11 + 0x14);
  uRam00000074 = uVar11;
  *(undefined1 *)(iVar9 + 1) = 0;
  *puVar7 = (short)iVar5;
  *(undefined4 *)(iVar9 + 0x20) = 0x72;
  iVar10 = *(int *)(uVar11 + 0x14);
  *(int *)(iVar10 + 0x44) = iVar9;
  *(char *)(iVar9 + 0xd) = (char)iVar3;
  *(char *)(iVar10 + 0x18) = (char)iVar10;
  SysTick = 0x30;
  *(undefined1 *)(iVar5 + 0xd) = 0;
  uVar14 = *(undefined4 *)(uVar11 + 0x74);
  uVar13 = *(uint *)(uVar11 + 0x34);
  uVar4 = *(undefined4 *)(iVar10 + 0x60);
  iVar3 = *(int *)(uVar11 + 0x44);
  uVar12 = *(undefined4 *)(iVar9 + 0x44);
  *(undefined4 *)(iVar3 + 0x14) = uVar14;
  if (((uVar11 == 0) || (uVar13 == 0)) || (iVar5 = thunk_FUN_0e0bc9f8(0x18), iVar5 == 0)) {
    uVar4 = 0;
  }
  else {
    uVar12 = thunk_FUN_0e0c2814(iVar5 + 6,0,0x12,iVar5 + 6,iVar6,iVar9,iVar3,uVar12,uVar14);
    uVar8 = uVar13;
    if (0xf < uVar13) {
      uVar8 = 0x10;
    }
    *(char *)(iVar5 + 4) = (char)uVar13;
    *(char *)(iVar5 + 5) = (char)uVar4;
    thunk_FUN_0e0c27fa(uVar12,uVar11 << 1,uVar8);
    thunk_FUN_0e0c2154(DAT_0e0c3b04,iVar5);
    uVar4 = 1;
  }
  return uVar4;
}

