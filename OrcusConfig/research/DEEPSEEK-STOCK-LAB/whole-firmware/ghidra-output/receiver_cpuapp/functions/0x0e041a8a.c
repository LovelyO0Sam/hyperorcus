
uint FUN_0e041a8a(int *param_1,int param_2,undefined4 param_3,undefined4 param_4)

{
  int iVar1;
  uint uVar2;
  
  uVar2 = (uint)(param_2 - *param_1) / (uint)param_1[1];
  iVar1 = FUN_0e041a20(param_1,uVar2,param_3,0,param_4);
  if (iVar1 == 0) {
    uVar2 = 0xffffffea;
  }
  else if (param_2 != iVar1) {
    uVar2 = 0xffffffea;
  }
  return uVar2;
}

