
undefined4 FUN_0e06daa0(undefined4 param_1,undefined4 param_2,undefined4 param_3,undefined4 param_4)

{
  int *piVar1;
  undefined4 *puVar2;
  
  piVar1 = DAT_0e06dad8;
  puVar2 = (undefined4 *)*DAT_0e06dad8;
  puVar2[0x1cf] = param_1;
  puVar2[0x1d0] = param_2;
  puVar2[0x1c1] = param_3;
  puVar2[0x1c2] = param_4;
  puVar2[0x42] = 0;
  *puVar2 = 1;
  FUN_0e07d7f0(DAT_0e06dadc,param_2,0xffffffff,0xffffffff);
  *(undefined4 *)(*piVar1 + 4) = 1;
  return 1;
}

