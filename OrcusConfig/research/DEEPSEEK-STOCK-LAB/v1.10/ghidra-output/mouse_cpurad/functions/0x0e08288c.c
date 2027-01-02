
void FUN_0e08288c(int param_1,int param_2)

{
  uint *puVar1;
  
  puVar1 = (uint *)(*(int *)(param_1 + 0x10) + 0xa0);
  if (param_2 == 0) {
    *puVar1 = *puVar1 & 0xfffffffb;
    return;
  }
  *puVar1 = *puVar1 | 4;
  return;
}

