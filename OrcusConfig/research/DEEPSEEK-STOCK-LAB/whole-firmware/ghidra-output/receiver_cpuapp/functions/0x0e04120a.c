
void FUN_0e04120a(uint param_1,undefined4 param_2,undefined4 param_3)

{
  int iVar1;
  uint local_c;
  undefined4 uStack_8;
  
  local_c = param_1;
  uStack_8 = param_3;
  iVar1 = FUN_0e03b28c(&local_c);
  *(int *)(iVar1 + 4) = 1 << (local_c & 0xff);
  return;
}

