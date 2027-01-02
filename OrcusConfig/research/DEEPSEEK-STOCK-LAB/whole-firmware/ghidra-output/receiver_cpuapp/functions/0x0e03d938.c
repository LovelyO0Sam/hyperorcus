
void FUN_0e03d938(uint param_1)

{
  undefined4 *puVar1;
  uint uVar2;
  undefined4 *puVar3;
  undefined4 *puVar4;
  int iVar5;
  
  uVar2 = param_1 >> 5;
  if (uVar2 == 0) {
    iVar5 = DAT_0e03d984;
  }
  else if (uVar2 == 2) {
    iVar5 = DAT_0e03d988;
  }
  else {
    if (uVar2 != 9) {
      return;
    }
    iVar5 = DAT_0e03d98c;
  }
  puVar1 = *(undefined4 **)(*(int *)(iVar5 + 0x10) + 4);
  if (puVar1 != (undefined4 *)0x0) {
    puVar4 = (undefined4 *)*puVar1;
    while (puVar1 != (undefined4 *)0x0) {
      if ((puVar1[2] & 1 << (param_1 & 0x1f)) != 0) {
        (*(code *)puVar1[1])(iVar5);
      }
      if (puVar4 == (undefined4 *)0x0) {
        puVar3 = puVar4;
      }
      else {
        puVar3 = (undefined4 *)*puVar4;
      }
      puVar1 = puVar4;
      puVar4 = puVar3;
    }
  }
  return;
}

