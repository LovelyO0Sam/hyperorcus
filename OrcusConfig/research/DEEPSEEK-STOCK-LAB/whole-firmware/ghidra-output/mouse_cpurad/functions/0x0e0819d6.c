
byte FUN_0e0819d6(byte *param_1)

{
  byte bVar1;
  
  bVar1 = 0;
  if (*(short *)(param_1 + 6) != 0) {
    bVar1 = *param_1 >> 7;
  }
  return bVar1;
}

