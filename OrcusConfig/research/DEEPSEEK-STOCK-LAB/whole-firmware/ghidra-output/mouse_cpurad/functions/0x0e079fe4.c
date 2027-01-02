
undefined4 FUN_0e079fe4(undefined4 param_1,undefined4 param_2,undefined4 param_3,undefined4 param_4)

{
  int iVar1;
  undefined8 uVar2;
  
  uVar2 = FUN_0e07caec(param_1,param_2,0,param_4,param_4);
  if ((int)uVar2 == 0) {
    iVar1 = FUN_0e07d7b8(DAT_0e07a014,(int)((ulonglong)uVar2 >> 0x20),0x3d09,0);
    if (iVar1 < 0) {
      return 0xffffff8c;
    }
    if (*DAT_0e07a018 == '\0') {
      return 0;
    }
  }
  return 0xfffffffb;
}

