
void FUN_0e03f61c(int param_1)

{
  undefined4 *puVar1;
  undefined4 *puVar2;
  
  puVar2 = *(undefined4 **)(DAT_0e03f648 + (param_1 + 1) * 4);
  for (puVar1 = *(undefined4 **)(DAT_0e03f648 + param_1 * 4); puVar1 < puVar2; puVar1 = puVar1 + 2)
  {
    if (puVar1[1] == 0) {
      (*(code *)*puVar1)();
    }
    else if (-1 < (int)((uint)*(byte *)(puVar1[1] + 0x1c) << 0x1f)) {
      FUN_0e042a92();
    }
  }
  return;
}

