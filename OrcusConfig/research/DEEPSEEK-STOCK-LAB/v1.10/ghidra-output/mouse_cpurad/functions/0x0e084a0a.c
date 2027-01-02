
int FUN_0e084a0a(undefined4 param_1,uint param_2,undefined4 param_3,undefined4 param_4)

{
  int iVar1;
  
  if (param_2 == 1) {
    iVar1 = FUN_0e07a0f8();
    if (iVar1 != 0) {
      return iVar1;
    }
    FUN_0e075028(param_1,3,0);
  }
  else {
    if (1 < param_2) {
      if (param_2 - 2 < 2) {
        return -0x86;
      }
      return -0x16;
    }
    FUN_0e075028(param_1,2,0,param_4,param_4);
    iVar1 = FUN_0e07a0f8(param_1,0);
    if (iVar1 != 0) {
      FUN_0e075028(param_1,3,0);
      return iVar1;
    }
  }
  return 0;
}

