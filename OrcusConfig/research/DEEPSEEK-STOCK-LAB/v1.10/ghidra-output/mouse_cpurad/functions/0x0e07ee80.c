
void FUN_0e07ee80(int param_1,undefined4 param_2,undefined4 param_3,undefined4 param_4)

{
  undefined4 uVar1;
  int iVar2;
  short sVar3;
  undefined4 local_14;
  int iStack_10;
  undefined4 local_c;
  
  if (*DAT_0e07eed8 != '\0') {
    *DAT_0e07eedc = (char)param_1;
    local_c = 3;
    local_14 = 3;
    iStack_10 = param_1;
    if ((param_1 != 4) ||
       (param_3 = 0,
       *(char *)((uint)*(byte *)(DAT_0e07eee0 + 4) * 0xe9 + DAT_0e07eee0 + 0x5d) == '\0')) {
      sVar3 = *DAT_0e07eee4;
      if (sVar3 == 0) {
        sVar3 = 800;
      }
      local_c = param_4;
      local_c = FUN_0e085f08(param_1,sVar3,param_3,DAT_0e07eee4,param_1);
    }
    uVar1 = DAT_0e07eee8;
    while (iVar2 = FUN_0e087df0(uVar1,&local_14,0,0), iVar2 != 0) {
      thunk_FUN_0e085686(uVar1);
    }
  }
  return;
}

