
undefined4 FUN_0e080c60(undefined4 *param_1,undefined4 param_2)

{
  undefined4 uVar1;
  
  param_1[2] = param_2;
  if ((param_1[1] & 3) == 3) {
    uVar1 = *param_1;
  }
  else {
    uVar1 = 0;
  }
  param_1[1] = 0;
  return uVar1;
}

