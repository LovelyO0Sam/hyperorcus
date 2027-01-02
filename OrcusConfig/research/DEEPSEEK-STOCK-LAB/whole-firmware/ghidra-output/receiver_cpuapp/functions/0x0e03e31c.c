
uint FUN_0e03e31c(uint param_1)

{
  return (param_1 & 0x1f) + (uint)*(byte *)(DAT_0e03e32c + (param_1 >> 5)) & 0xff;
}

