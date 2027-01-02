
undefined4 FUN_0e03c2f4(undefined1 param_1,undefined4 param_2,undefined4 param_3,undefined4 param_4)

{
  undefined4 uVar1;
  int iVar2;
  
  if (*DAT_0e03c32c != 0) {
    uVar1 = FUN_0e03c128(0);
    iVar2 = *DAT_0e03c330;
    *(undefined1 *)(iVar2 + 0xe000) = param_1;
    iVar2 = FUN_0e03c278((undefined1 *)(iVar2 + 0xe000),1,uVar1,uVar1,param_4);
    if (iVar2 == 0) {
      return 0;
    }
    FUN_0e03c128(1);
  }
  return 1;
}

