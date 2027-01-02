
undefined4 FUN_0e084508(uint *param_1,uint *param_2)

{
  ushort uVar1;
  undefined4 uVar2;
  
  if ((*param_1 < *param_2) || (*(char *)((int)param_2 + 5) < '\0')) {
    return 0xffffffea;
  }
  uVar1 = (ushort)param_2[1] & 0x7fff;
  uVar2 = 1;
  if (uVar1 != 1) {
    if ((uVar1 + 0x7fff & 0x7fff) < 19999) {
      if (uVar1 < 0x1e) {
        uVar2 = 0xffffffea;
      }
      else {
        uVar2 = 1;
      }
      return uVar2;
    }
    uVar2 = 0;
  }
  return uVar2;
}

