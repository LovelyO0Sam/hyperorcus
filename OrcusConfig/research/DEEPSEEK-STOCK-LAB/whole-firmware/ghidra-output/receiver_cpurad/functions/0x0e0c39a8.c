
/* WARNING: Globals starting with '_' overlap smaller symbols at the same address */

undefined4 FUN_0e0c39a8(undefined4 param_1,undefined4 param_2,undefined4 param_3)

{
  int iVar1;
  int iVar2;
  undefined2 *puVar3;
  undefined4 uVar4;
  uint uVar5;
  uint uVar6;
  int unaff_r4;
  int iVar7;
  int iVar8;
  int iVar9;
  uint unaff_r6;
  undefined4 uVar10;
  uint unaff_r7;
  undefined4 uVar11;
  
  *(undefined4 *)(unaff_r6 + 0x14) = param_3;
  *(char *)(unaff_r4 + 1) = (char)unaff_r7;
  *(char *)(unaff_r4 + 1) = (char)unaff_r7;
  *(uint *)(unaff_r7 + 0x30) = unaff_r6 ^ unaff_r7;
  iVar1 = *(int *)(*(int *)(*(int *)((unaff_r6 ^ unaff_r7) + 0xb8) + 0xe2) + 0xe1);
  iVar2 = iVar1 + 0x69;
  _Reserved3 = unaff_r4;
  *(char *)(iVar1 + 0x75) = (char)iVar2;
  iVar8 = iRam00000064;
  *(char *)(iVar1 + 0x75) = (char)iVar2;
  *(int *)(uRam00000074 + 0x34) = iVar8;
  iVar7 = *(int *)(unaff_r6 + 0x14);
  *(uint *)(unaff_r6 + 0x54) = unaff_r6;
  *(int *)(iVar1 + 0xc9) = iVar2;
  *(char *)(iVar7 + 0xd) = (char)iVar8;
  iVar8 = iRam00000064;
  _BusFault = 0;
  *(int *)(iVar1 + 0xc9) = iVar2;
  *(char *)(iVar7 + 0xd) = (char)iVar8;
  *(int *)(iVar7 + 0x34) = iVar8;
  iVar7 = *(int *)(unaff_r6 + 0x14);
  *(uint *)(unaff_r6 + 0x54) = unaff_r6;
  *(int *)(iVar1 + 0xc9) = iVar2;
  *(char *)(iVar7 + 0xd) = (char)(iVar8 + 0x2d);
  *(int *)(iVar7 + 0x34) = iVar8 + 0x2d;
  iVar8 = *(int *)(unaff_r6 + 0x14);
  *(uint *)(unaff_r6 + 0x54) = unaff_r6;
  puVar3 = (undefined2 *)((iVar1 + 0x96) * 0x10000);
  *(undefined2 **)(unaff_r6 + 0x14) = puVar3;
  *(undefined1 *)(iVar8 + 9) = uRam00000001;
  iVar8 = _Reserved3;
  _BusFault = CONCAT11(uRam00000001,BusFault);
  uRam00000001 = 0;
  iVar2 = (int)_Reserved3;
  iVar1 = *(int *)(unaff_r6 + 0x74);
  *(undefined1 *)(iVar2 + 0xd) = 0;
  uRam0000000d = 0;
  *(undefined1 *)(iVar1 + 0x11) = (char)iVar8;
  iVar1 = uRam00000074;
  iVar7 = *(int *)(unaff_r6 + 0x14);
  uRam00000074 = unaff_r6;
  *(undefined1 *)(iVar7 + 1) = 0;
  *puVar3 = (short)iVar1;
  *(undefined4 *)(iVar7 + 0x20) = 0x72;
  iVar9 = *(int *)(unaff_r6 + 0x14);
  *(int *)(iVar9 + 0x44) = iVar7;
  *(char *)(iVar7 + 0xd) = (char)iVar8;
  *(char *)(iVar9 + 0x18) = (char)iVar9;
  SysTick = 0x30;
  *(undefined1 *)(iVar1 + 0xd) = 0;
  uVar11 = *(undefined4 *)(unaff_r6 + 0x74);
  uVar5 = *(uint *)(unaff_r6 + 0x34);
  uVar4 = *(undefined4 *)(iVar9 + 0x60);
  iVar8 = *(int *)(unaff_r6 + 0x44);
  uVar10 = *(undefined4 *)(iVar7 + 0x44);
  *(undefined4 *)(iVar8 + 0x14) = uVar11;
  if (((unaff_r6 << 1 == 0) || (uVar5 == 0)) || (iVar1 = thunk_FUN_0e0bc9f8(0x18), iVar1 == 0)) {
    uVar4 = 0;
  }
  else {
    uVar10 = thunk_FUN_0e0c2814(iVar1 + 6,0,0x12,iVar1 + 6,iVar2,iVar7,iVar8,uVar10,uVar11);
    uVar6 = uVar5;
    if (0xf < uVar5) {
      uVar6 = 0x10;
    }
    *(char *)(iVar1 + 4) = (char)uVar5;
    *(char *)(iVar1 + 5) = (char)uVar4;
    thunk_FUN_0e0c27fa(uVar10,unaff_r6 << 1,uVar6);
    thunk_FUN_0e0c2154(DAT_0e0c3b04,iVar1);
    uVar4 = 1;
  }
  return uVar4;
}

