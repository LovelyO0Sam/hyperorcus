
undefined4 FUN_0e03f060(uint param_1)

{
  int iVar1;
  int iVar2;
  undefined4 uVar3;
  uint uVar4;
  uint uVar5;
  byte bVar6;
  uint uVar7;
  int iVar8;
  
  if (param_1 < 3) {
    iVar2 = FUN_0e03ed30();
    iVar1 = DAT_0e03f0f0;
    bVar6 = (byte)*(undefined4 *)(iVar2 + 0x14);
    if (param_1 == 1) {
      bVar6 = 2;
    }
    uVar4 = *(uint *)(DAT_0e03f0ec + 0x3c8);
    uVar5 = *(uint *)(&DAT_0fffe3cc + (uint)bVar6 * 4);
    uVar7 = *(uint *)(&DAT_0fffe3e4 + (uint)bVar6 * 4);
    *(undefined4 *)(DAT_0e03f0f0 + 0x480) = 1;
    *(uint *)(iVar1 + 0x440) = uVar4 & 0xff;
    *(uint *)(iVar1 + 0x444) = uVar5 & 0xffff;
    *(uint *)(iVar1 + 0x448) = uVar7 & 0xffff;
    *(undefined4 *)(iVar1 + 0x450) = 0;
    *(undefined4 *)(iVar1 + 0x480) = 0;
    iVar2 = FUN_0e03ed30(param_1);
    iVar8 = 50000;
    *(uint *)(iVar1 + 0x468) = *(uint *)(iVar2 + 0x10) & 0x1f;
    *(undefined4 *)(iVar1 + 0x14) = 1;
    *(undefined4 *)(iVar1 + 0x14) = 1;
    do {
      if (*(int *)(iVar1 + 0x110) != 0) {
        return 0;
      }
      thunk_FUN_0e042a5c(10);
      iVar8 = iVar8 + -1;
    } while (iVar8 != 0);
    uVar3 = 0xffffff8c;
  }
  else {
    uVar3 = 0xffffffea;
  }
  return uVar3;
}

