
int FUN_0e0813c0(int param_1,int param_2)

{
  int iVar1;
  int iVar2;
  
  if (param_1 == 0) {
    *(char *)(param_2 + 8) = *(char *)(param_2 + 8) + '\x01';
    param_1 = param_2;
  }
  else {
    iVar2 = param_1;
    do {
      iVar1 = iVar2;
      iVar2 = *(int *)(iVar1 + 4);
    } while (iVar2 != 0);
    FUN_0e0813aa(iVar1);
  }
  return param_1;
}

