
uint FUN_0e03dfd0(int param_1)

{
  uint uVar1;
  undefined1 *puVar2;
  undefined1 *puVar3;
  
  puVar2 = *(undefined1 **)(param_1 + 0x10);
  puVar3 = *(undefined1 **)(param_1 + 4);
  if (*DAT_0e03e000 != '\0') {
    FUN_0e03df50();
  }
  if (puVar2[1] == '\0') {
    *puVar2 = 1;
    uVar1 = 0;
  }
  else {
    uVar1 = FUN_0e03df00(*puVar3,1);
  }
  FUN_0e03df38();
  return uVar1 & (int)uVar1 >> 0x1f;
}

