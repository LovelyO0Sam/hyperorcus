
void FUN_0e084302(uint *param_1)

{
  uint uVar1;
  
  uVar1 = *param_1;
  *param_1 = uVar1 | 0x100;
  if ((uVar1 & 0x300) == 0) {
    FUN_0e07da7c(param_1 + 2);
    return;
  }
  return;
}

