
undefined4 FUN_0e0bab20(uint *param_1)

{
  int iVar1;
  undefined4 uVar2;
  uint *puVar3;
  byte bVar4;
  uint uVar5;
  uint uVar6;
  
  uVar5 = *param_1;
  uVar6 = param_1[5];
  iVar1 = FUN_0e0c1d9c();
  if (iVar1 == 0xf) {
    if ((uVar5 & -uVar6 & 0xffffff) >> 0x10 != (-param_1[5] >> 0x10 & 0x92)) {
      bVar4 = 0;
      do {
        uVar5 = FUN_0e0c1da4();
        if (uVar5 <= bVar4) {
          return 0;
        }
        puVar3 = (uint *)FUN_0e0bab08((uint)bVar4);
        bVar4 = bVar4 + 1;
      } while (*puVar3 != *param_1);
    }
    uVar2 = DAT_0e0bab70;
  }
  else {
    uVar2 = DAT_0e0bab74;
  }
  return uVar2;
}

