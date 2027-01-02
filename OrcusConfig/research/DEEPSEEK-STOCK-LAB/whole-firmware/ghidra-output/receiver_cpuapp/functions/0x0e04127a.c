
void FUN_0e04127a(uint param_1,undefined4 param_2,undefined4 param_3)

{
  int iVar1;
  uint local_c;
  undefined4 uStack_8;
  
  local_c = param_1;
  uStack_8 = param_3;
  iVar1 = FUN_0e03c080(&local_c);
  *(int *)(iVar1 + 8) = 1 << (local_c & 0xff);
  return;
}

