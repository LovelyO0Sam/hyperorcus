
void FUN_0e077b1c(char *param_1,undefined4 param_2,undefined4 param_3,undefined4 param_4)

{
  undefined1 uVar1;
  
  if (*param_1 != '\0') {
    return;
  }
  if (((param_1[3] == '\0') || (param_1[2] == '\0')) || (param_1[1] == '\0')) {
    FUN_0e085e4a(DAT_0e077b58,0,1);
    uVar1 = 1;
  }
  else {
    thunk_FUN_0e085e3c(DAT_0e077b58,1);
    uVar1 = 0;
  }
  FUN_0e0828fc(param_2,uVar1,0,param_4);
  return;
}

