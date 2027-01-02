
void FUN_0e0802ec(undefined4 param_1,undefined4 param_2,undefined4 param_3)

{
  int iVar1;
  uint local_c;
  undefined4 uStack_8;
  
  local_c = 0x47;
  uStack_8 = param_3;
  iVar1 = FUN_0e069ae0(&local_c);
  *(int *)(iVar1 + 8) = 1 << (local_c & 0xff);
  return;
}

