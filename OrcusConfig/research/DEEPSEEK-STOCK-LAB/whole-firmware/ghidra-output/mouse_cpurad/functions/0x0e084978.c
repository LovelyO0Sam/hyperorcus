
void FUN_0e084978(int param_1,undefined4 param_2,undefined4 param_3)

{
  int iVar1;
  undefined8 uVar2;
  int local_c;
  undefined4 uStack_8;
  
  local_c = param_1;
  uStack_8 = param_3;
  uVar2 = FUN_0e079da8(&local_c);
  iVar1 = (int)uVar2 + local_c * 4;
  *(uint *)(iVar1 + 0x80) =
       *(uint *)(iVar1 + 0x80) & 0x7fffffff | (int)((ulonglong)uVar2 >> 0x20) << 0x1f;
  return;
}

