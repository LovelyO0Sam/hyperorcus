
short FUN_0e0708c0(char param_1)

{
  short sVar1;
  
  if ((byte)(param_1 - 1) < 4) {
    sVar1 = *(short *)(DAT_0e0708e0 + (uint)(byte)(param_1 - 1) * 2);
  }
  else {
    sVar1 = 0xbe;
  }
  if (*DAT_0e0708e4 != '\0') {
    sVar1 = sVar1 * 10;
  }
  return sVar1;
}

