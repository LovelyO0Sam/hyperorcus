
undefined4 FUN_0e082c5e(int param_1)

{
  int iVar1;
  undefined4 uVar2;
  undefined4 *puVar3;
  
  puVar3 = *(undefined4 **)(param_1 + 8);
  (*(code *)puVar3[0xf])();
  iVar1 = FUN_0e082814(*(undefined4 *)(param_1 + 0x10));
  uVar2 = 0;
  if (iVar1 != 0) {
    if ((code *)*puVar3 == (code *)0x0) {
      uVar2 = 1;
    }
    else {
      uVar2 = (*(code *)*puVar3)(param_1);
    }
  }
  (*(code *)puVar3[0x10])(param_1);
  return uVar2;
}

