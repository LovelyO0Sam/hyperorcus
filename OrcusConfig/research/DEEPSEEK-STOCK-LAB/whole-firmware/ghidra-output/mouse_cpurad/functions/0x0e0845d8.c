
undefined4 FUN_0e0845d8(int param_1,int param_2,undefined4 param_3)

{
  int iVar1;
  undefined4 uVar2;
  
  uVar2 = *(undefined4 *)(param_1 + 0x10);
  if ((param_2 == 0) || (iVar1 = FUN_0e0845ae(*(undefined4 *)(param_1 + 4)), iVar1 != 0)) {
    uVar2 = FUN_0e080ab0(uVar2,param_3);
    return uVar2;
  }
  return 0xffffffea;
}

