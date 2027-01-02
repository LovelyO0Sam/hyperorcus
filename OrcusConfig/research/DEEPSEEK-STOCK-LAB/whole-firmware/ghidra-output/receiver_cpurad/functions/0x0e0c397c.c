
/* WARNING: Globals starting with '_' overlap smaller symbols at the same address */

undefined4 FUN_0e0c397c(int param_1,undefined4 param_2,int param_3,undefined4 param_4)

{
  undefined4 uVar1;
  int iVar2;
  int iVar3;
  undefined2 *puVar4;
  uint uVar5;
  int iVar6;
  int iVar7;
  int unaff_r5;
  int iVar8;
  undefined4 *unaff_r6;
  uint uVar9;
  undefined4 uVar10;
  uint uVar11;
  undefined4 uVar12;
  
  *(char *)(param_1 + 0x14) = (char)param_1;
  unaff_r6[9] = param_4;
  *(char *)(unaff_r5 + 0xd) = (char)param_1;
  unaff_r6[0x19] = param_4;
  _Reserved3 = *(int *)(unaff_r5 + 0x44);
  uVar1 = *unaff_r6;
  uVar9 = (uint)*(byte *)(_Reserved3 + 1);
  uVar11 = unaff_r5 * 2;
  *(int *)(unaff_r5 + 100) = _Reserved3;
  *(char *)(uVar9 + 9) = (char)uVar1;
  *(uint *)(unaff_r5 + 0x74) = uVar9;
  *(int *)(uVar9 + 0x14) = param_3 + 0x31;
  *(char *)(_Reserved3 + 1) = (char)uVar11;
  *(char *)(_Reserved3 + 1) = (char)uVar11;
  *(uint *)(uVar11 + 0x30) = uVar9 ^ uVar11;
  iVar2 = *(int *)(*(int *)(*(int *)((uVar9 ^ uVar11) + 0xb8) + 0xe2) + 0xe1);
  iVar3 = iVar2 + 0x69;
  *(char *)(iVar2 + 0x75) = (char)iVar3;
  iVar7 = iRam00000064;
  *(char *)(iVar2 + 0x75) = (char)iVar3;
  *(int *)(uRam00000074 + 0x34) = iVar7;
  iVar6 = *(int *)(uVar9 + 0x14);
  *(uint *)(uVar9 + 0x54) = uVar9;
  *(int *)(iVar2 + 0xc9) = iVar3;
  *(char *)(iVar6 + 0xd) = (char)iVar7;
  iVar7 = iRam00000064;
  _BusFault = 0;
  *(int *)(iVar2 + 0xc9) = iVar3;
  *(char *)(iVar6 + 0xd) = (char)iVar7;
  *(int *)(iVar6 + 0x34) = iVar7;
  iVar6 = *(int *)(uVar9 + 0x14);
  *(uint *)(uVar9 + 0x54) = uVar9;
  *(int *)(iVar2 + 0xc9) = iVar3;
  *(char *)(iVar6 + 0xd) = (char)(iVar7 + 0x2d);
  *(int *)(iVar6 + 0x34) = iVar7 + 0x2d;
  iVar7 = *(int *)(uVar9 + 0x14);
  *(uint *)(uVar9 + 0x54) = uVar9;
  puVar4 = (undefined2 *)((iVar2 + 0x96) * 0x10000);
  *(undefined2 **)(uVar9 + 0x14) = puVar4;
  *(undefined1 *)(iVar7 + 9) = uRam00000001;
  iVar7 = _Reserved3;
  _BusFault = CONCAT11(uRam00000001,BusFault);
  uRam00000001 = 0;
  iVar3 = (int)_Reserved3;
  iVar2 = *(int *)(uVar9 + 0x74);
  *(undefined1 *)(iVar3 + 0xd) = 0;
  uRam0000000d = 0;
  *(char *)(iVar2 + 0x11) = (char)iVar7;
  iVar2 = uRam00000074;
  iVar6 = *(int *)(uVar9 + 0x14);
  uRam00000074 = uVar9;
  *(undefined1 *)(iVar6 + 1) = 0;
  *puVar4 = (short)iVar2;
  *(undefined4 *)(iVar6 + 0x20) = 0x72;
  iVar8 = *(int *)(uVar9 + 0x14);
  *(int *)(iVar8 + 0x44) = iVar6;
  *(char *)(iVar6 + 0xd) = (char)iVar7;
  *(char *)(iVar8 + 0x18) = (char)iVar8;
  SysTick = 0x30;
  *(undefined1 *)(iVar2 + 0xd) = 0;
  uVar12 = *(undefined4 *)(uVar9 + 0x74);
  uVar11 = *(uint *)(uVar9 + 0x34);
  uVar1 = *(undefined4 *)(iVar8 + 0x60);
  iVar7 = *(int *)(uVar9 + 0x44);
  uVar10 = *(undefined4 *)(iVar6 + 0x44);
  *(undefined4 *)(iVar7 + 0x14) = uVar12;
  if (((uVar9 == 0) || (uVar11 == 0)) || (iVar2 = thunk_FUN_0e0bc9f8(0x18), iVar2 == 0)) {
    uVar1 = 0;
  }
  else {
    uVar10 = thunk_FUN_0e0c2814(iVar2 + 6,0,0x12,iVar2 + 6,iVar3,iVar6,iVar7,uVar10,uVar12);
    uVar5 = uVar11;
    if (0xf < uVar11) {
      uVar5 = 0x10;
    }
    *(char *)(iVar2 + 4) = (char)uVar11;
    *(char *)(iVar2 + 5) = (char)uVar1;
    thunk_FUN_0e0c27fa(uVar10,uVar9 << 1,uVar5);
    thunk_FUN_0e0c2154(DAT_0e0c3b04,iVar2);
    uVar1 = 1;
  }
  return uVar1;
}

