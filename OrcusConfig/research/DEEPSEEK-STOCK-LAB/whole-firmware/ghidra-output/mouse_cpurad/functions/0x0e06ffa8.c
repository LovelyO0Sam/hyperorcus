
uint FUN_0e06ffa8(uint param_1)

{
  byte *pbVar1;
  uint uVar2;
  
  uVar2 = 0;
  pbVar1 = DAT_0e06ffc4;
  do {
    if (*pbVar1 == param_1) {
      return uVar2 & 0xff;
    }
    uVar2 = uVar2 + 1;
    pbVar1 = pbVar1 + 1;
  } while (uVar2 != 7);
  return 1;
}

