
void FUN_0e07ee04(undefined4 param_1,undefined4 param_2)

{
  undefined4 uVar1;
  int iVar2;
  undefined4 local_14;
  undefined4 local_10;
  undefined4 local_c;
  
  uVar1 = DAT_0e07ee40;
  if (*DAT_0e07ee38 != '\0') {
    local_14 = 2;
    *DAT_0e07ee3c = (short)param_1;
    *DAT_0e07ee44 = (short)param_2;
    local_10 = param_1;
    local_c = param_2;
    while (iVar2 = thunk_FUN_0e07d3e0(uVar1,&local_14,0,0,param_1), iVar2 != 0) {
      thunk_FUN_0e08561a(uVar1);
    }
  }
  return;
}

