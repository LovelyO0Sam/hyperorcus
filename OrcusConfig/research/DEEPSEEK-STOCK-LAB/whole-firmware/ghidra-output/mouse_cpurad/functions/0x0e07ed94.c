
void FUN_0e07ed94(undefined4 param_1)

{
  undefined4 uVar1;
  int iVar2;
  undefined4 local_14;
  undefined4 uStack_10;
  undefined4 local_c;
  
  uVar1 = DAT_0e07edc8;
  if (*DAT_0e07edc4 != '\0') {
    local_14 = 5;
    local_c = 0;
    uStack_10 = param_1;
    while (iVar2 = thunk_FUN_0e07d3e0(uVar1,&local_14,0,0,param_1), iVar2 != 0) {
      thunk_FUN_0e08561a(uVar1);
    }
  }
  return;
}

