
void FUN_0e06d790(int param_1,undefined4 param_2,int param_3,int param_4)

{
  int iVar1;
  undefined8 uVar2;
  int local_14;
  
  local_14 = param_1;
  uVar2 = FUN_0e06d770(&local_14);
  iVar1 = (int)uVar2 + local_14 * 4;
  *(uint *)(iVar1 + 0x80) =
       (uint)((ulonglong)uVar2 >> 0x20) | param_3 << 1 | param_4 << 8 |
       DAT_0e06d7c0 & *(uint *)(iVar1 + 0x80);
  return;
}

