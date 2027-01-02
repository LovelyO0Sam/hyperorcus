
undefined4 FUN_0e0ba270(uint *param_1,undefined1 *param_2,uint param_3)

{
  undefined4 uVar1;
  uint uVar2;
  uint uVar3;
  
  do {
    if ((*param_1 & param_3) == 0) {
      return DAT_0e0ba2b0;
    }
    uVar2 = 0x1f - LZCOUNT(*param_1 & param_3);
    uVar3 = *param_1;
    *param_1 = uVar3 & ~(1 << (uVar2 & 0xff));
    uVar1 = DAT_0e0ba2ac;
  } while (*param_1 == uVar3);
  *param_2 = (char)uVar2;
  return uVar1;
}

