
uint FUN_0e079698(uint param_1,undefined4 param_2,undefined4 param_3,undefined4 param_4)

{
  int iVar1;
  int iVar2;
  undefined4 extraout_r1;
  
  iVar1 = DAT_0e0796d0;
  iVar2 = FUN_0e07512c(DAT_0e0796d0);
  if (-1 < iVar2) {
    if (param_1 == 10) {
      (**(code **)(*(int *)(iVar1 + 8) + 4))(iVar1,0xd);
    }
    (**(code **)(*(int *)(iVar1 + 8) + 4))(DAT_0e0796d0,param_1 & 0xff);
    FUN_0e081264(DAT_0e0796d0,extraout_r1,0x20,0,param_4);
  }
  return param_1;
}

