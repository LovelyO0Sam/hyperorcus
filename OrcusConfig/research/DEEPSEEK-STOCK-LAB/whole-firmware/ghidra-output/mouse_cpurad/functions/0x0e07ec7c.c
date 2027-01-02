
void FUN_0e07ec7c(undefined4 param_1)

{
  undefined4 uVar1;
  int iVar2;
  undefined4 local_14;
  undefined4 uStack_10;
  undefined4 local_c;
  
  uVar1 = DAT_0e07ecb0;
  if (*DAT_0e07ecac != '\0') {
    local_14 = 1;
    uStack_10 = 0;
    local_c = 0;
    while (iVar2 = thunk_FUN_0e07d3e0(uVar1,&local_14,0,0,param_1), iVar2 != 0) {
      thunk_FUN_0e08561a(uVar1);
    }
  }
  return;
}

