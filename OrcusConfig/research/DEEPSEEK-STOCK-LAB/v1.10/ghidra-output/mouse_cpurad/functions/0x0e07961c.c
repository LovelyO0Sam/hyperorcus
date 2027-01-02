
undefined4 FUN_0e07961c(int param_1,undefined4 param_2,undefined4 *param_3)

{
  uint uVar1;
  undefined4 uVar2;
  
  uVar1 = FUN_0e079420();
  if ((int)uVar1 < 0) {
    uVar2 = 0xffffffea;
  }
  else {
    *param_3 = **(undefined4 **)(param_1 + 4);
    uVar2 = 0;
    *(undefined2 *)(param_3 + 1) = *(undefined2 *)(DAT_0e079644 + (uVar1 & 0xff) * 4);
  }
  return uVar2;
}

