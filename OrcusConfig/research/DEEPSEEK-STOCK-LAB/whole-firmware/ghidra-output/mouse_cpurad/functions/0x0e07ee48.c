
void FUN_0e07ee48(int param_1,undefined4 param_2,undefined4 param_3,undefined4 param_4)

{
  undefined4 uVar1;
  int iVar2;
  short sVar3;
  undefined4 local_14;
  int iStack_10;
  undefined4 local_c;
  
  if (*DAT_0e07eea0 != '\0') {
    *DAT_0e07eea4 = (char)param_1;
    local_c = 3;
    local_14 = 3;
    iStack_10 = param_1;
    if ((param_1 != 4) ||
       (param_3 = 0,
       *(char *)((uint)*(byte *)(DAT_0e07eea8 + 4) * 0xe9 + DAT_0e07eea8 + 0x5d) == '\0')) {
      sVar3 = *DAT_0e07eeac;
      if (sVar3 == 0) {
        sVar3 = 800;
      }
      local_c = param_4;
      local_c = FUN_0e085e9c(param_1,sVar3,param_3,DAT_0e07eeac,param_1);
    }
    uVar1 = DAT_0e07eeb0;
    while (iVar2 = thunk_FUN_0e07d3e0(uVar1,&local_14,0,0), iVar2 != 0) {
      thunk_FUN_0e08561a(uVar1);
    }
  }
  return;
}

