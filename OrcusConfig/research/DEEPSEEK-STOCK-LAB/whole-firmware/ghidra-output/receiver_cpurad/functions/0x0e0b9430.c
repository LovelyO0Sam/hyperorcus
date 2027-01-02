
uint FUN_0e0b9430(uint param_1)

{
  return (param_1 & 0x1f) + (uint)*(byte *)(DAT_0e0b9440 + (param_1 >> 5)) & 0xff;
}

