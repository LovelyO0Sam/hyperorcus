
void FUN_0e0799ac(uint param_1)

{
  undefined4 *puVar1;
  undefined4 *puVar2;
  undefined4 *puVar3;
  int iVar4;
  
  if (((param_1 < 0x140) && (iVar4 = *(int *)(DAT_0e0799f0 + (param_1 >> 5) * 4), iVar4 != 0)) &&
     (puVar1 = *(undefined4 **)(*(int *)(iVar4 + 0x10) + 4), puVar1 != (undefined4 *)0x0)) {
    puVar3 = (undefined4 *)*puVar1;
    while (puVar1 != (undefined4 *)0x0) {
      if ((puVar1[2] & 1 << (param_1 & 0x1f)) != 0) {
        (*(code *)puVar1[1])(iVar4);
      }
      if (puVar3 == (undefined4 *)0x0) {
        puVar2 = puVar3;
      }
      else {
        puVar2 = (undefined4 *)*puVar3;
      }
      puVar1 = puVar3;
      puVar3 = puVar2;
    }
  }
  return;
}

