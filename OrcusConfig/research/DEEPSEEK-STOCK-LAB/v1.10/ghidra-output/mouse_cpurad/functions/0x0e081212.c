
int FUN_0e081212(undefined4 param_1,undefined4 *param_2)

{
  int iVar1;
  int iVar2;
  
  iVar1 = FUN_0e074f9c(param_1,*(undefined1 *)(param_2 + 1));
  if ((((code *)*param_2 == (code *)0x0) || (-1 < iVar1)) ||
     (iVar2 = (*(code *)*param_2)(param_1,iVar1), iVar2 != 0)) {
    iVar1 = 0;
  }
  return iVar1;
}

