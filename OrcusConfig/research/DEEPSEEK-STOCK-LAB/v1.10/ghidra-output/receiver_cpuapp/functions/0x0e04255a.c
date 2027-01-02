
undefined4 FUN_0e04255a(undefined4 param_1,uint param_2,undefined4 param_3,uint param_4)

{
  undefined4 uVar1;
  
  if ((param_2 < 0x200000) && (param_4 <= 0x200000 - param_2)) {
    FUN_0e042fc6(param_3,param_2 + 0xe000000,param_4,0x200000 - param_2,param_4);
    uVar1 = 0;
  }
  else {
    uVar1 = 0xffffffea;
  }
  return uVar1;
}

