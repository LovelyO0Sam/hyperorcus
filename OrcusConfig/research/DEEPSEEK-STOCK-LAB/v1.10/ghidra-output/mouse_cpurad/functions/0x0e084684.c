
int FUN_0e084684(int param_1,int param_2,undefined4 param_3)

{
  int iVar1;
  undefined4 uVar2;
  
  uVar2 = *(undefined4 *)(param_1 + 0x10);
  if ((param_2 == 0) || (iVar1 = FUN_0e08461a(*(undefined4 *)(param_1 + 4)), iVar1 != 0)) {
    iVar1 = FUN_0e080c74(uVar2,param_3);
    if (iVar1 == -0x78) {
      iVar1 = FUN_0e080bca(uVar2);
      return iVar1;
    }
  }
  else {
    iVar1 = -0x16;
  }
  return iVar1;
}

