
undefined4 FUN_0e0b1c8c(undefined4 param_1,undefined4 param_2,undefined4 param_3,undefined4 param_4)

{
  int iVar1;
  undefined1 *puVar2;
  code *pcVar3;
  
  puVar2 = DAT_0e0b1cf8;
  iVar1 = DAT_0e0b1cf4;
  if (*(int *)(DAT_0e0b1cf4 + 0x100) == 1) {
    *(undefined4 *)(DAT_0e0b1cf4 + 0x100) = 0;
    FUN_0e0b4f10(0,puVar2 + 1,*puVar2,iVar1,param_1,param_4);
    if (*(code **)(DAT_0e0b1cfc + 0x34) != (code *)0x0) {
      (**(code **)(DAT_0e0b1cfc + 0x34))();
    }
  }
  iVar1 = DAT_0e0b1cfc;
  if (*(int *)(DAT_0e0b1cf4 + 0x104) == 1) {
    *(undefined4 *)(DAT_0e0b1cf4 + 0x104) = 0;
    pcVar3 = *(code **)(iVar1 + 0x3c);
    if (pcVar3 != (code *)0x0) {
      (*pcVar3)();
    }
    pcVar3 = *(code **)(iVar1 + 0x38);
    if (pcVar3 != (code *)0x0) {
      (*pcVar3)();
    }
  }
  if (*(int *)(DAT_0e0b1cf4 + 0x108) == 1) {
    *(undefined4 *)(DAT_0e0b1cf4 + 0x108) = 0;
    if (*(code **)(DAT_0e0b1cfc + 0x3c) != (code *)0x0) {
      (**(code **)(DAT_0e0b1cfc + 0x3c))();
    }
  }
  thunk_FUN_0e0b52cc();
  return param_1;
}

