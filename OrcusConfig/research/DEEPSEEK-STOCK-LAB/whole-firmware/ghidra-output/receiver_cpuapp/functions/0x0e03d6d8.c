
uint FUN_0e03d6d8(uint param_1,undefined4 param_2,undefined4 param_3,undefined4 param_4)

{
  int iVar1;
  code *pcVar2;
  
  iVar1 = DAT_0e03d6fc;
  if (param_1 == 10) {
    pcVar2 = *(code **)(*(int *)(DAT_0e03d6fc + 8) + 4);
    (*pcVar2)(DAT_0e03d6fc,0xd,param_3,pcVar2,param_4);
  }
  (**(code **)(*(int *)(iVar1 + 8) + 4))(DAT_0e03d6fc,param_1 & 0xff);
  return param_1;
}

