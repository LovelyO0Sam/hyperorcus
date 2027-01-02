
void FUN_0e0828d4(int param_1,byte param_2)

{
  *(byte *)(param_1 + 0x14) = *(byte *)(param_1 + 0x14) & 0xef | (param_2 & 1) << 4;
  return;
}

