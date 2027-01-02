
undefined1 FUN_0e074e1c(uint param_1,undefined4 *param_2)

{
  undefined1 uVar1;
  
  if (param_1 < 2) {
    *param_2 = *(undefined4 *)(DAT_0e074e34 + param_1 * 4);
    uVar1 = *(undefined1 *)(DAT_0e074e38 + param_1);
  }
  else {
    uVar1 = 0;
  }
  return uVar1;
}

