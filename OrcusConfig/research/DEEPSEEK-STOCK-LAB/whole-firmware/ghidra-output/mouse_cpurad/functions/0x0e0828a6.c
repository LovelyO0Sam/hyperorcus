
int FUN_0e0828a6(int *param_1,undefined4 param_2)

{
  int iVar1;
  int iVar2;
  undefined8 uVar3;
  
  uVar3 = FUN_0e07d6ec(param_1,param_2,0,0);
  iVar1 = (int)uVar3;
  if (iVar1 != 0) {
    while( true ) {
      iVar2 = (int)uVar3;
      if (*param_1 == 0) break;
      uVar3 = FUN_0e07d6ec(param_1,(int)((ulonglong)uVar3 >> 0x20),0,0);
      *(int *)(iVar2 + 4) = (int)uVar3;
      if ((int)uVar3 == 0) {
        return iVar1;
      }
    }
  }
  return iVar1;
}

