
void FUN_0e06d0c8(uint param_1)

{
  int iVar1;
  
  iVar1 = DAT_0e06d0e4 + (param_1 & 0x1f) * 4;
  *(uint *)(iVar1 + 0x80) = DAT_0e06d0e8 & *(uint *)(iVar1 + 0x80) | 3;
  return;
}

