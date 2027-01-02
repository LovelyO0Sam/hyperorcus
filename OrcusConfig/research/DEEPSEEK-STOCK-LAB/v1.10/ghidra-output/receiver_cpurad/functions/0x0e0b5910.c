
undefined4 FUN_0e0b5910(uint param_1)

{
  undefined4 uVar1;
  
  if (((*(uint *)(DAT_0e0b5930 + 0x90) & 0xffff) >> 8) - 1 < param_1) {
    uVar1 = 0xffffffea;
  }
  else {
    uVar1 = FUN_0e0b58dc();
  }
  return uVar1;
}

