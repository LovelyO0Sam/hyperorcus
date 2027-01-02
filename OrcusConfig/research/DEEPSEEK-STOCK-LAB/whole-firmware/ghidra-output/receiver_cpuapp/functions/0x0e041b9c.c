
void FUN_0e041b9c(int *param_1,undefined4 param_2,undefined4 param_3)

{
  int iVar1;
  undefined4 local_14;
  undefined4 uStack_10;
  
  local_14 = 0;
  uStack_10 = param_3;
  iVar1 = FUN_0e041a8a(*param_1 + 0x20,param_2,&local_14,0,param_1);
  if (iVar1 < 0) {
    return;
  }
  FUN_0e041b4e(param_1,iVar1,local_14,param_3);
  return;
}

