
void FUN_0e03c334(undefined4 param_1,int param_2,undefined4 param_3)

{
  int iVar1;
  int local_c;
  undefined4 uStack_8;
  
  local_c = param_2;
  uStack_8 = param_3;
  FUN_0e03c13c(0x4b);
  FUN_0e03c13c(0x46);
  FUN_0e03c13c(3);
  FUN_0e03c13c(5);
  FUN_0e03c13c(0xb);
  local_c = 6;
  iVar1 = FUN_0e03c080(&local_c);
  iVar1 = iVar1 + local_c * 4;
  *(uint *)(iVar1 + 0x80) = DAT_0e03c37c & *(uint *)(iVar1 + 0x80) | 0x40;
  return;
}

