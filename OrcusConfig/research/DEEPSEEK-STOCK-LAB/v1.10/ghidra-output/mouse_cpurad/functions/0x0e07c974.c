
undefined4 FUN_0e07c974(uint *param_1)

{
  int iVar1;
  undefined4 uVar2;
  uint *puVar3;
  byte bVar4;
  uint uVar5;
  uint uVar6;
  
  uVar5 = *param_1;
  uVar6 = param_1[5];
  iVar1 = FUN_0e0852d6();
  if (iVar1 == 0xf) {
    if ((uVar5 & -uVar6 & 0xffffff) >> 0x10 != (-param_1[5] >> 0x10 & 0x92)) {
      bVar4 = 0;
      do {
        uVar5 = FUN_0e0852de();
        if (uVar5 <= bVar4) {
          return 0;
        }
        puVar3 = (uint *)FUN_0e07c95c((uint)bVar4);
        bVar4 = bVar4 + 1;
      } while (*puVar3 != *param_1);
    }
    uVar2 = DAT_0e07c9c4;
  }
  else {
    uVar2 = DAT_0e07c9c8;
  }
  return uVar2;
}

