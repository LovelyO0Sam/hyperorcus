
void FUN_0e0b570c(short param_1)

{
  uint uVar1;
  
  uVar1 = (uint)param_1;
  if (-1 < (int)uVar1) {
    *(int *)(DAT_0e0b5724 + (uVar1 >> 5) * 4) = 1 << (uVar1 & 0x1f);
  }
  return;
}

