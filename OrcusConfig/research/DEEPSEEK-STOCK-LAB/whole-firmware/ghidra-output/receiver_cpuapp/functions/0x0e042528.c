
undefined4 FUN_0e042528(undefined4 param_1,uint param_2,uint param_3)

{
  if (((param_2 < 0x200000) && (param_3 <= 0x200000 - param_2)) &&
     (((param_3 | param_2 + 0xe000000) & 0xf) == 0)) {
    FUN_0e042fe0(param_2 + 0xe000000,0xff);
    DataMemoryBarrier(0x1f);
    return 0;
  }
  return 0xffffffea;
}

