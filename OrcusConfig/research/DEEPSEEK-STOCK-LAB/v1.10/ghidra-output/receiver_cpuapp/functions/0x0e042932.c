
void thunk_FUN_0e0428e6(int *param_1,undefined4 param_2)

{
  uint uVar1;
  int iVar2;
  undefined8 uVar3;
  
  uVar3 = FUN_0e03e3a0(param_2);
  if (((int)uVar3 == 0) || (uVar3 = FUN_0e03e388((int)((ulonglong)uVar3 >> 0x20)), (int)uVar3 != 0))
  {
    FUN_0e0428c8(param_2,0);
    return;
  }
  uVar1 = FUN_0e03e370((int)((ulonglong)uVar3 >> 0x20));
  *(int *)(*param_1 + 0x338) = 1 << (uVar1 & 0xff);
  iVar2 = *param_1 + (short)uVar1 * 4;
  *(uint *)(iVar2 + 0x510) = *(uint *)(iVar2 + 0x510) & 0xfffffffc;
  return;
}

