
void FUN_0e06d094(uint param_1)

{
  int iVar1;
  
  iVar1 = DAT_0e06d0b0 + (param_1 & 0x1f) * 4;
  *(uint *)(iVar1 + 0x80) = DAT_0e06d0b4 & *(uint *)(iVar1 + 0x80) | 3;
  return;
}

