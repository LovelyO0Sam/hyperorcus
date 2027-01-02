
/* WARNING: Globals starting with '_' overlap smaller symbols at the same address */

undefined4 FUN_0e0c396c(int *param_1,undefined4 param_2,int param_3,int param_4)

{
  char cVar1;
  int iVar2;
  undefined4 uVar3;
  int iVar4;
  int iVar5;
  undefined2 *puVar6;
  uint uVar7;
  int unaff_r4;
  int iVar8;
  int unaff_r5;
  int iVar9;
  undefined4 *unaff_r6;
  uint uVar10;
  undefined4 uVar11;
  undefined4 unaff_r7;
  uint uVar12;
  undefined4 uVar13;
  
  iVar2 = *param_1;
  *(undefined4 *)(unaff_r5 + 0x44) = param_2;
  *(undefined4 *)(param_4 + 0x44) = unaff_r7;
  *(char *)(unaff_r4 + 0x19) = (char)unaff_r5;
  iVar2 = *(int *)(iVar2 + 0x5f);
  *(undefined4 *)(unaff_r5 + 0x44) = param_2;
  cVar1 = (char)iVar2 + '_';
  *(char *)(iVar2 + 0x73) = cVar1;
  unaff_r6[9] = param_4;
  *(char *)(unaff_r5 + 0xd) = cVar1;
  unaff_r6[0x19] = param_4;
  _Reserved3 = *(int *)(unaff_r5 + 0x44);
  uVar3 = *unaff_r6;
  uVar10 = (uint)*(byte *)(_Reserved3 + 1);
  uVar12 = unaff_r5 * 2;
  *(int *)(unaff_r5 + 100) = _Reserved3;
  *(char *)(uVar10 + 9) = (char)uVar3;
  *(uint *)(unaff_r5 + 0x74) = uVar10;
  *(int *)(uVar10 + 0x14) = param_3 + 0x31;
  *(char *)(_Reserved3 + 1) = (char)uVar12;
  *(char *)(_Reserved3 + 1) = (char)uVar12;
  *(uint *)(uVar12 + 0x30) = uVar10 ^ uVar12;
  iVar4 = *(int *)(*(int *)(*(int *)((uVar10 ^ uVar12) + 0xb8) + 0xe2) + 0xe1);
  iVar5 = iVar4 + 0x69;
  *(char *)(iVar4 + 0x75) = (char)iVar5;
  iVar2 = iRam00000064;
  *(char *)(iVar4 + 0x75) = (char)iVar5;
  *(int *)(uRam00000074 + 0x34) = iVar2;
  iVar8 = *(int *)(uVar10 + 0x14);
  *(uint *)(uVar10 + 0x54) = uVar10;
  *(int *)(iVar4 + 0xc9) = iVar5;
  *(char *)(iVar8 + 0xd) = (char)iVar2;
  iVar2 = iRam00000064;
  _BusFault = 0;
  *(int *)(iVar4 + 0xc9) = iVar5;
  *(char *)(iVar8 + 0xd) = (char)iVar2;
  *(int *)(iVar8 + 0x34) = iVar2;
  iVar8 = *(int *)(uVar10 + 0x14);
  *(uint *)(uVar10 + 0x54) = uVar10;
  *(int *)(iVar4 + 0xc9) = iVar5;
  *(char *)(iVar8 + 0xd) = (char)(iVar2 + 0x2d);
  *(int *)(iVar8 + 0x34) = iVar2 + 0x2d;
  iVar2 = *(int *)(uVar10 + 0x14);
  *(uint *)(uVar10 + 0x54) = uVar10;
  puVar6 = (undefined2 *)((iVar4 + 0x96) * 0x10000);
  *(undefined2 **)(uVar10 + 0x14) = puVar6;
  *(undefined1 *)(iVar2 + 9) = uRam00000001;
  iVar2 = _Reserved3;
  _BusFault = CONCAT11(uRam00000001,BusFault);
  uRam00000001 = 0;
  iVar5 = (int)_Reserved3;
  iVar4 = *(int *)(uVar10 + 0x74);
  *(undefined1 *)(iVar5 + 0xd) = 0;
  uRam0000000d = 0;
  *(char *)(iVar4 + 0x11) = (char)iVar2;
  iVar4 = uRam00000074;
  iVar8 = *(int *)(uVar10 + 0x14);
  uRam00000074 = uVar10;
  *(undefined1 *)(iVar8 + 1) = 0;
  *puVar6 = (short)iVar4;
  *(undefined4 *)(iVar8 + 0x20) = 0x72;
  iVar9 = *(int *)(uVar10 + 0x14);
  *(int *)(iVar9 + 0x44) = iVar8;
  *(char *)(iVar8 + 0xd) = (char)iVar2;
  *(char *)(iVar9 + 0x18) = (char)iVar9;
  SysTick = 0x30;
  *(undefined1 *)(iVar4 + 0xd) = 0;
  uVar13 = *(undefined4 *)(uVar10 + 0x74);
  uVar12 = *(uint *)(uVar10 + 0x34);
  uVar3 = *(undefined4 *)(iVar9 + 0x60);
  iVar2 = *(int *)(uVar10 + 0x44);
  uVar11 = *(undefined4 *)(iVar8 + 0x44);
  *(undefined4 *)(iVar2 + 0x14) = uVar13;
  if (((uVar10 == 0) || (uVar12 == 0)) || (iVar4 = thunk_FUN_0e0bc9f8(0x18), iVar4 == 0)) {
    uVar3 = 0;
  }
  else {
    uVar11 = thunk_FUN_0e0c2814(iVar4 + 6,0,0x12,iVar4 + 6,iVar5,iVar8,iVar2,uVar11,uVar13);
    uVar7 = uVar12;
    if (0xf < uVar12) {
      uVar7 = 0x10;
    }
    *(char *)(iVar4 + 4) = (char)uVar12;
    *(char *)(iVar4 + 5) = (char)uVar3;
    thunk_FUN_0e0c27fa(uVar11,uVar10 << 1,uVar7);
    thunk_FUN_0e0c2154(DAT_0e0c3b04,iVar4);
    uVar3 = 1;
  }
  return uVar3;
}

