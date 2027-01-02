
uint FUN_0e0b9120(int param_1)

{
  uint uVar1;
  undefined1 *puVar2;
  undefined1 *puVar3;
  
  puVar2 = *(undefined1 **)(param_1 + 0x10);
  puVar3 = *(undefined1 **)(param_1 + 4);
  if (*DAT_0e0b9150 != '\0') {
    FUN_0e0b90a0();
  }
  if (puVar2[1] == '\0') {
    *puVar2 = 1;
    uVar1 = 0;
  }
  else {
    uVar1 = FUN_0e0b9050(*puVar3,1);
  }
  FUN_0e0b9088();
  return uVar1 & (int)uVar1 >> 0x1f;
}

