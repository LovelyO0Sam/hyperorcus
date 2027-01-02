
undefined4 FUN_0e03eaf8(undefined4 *param_1)

{
  uint uVar1;
  
  do {
    uVar1 = DAT_0e03eb20[1];
  } while (0x3fffffff < uVar1);
  *param_1 = *DAT_0e03eb20;
  param_1[1] = uVar1 & 0xfffff;
  return DAT_0e03eb24;
}

