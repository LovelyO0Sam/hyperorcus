
void FUN_0e0757e4(short param_1)

{
  uint uVar1;
  
  uVar1 = (uint)param_1;
  if (-1 < (int)uVar1) {
    *(int *)(DAT_0e0757fc + (uVar1 >> 5) * 4) = 1 << (uVar1 & 0x1f);
  }
  return;
}

