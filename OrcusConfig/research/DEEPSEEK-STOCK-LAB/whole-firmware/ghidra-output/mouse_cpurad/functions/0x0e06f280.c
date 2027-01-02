
undefined4 FUN_0e06f280(uint param_1,undefined4 param_2,undefined4 param_3,undefined4 param_4)

{
  int iVar1;
  int iVar2;
  uint uVar3;
  int iVar4;
  uint uVar5;
  int iVar6;
  int iVar7;
  int iVar8;
  
  iVar1 = DAT_0e06f330;
  iVar7 = 0;
  iVar6 = DAT_0e06f330 + -0x1f;
  iVar8 = DAT_0e06f330;
  do {
    iVar2 = iVar7 * 0x44 + iVar6;
    if (*(ushort *)(iVar2 + 0x19) == param_1) {
      uVar5 = *(uint *)(iVar2 + 0x1b);
      uVar3 = *(int *)(iVar2 + 0x57) - 0x1a9000;
      iVar4 = iVar6 + (uVar3 >> 0x10) * 4;
      *(uint *)(iVar4 + 8) = 1 << ((uVar3 & 0xffff) >> 0xb) | *(uint *)(iVar4 + 8);
      *(int *)(iVar1 + -0xb) = *(int *)(iVar1 + -0xb) + -1;
      *(undefined1 *)(iVar2 + 0x19) = 0xff;
      *(undefined1 *)(iVar2 + 0x1a) = 0xff;
      *(undefined1 *)(iVar2 + 0x57) = 0;
      *(undefined1 *)(iVar2 + 0x58) = 0;
      *(undefined1 *)(iVar2 + 0x59) = 0;
      *(undefined1 *)(iVar2 + 0x5a) = 0;
      *(undefined1 *)(iVar2 + 0x1b) = 0;
      *(undefined1 *)(iVar2 + 0x1c) = 0;
      *(undefined1 *)(iVar2 + 0x1d) = 0;
      *(undefined1 *)(iVar2 + 0x1e) = 0;
      *(undefined1 *)(iVar2 + 0x5b) = 0;
      *(undefined1 *)(iVar2 + 0x5c) = 0;
      FUN_0e08864a(iVar8,0,0x38,0xffffffff,param_4);
      *(uint *)(iVar1 + -0x1b) = *(int *)(iVar1 + -0x1b) + (uVar5 & 0xfffff800) + 0x800;
      FUN_0e0737f4(0x20,0);
    }
    iVar7 = iVar7 + 1;
    FUN_0e06e6e0();
    iVar8 = iVar8 + 0x44;
  } while (iVar7 != 0x14);
  return 1;
}

