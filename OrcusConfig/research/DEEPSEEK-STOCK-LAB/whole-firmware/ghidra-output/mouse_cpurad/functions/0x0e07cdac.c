
int FUN_0e07cdac(undefined4 param_1,uint param_2,undefined4 param_3,undefined4 param_4)

{
  int iVar1;
  uint uVar2;
  undefined2 local_3c;
  undefined2 local_3a;
  undefined1 auStack_38 [36];
  
  iVar1 = FUN_0e0859e0();
  if ((iVar1 == 0) && (iVar1 = FUN_0e07cd98(), iVar1 != 0)) {
    iVar1 = FUN_0e07cd1c(param_1,param_2);
    return iVar1;
  }
  if (param_2 < 0x21) {
    local_3c = 0x5c;
    local_3a = (undefined2)param_2;
    FUN_0e0885fc(auStack_38,param_1,param_2);
    iVar1 = FUN_0e07d3e0(DAT_0e07ce10,&local_3c,param_3,param_4);
    if (iVar1 == 0) {
      iVar1 = FUN_0e07cd98();
      if (iVar1 == 0) {
        return 0;
      }
      uVar2 = FUN_0e07da7c(DAT_0e07ce14);
      return (uVar2 >> 0x1f) << 1;
    }
  }
  return 2;
}

