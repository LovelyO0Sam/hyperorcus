
uint FUN_0e08280c(int param_1,int param_2,uint param_3,ushort param_4)

{
  byte bVar1;
  byte bVar2;
  uint uVar3;
  uint uVar4;
  
  bVar1 = *(byte *)(param_1 + 0x12);
  uVar4 = (uint)bVar1;
  if (param_2 << 0x18 < 0) {
    bVar2 = bVar1 & 0x20;
    uVar3 = uVar4 & 0x20;
  }
  else {
    bVar2 = bVar1 & 0x40;
    uVar3 = uVar4 & 0x40;
  }
  if (bVar2 == 0) {
    return uVar3;
  }
  if ((*(ushort *)(param_1 + 0x10) & 0x7ff) < (param_4 & 0x7ff)) {
LAB_0e082870:
    uVar4 = 0;
  }
  else {
    param_3 = param_3 & 3;
    if (param_3 == 2) {
      return (uVar4 & 7) >> 2;
    }
    if (param_3 == 3) {
      if ((bVar1 & 2) == 0) {
        return uVar4 & 2;
      }
      if ((param_4 & 0x1800) == 0) {
        return 1;
      }
    }
    else {
      if (param_3 != 1) {
        return uVar4 & 1;
      }
      if ((bVar1 & 8) == 0) goto LAB_0e082870;
      if ((param_4 & 0x1800) == 0) {
        return 1;
      }
    }
    uVar4 = (uVar4 & 0x1f) >> 4;
  }
  return uVar4;
}

