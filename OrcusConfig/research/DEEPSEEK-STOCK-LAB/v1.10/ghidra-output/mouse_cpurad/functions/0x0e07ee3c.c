
void FUN_0e07ee3c(undefined4 param_1,undefined4 param_2)

{
  undefined4 uVar1;
  int iVar2;
  undefined4 local_14;
  undefined4 local_10;
  undefined4 local_c;
  
  uVar1 = DAT_0e07ee78;
  if (*DAT_0e07ee70 != '\0') {
    local_14 = 2;
    *DAT_0e07ee74 = (short)param_1;
    *DAT_0e07ee7c = (short)param_2;
    local_10 = param_1;
    local_c = param_2;
    while (iVar2 = FUN_0e087df0(uVar1,&local_14,0,0,param_1), iVar2 != 0) {
      thunk_FUN_0e085686(uVar1);
    }
  }
  return;
}

