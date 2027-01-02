
undefined4 FUN_0e08553e(int param_1)

{
  undefined4 *puVar1;
  
  if (((*(uint *)(param_1 + 8) | *(uint *)(param_1 + 0x14)) & 3) != 0) {
    return 0xffffffea;
  }
  *(undefined4 *)(param_1 + 0xc) = 0;
  for (puVar1 = (undefined4 *)
                (*(uint *)(param_1 + 0x14) * (*(int *)(param_1 + 0x10) + -1) +
                *(uint *)(param_1 + 8)); *(undefined4 **)(param_1 + 8) <= puVar1;
      puVar1 = (undefined4 *)((int)puVar1 - *(int *)(param_1 + 0x14))) {
    *puVar1 = *(undefined4 *)(param_1 + 0xc);
    *(undefined4 **)(param_1 + 0xc) = puVar1;
  }
  return 0;
}

