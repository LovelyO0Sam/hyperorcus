
uint FUN_0e07a624(uint param_1)

{
  return (param_1 & 0x1f) + (uint)*(byte *)(DAT_0e07a634 + (param_1 >> 5)) & 0xff;
}

