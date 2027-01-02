
undefined4 FUN_0e03c278(undefined4 param_1,undefined4 param_2,undefined4 param_3,undefined4 param_4)

{
  undefined4 *puVar1;
  
  puVar1 = DAT_0e03c2b4;
  *DAT_0e03c2b0 = 1;
  puVar1[0x1cf] = param_1;
  puVar1[0x1d0] = param_2;
  puVar1[0x1c1] = 0;
  puVar1[0x1c2] = 0;
  puVar1[0x42] = 0;
  *puVar1 = 1;
  FUN_0e03fbd4(DAT_0e03c2b8,param_2,0xffffffff,0xffffffff,param_4);
  puVar1[1] = 1;
  return 1;
}

