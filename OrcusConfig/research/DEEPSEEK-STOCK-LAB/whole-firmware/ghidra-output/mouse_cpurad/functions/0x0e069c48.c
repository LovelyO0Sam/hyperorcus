
void FUN_0e069c48(int param_1,undefined4 param_2,int param_3)

{
  int iVar1;
  undefined8 uVar2;
  int local_c;
  
  local_c = param_1;
  uVar2 = FUN_0e069ae0(&local_c);
  iVar1 = (int)uVar2 + local_c * 4;
  *(uint *)(iVar1 + 0x80) =
       param_3 << 0x10 | (int)((ulonglong)uVar2 >> 0x20) << 2 |
       DAT_0e069c74 & *(uint *)(iVar1 + 0x80);
  return;
}

