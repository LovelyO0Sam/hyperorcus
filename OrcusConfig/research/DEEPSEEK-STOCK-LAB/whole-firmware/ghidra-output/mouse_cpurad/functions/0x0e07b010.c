
undefined4 FUN_0e07b010(undefined4 *param_1)

{
  uint uVar1;
  
  do {
    uVar1 = DAT_0e07b038[1];
  } while (0x3fffffff < uVar1);
  *param_1 = *DAT_0e07b038;
  param_1[1] = uVar1 & 0xfffff;
  return DAT_0e07b03c;
}

