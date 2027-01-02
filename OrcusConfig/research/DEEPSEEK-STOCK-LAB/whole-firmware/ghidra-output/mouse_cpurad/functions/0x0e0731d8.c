
undefined4 FUN_0e0731d8(int param_1,int param_2,undefined4 param_3,uint param_4,undefined4 param_5)

{
  if (param_2 != 2) {
    if ((param_2 != 3) || (param_4 < 0x40)) {
      return 0xffffff7a;
    }
    if (param_1 == *(int *)(DAT_0e073204 + 0xb8)) {
      thunk_FUN_23002e5c(param_5,0x40,param_3,*(int *)(DAT_0e073204 + 0xb8),param_4);
    }
  }
  return 0;
}

