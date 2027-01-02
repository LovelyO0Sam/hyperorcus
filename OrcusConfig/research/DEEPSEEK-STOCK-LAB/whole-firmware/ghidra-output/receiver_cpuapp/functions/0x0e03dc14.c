
undefined4 FUN_0e03dc14(undefined4 param_1,uint param_2,undefined4 param_3,undefined4 param_4)

{
  undefined4 uVar1;
  
  if (param_2 < 0x20) {
    *(undefined4 *)(DAT_0e03dc30 + param_2 * 4) = param_3;
    uVar1 = 0;
    *(undefined4 *)(DAT_0e03dc34 + param_2 * 4) = param_4;
  }
  else {
    uVar1 = 0xffffffea;
  }
  return uVar1;
}

