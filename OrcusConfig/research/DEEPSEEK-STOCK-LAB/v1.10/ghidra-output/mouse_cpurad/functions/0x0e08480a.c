
undefined4 FUN_0e08480a(undefined4 param_1,uint param_2,undefined4 param_3,uint param_4)

{
  if (((param_2 < 0x200000) && (param_4 <= 0x200000 - param_2)) &&
     (((param_4 | param_2 + 0xe000000) & 0xf) == 0)) {
    FUN_0e088668(param_2 + 0xe000000,param_3);
    DataMemoryBarrier(0x1f);
    return 0;
  }
  return 0xffffffea;
}

