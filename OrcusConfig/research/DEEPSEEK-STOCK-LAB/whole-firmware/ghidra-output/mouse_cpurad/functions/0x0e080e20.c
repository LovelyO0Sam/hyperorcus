
undefined4 FUN_0e080e20(uint *param_1)

{
  uint uVar1;
  uint uVar2;
  uint uVar3;
  uint uVar4;
  uint uVar5;
  
  if ((((param_1 != (uint *)0x0) && (uVar3 = *param_1, uVar3 != 0)) &&
      (uVar2 = param_1[2], uVar2 != 0)) && (uVar5 = param_1[5], uVar5 != 0)) {
    uVar1 = param_1[3];
    if (uVar1 < 4) {
      uVar1 = 4;
    }
    if ((((uVar3 == uVar1 * (uVar3 / uVar1)) && (uVar2 == uVar1 * (uVar2 / uVar1))) &&
        ((uVar4 = param_1[1], ((uVar5 | uVar4) & 3) == 0 &&
         ((0xb < param_1[4] && ((param_1[4] & 3) == 0)))))) &&
       ((uVar3 < uVar2 &&
        (((uVar4 == 0 || ((uVar3 < uVar4 && (uVar4 < uVar2)))) && (uVar2 < uVar5)))))) {
      if (uVar2 == uVar3 + uVar1) {
        return 0;
      }
      return 0xffffffea;
    }
  }
  return 0xffffffea;
}

