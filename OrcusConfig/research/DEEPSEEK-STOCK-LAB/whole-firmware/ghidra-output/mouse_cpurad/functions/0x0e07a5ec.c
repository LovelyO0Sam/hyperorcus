
uint FUN_0e07a5ec(uint param_1)

{
  return (param_1 & 0x1f) + (uint)*(byte *)(DAT_0e07a5fc + (param_1 >> 5)) & 0xff;
}

