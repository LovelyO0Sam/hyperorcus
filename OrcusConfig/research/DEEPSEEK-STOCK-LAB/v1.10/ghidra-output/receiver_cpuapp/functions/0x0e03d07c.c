
undefined4 FUN_0e03d07c(uint param_1)

{
  undefined4 uVar1;
  
  if (((*(uint *)(DAT_0e03d09c + 0x90) & 0xffff) >> 8) - 1 < param_1) {
    uVar1 = 0xffffffea;
  }
  else {
    uVar1 = FUN_0e03d048();
  }
  return uVar1;
}

