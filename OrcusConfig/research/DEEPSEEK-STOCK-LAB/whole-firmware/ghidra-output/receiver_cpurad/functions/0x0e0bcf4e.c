
undefined4 thunk_FUN_0e0b377c(undefined4 param_1)

{
  int iVar1;
  undefined4 uVar2;
  int iVar3;
  int iVar4;
  
  if (*DAT_0e0b378c == '\0') {
    return param_1;
  }
  iVar1 = *DAT_0e0b3790;
  iVar3 = *(int *)(*(int *)(*(int *)(iVar1 + 0x18) + 0x10) + 0x80);
  FUN_0e0be7de();
  if (iVar3 << 0x1e < 0) {
    if (((int)((uint)*(byte *)(iVar1 + 0x70) << 0x1c) < 0) &&
       ((int)((uint)*(byte *)(iVar1 + 0x70) << 0x1d) < 0)) {
      iVar3 = *(int *)(iVar1 + 0x18);
      iVar4 = *(int *)(iVar3 + 8);
      if (*(int *)(*(int *)(iVar3 + 0x10) + 0xa0) << 0x1e < 0) {
        (**(code **)(iVar4 + 0x3c))(iVar3);
        uVar2 = (**(code **)(iVar4 + 0x20))(iVar3);
        (**(code **)(iVar4 + 0x40))(iVar3);
      }
      else {
        uVar2 = 0xffffffff;
      }
    }
    else {
      uVar2 = 0xfffffff3;
    }
  }
  else {
    uVar2 = 0xffffff7a;
  }
  thunk_FUN_0e0bb5dc(iVar1 + 4);
  return uVar2;
}

