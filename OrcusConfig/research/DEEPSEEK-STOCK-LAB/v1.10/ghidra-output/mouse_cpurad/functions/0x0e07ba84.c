
undefined4 FUN_0e07ba84(uint param_1,uint param_2)

{
  byte bVar1;
  int iVar2;
  int iVar3;
  uint uVar4;
  
  iVar3 = DAT_0e07bb00;
  iVar2 = DAT_0e07baf8;
  if (*(int *)(DAT_0e07baf8 + 0x10) != 0) {
    return DAT_0e07bb08;
  }
  if ((param_1 & 0xe0000000) != 0x20000000) {
    return DAT_0e07bb0c;
  }
  uVar4 = (uint)*(byte *)(DAT_0e07baf8 + 100);
  if ((param_2 != uVar4 * (param_2 / uVar4)) || ((short)param_2 < 1)) {
    return DAT_0e07bb10;
  }
  bVar1 = *(byte *)(DAT_0e07baf8 + 0x60);
  if (bVar1 < 6) {
    if (bVar1 < 4) {
      if (bVar1 != 2) {
        return DAT_0e07bafc;
      }
      if (uVar4 == param_2) {
        *(uint *)(DAT_0e07baf8 + 8) = param_1;
        *(uint *)(iVar2 + 0xc) = uVar4;
        return DAT_0e07bb04;
      }
      return DAT_0e07bb10;
    }
  }
  else {
    if (bVar1 != 6) {
      return DAT_0e07bafc;
    }
    *(uint *)(DAT_0e07bb00 + 0x62c) = param_1;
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
  return DAT_0e07bb04;
}

