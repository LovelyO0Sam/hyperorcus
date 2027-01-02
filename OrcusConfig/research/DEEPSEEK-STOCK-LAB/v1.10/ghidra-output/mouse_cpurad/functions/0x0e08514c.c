
undefined4 FUN_0e08514c(uint param_1,int param_2,uint *param_3)

{
  undefined4 uVar1;
  uint uVar2;
  
  uVar2 = 1 << (param_2 - 0x100U >> 2 & 0xff);
  uVar1 = 0;
  if ((param_1 & uVar2) != 0) {
    uVar1 = 0;
    if (*(int *)(&DAT_5f982000 + param_2) != 0) {
      *(int *)(&DAT_5f982000 + param_2) = 0;
      uVar1 = 1;
      *param_3 = *param_3 | uVar2;
    }
  }
  return uVar1;
}

