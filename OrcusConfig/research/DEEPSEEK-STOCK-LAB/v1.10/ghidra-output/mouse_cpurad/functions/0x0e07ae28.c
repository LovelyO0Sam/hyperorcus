
undefined4 FUN_0e07ae28(int *param_1,undefined4 param_2,undefined4 param_3,undefined4 param_4)

{
  byte bVar1;
  uint uVar2;
  undefined4 uVar3;
  uint uVar4;
  int iVar5;
  uint uVar6;
  int iVar7;
  int iVar8;
  uint uVar9;
  
  iVar8 = DAT_0e07aeb8;
  bVar1 = *(byte *)(param_1 + 1);
  iVar5 = (uint)bVar1 * 0xb0 + DAT_0e07aeb8;
  if (*(char *)(iVar5 + 0xac) == '\0') {
    FUN_0e0886b6(iVar5 + 0x10,0,0x80,iVar5,param_4);
    uVar6 = (uint)*(byte *)(param_1 + 1) * 0xc;
    uVar2 = (uint)*(byte *)(DAT_0e07aebc + uVar6 + 9);
    iVar5 = *param_1;
    uVar9 = *(uint *)(DAT_0e07aebc + uVar6);
    for (uVar4 = 0; uVar9 != uVar4; uVar4 = uVar4 + 1) {
      iVar7 = (uVar4 & 0xff) * 4 + 0x100;
      uVar6 = 1 << (uVar4 & 0xff);
      if ((uVar6 & uVar2 << 0x15) != 0) {
        *(undefined4 *)(iVar5 + iVar7) = 0;
        uVar6 = *(uint *)(iVar5 + iVar7);
      }
    }
    if (uVar2 != 0) {
      *(undefined4 *)(iVar5 + 0x154) = 0;
      uVar6 = *(uint *)(iVar5 + 0x154);
    }
    if (iVar5 == DAT_0e07aec0) {
      uVar3 = 0x27;
    }
    else {
      uVar3 = 0x69;
    }
    FUN_0e07580c(uVar3,uVar4,iVar5,uVar6);
    uVar3 = DAT_0e07aec4;
    iVar8 = (uint)bVar1 * 0xb0 + iVar8;
    *(undefined1 *)(iVar8 + 0xac) = 1;
    *(undefined4 *)(iVar8 + 0x98) = 1;
  }
  else {
    uVar3 = DAT_0e07aec8;
  }
  return uVar3;
}

