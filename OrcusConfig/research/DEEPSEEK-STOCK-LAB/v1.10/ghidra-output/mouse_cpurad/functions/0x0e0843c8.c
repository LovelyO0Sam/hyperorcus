
void FUN_0e0843c8(int param_1,undefined4 param_2)

{
  uint *puVar1;
  
  *(undefined4 *)(param_1 + 0x1c) = param_2;
  puVar1 = (uint *)(param_1 + (uint)*(byte *)(param_1 + 0x20) * -0x24 + -0x1c);
  *puVar1 = *puVar1 | 1 << (uint)*(byte *)(param_1 + 0x20);
  FUN_0e08436e();
  return;
}

