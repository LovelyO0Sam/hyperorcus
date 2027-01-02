
void FUN_0e077b44(char *param_1,undefined4 param_2,undefined4 param_3,undefined4 param_4)

{
  undefined1 uVar1;
  
  if (*param_1 != '\0') {
    return;
  }
  if (((param_1[3] == '\0') || (param_1[2] == '\0')) || (param_1[1] == '\0')) {
    FUN_0e085eb6(DAT_0e077b80,0,1);
    uVar1 = 1;
  }
  else {
    thunk_FUN_0e085ea8(DAT_0e077b80,1);
    uVar1 = 0;
  }
  FUN_0e082968(param_2,uVar1,0,param_4);
  return;
}

