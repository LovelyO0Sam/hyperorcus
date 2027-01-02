
int FUN_0e0baf10(undefined4 param_1,uint param_2,undefined4 param_3,undefined4 param_4)

{
  int iVar1;
  uint uVar2;
  undefined2 local_3c;
  undefined2 local_3a;
  undefined1 auStack_38 [36];
  
  iVar1 = FUN_0e0c2360();
  if ((iVar1 == 0) && (iVar1 = FUN_0e0baefc(), iVar1 != 0)) {
    iVar1 = FUN_0e0bae80(param_1,param_2);
    return iVar1;
  }
  if (param_2 < 0x21) {
    local_3c = 0x5c;
    local_3a = (undefined2)param_2;
    FUN_0e0c27fa(auStack_38,param_1,param_2);
    iVar1 = FUN_0e0bb370(DAT_0e0baf74,&local_3c,param_3,param_4);
    if (iVar1 == 0) {
      iVar1 = FUN_0e0baefc();
      if (iVar1 == 0) {
        return 0;
      }
      uVar2 = FUN_0e0bba0c(DAT_0e0baf78);
      return (uVar2 >> 0x1f) << 1;
    }
  }
  return 2;
}

