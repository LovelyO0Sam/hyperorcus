
void FUN_0e06c6f0(uint param_1)

{
  int iVar1;
  undefined8 uVar2;
  uint local_c;
  
  local_c = param_1;
  iVar1 = FUN_0e06c678(&local_c);
  *(int *)(iVar1 + 0x20) = 1 << (local_c & 0xff);
  local_c = param_1;
  iVar1 = FUN_0e06c678(&local_c);
  iVar1 = iVar1 + local_c * 4;
  *(uint *)(iVar1 + 0x80) = *(uint *)(iVar1 + 0x80) & 0xfffffffd;
  FUN_0e06c698(param_1);
  local_c = param_1;
  uVar2 = FUN_0e06c678(&local_c);
  iVar1 = (int)uVar2 + local_c * 4;
  *(uint *)(iVar1 + 0x80) =
       DAT_0e06c74c & *(uint *)(iVar1 + 0x80) | (int)((ulonglong)uVar2 >> 0x20) << 0x10 | 0xc;
  return;
}

