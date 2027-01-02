
void FUN_0e06c6cc(int param_1,undefined4 param_2,undefined4 param_3)

{
  int iVar1;
  int local_c;
  undefined4 uStack_8;
  
  local_c = param_1;
  uStack_8 = param_3;
  iVar1 = FUN_0e06c6ac(&local_c);
  iVar1 = iVar1 + local_c * 4;
  *(uint *)(iVar1 + 0x80) = DAT_0e06c6f4 & *(uint *)(iVar1 + 0x80) | 0xc;
  return;
}

