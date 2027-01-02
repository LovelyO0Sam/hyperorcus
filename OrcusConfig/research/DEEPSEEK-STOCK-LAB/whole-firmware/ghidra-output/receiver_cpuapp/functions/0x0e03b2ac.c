
void FUN_0e03b2ac(undefined4 param_1,undefined4 param_2,undefined4 param_3)

{
  int iVar1;
  int local_c;
  undefined4 uStack_8;
  
  local_c = 0x44;
  uStack_8 = param_3;
  iVar1 = FUN_0e03b28c(&local_c);
  iVar1 = iVar1 + local_c * 4;
  *(uint *)(iVar1 + 0x80) = DAT_0e03b2d4 & *(uint *)(iVar1 + 0x80) | 3;
  return;
}

