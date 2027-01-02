
void FUN_0e08436e(uint *param_1)

{
  uint uVar1;
  
  uVar1 = *param_1;
  *param_1 = uVar1 | 0x100;
  if ((uVar1 & 0x300) == 0) {
    FUN_0e07dab4(param_1 + 2);
    return;
  }
  return;
}

