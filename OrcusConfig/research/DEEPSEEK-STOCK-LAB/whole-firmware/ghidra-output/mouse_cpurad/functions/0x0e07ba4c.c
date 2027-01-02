
undefined4 FUN_0e07ba4c(uint param_1,uint param_2)

{
  byte bVar1;
  int iVar2;
  int iVar3;
  uint uVar4;
  
  iVar3 = DAT_0e07bac8;
  iVar2 = DAT_0e07bac0;
  if (*(int *)(DAT_0e07bac0 + 0x10) != 0) {
    return DAT_0e07bad0;
  }
  if ((param_1 & 0xe0000000) != 0x20000000) {
    return DAT_0e07bad4;
  }
  uVar4 = (uint)*(byte *)(DAT_0e07bac0 + 100);
  if ((param_2 != uVar4 * (param_2 / uVar4)) || ((short)param_2 < 1)) {
    return DAT_0e07bad8;
  }
  bVar1 = *(byte *)(DAT_0e07bac0 + 0x60);
  if (bVar1 < 6) {
    if (bVar1 < 4) {
      if (bVar1 != 2) {
        return DAT_0e07bac4;
      }
      if (uVar4 == param_2) {
        *(uint *)(DAT_0e07bac0 + 8) = param_1;
        *(uint *)(iVar2 + 0xc) = uVar4;
        return DAT_0e07bacc;
      }
      return DAT_0e07bad8;
    }
  }
  else {
    if (bVar1 != 6) {
      return DAT_0e07bac4;
    }
    *(uint *)(DAT_0e07bac8 + 0x62c) = param_1;
    *(uint *)(iVar3 + 0x630) = param_2 << 1;
  }
  if (*(int *)(iVar2 + 8) == 0) {
    *(uint *)(iVar2 + 8) = param_1;
    *(uint *)(iVar2 + 0xc) = param_2;
  }
  else {
    *(uint *)(iVar2 + 0x10) = param_1;
    *(uint *)(iVar2 + 0x14) = param_2;
  }
  return DAT_0e07bacc;
}

