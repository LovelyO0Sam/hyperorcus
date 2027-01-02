
void FUN_0e08be3c(int param_1,undefined1 *param_2)

{
  undefined1 *puVar1;
  int iVar2;
  undefined1 uVar3;
  
  puVar1 = DAT_0e08be84;
  *param_2 = 1;
  uVar3 = *puVar1;
  param_2[1] = 0xda;
  param_2[2] = uVar3;
  if (param_1 == 0) {
    param_2[7] = 0xff;
    uVar3 = 3;
  }
  else {
    *param_2 = 2;
    iVar2 = DAT_0e08be88;
    *(undefined4 *)(param_2 + 3) = *(undefined4 *)(DAT_0e08be88 + 0x1c);
    *param_2 = 6;
    param_2[7] = (char)((ushort)*(undefined2 *)(iVar2 + 0x10) >> 8);
    param_2[8] = (char)*(undefined2 *)(iVar2 + 0x10);
    *param_2 = 8;
    param_2[9] = (char)((ushort)*(undefined2 *)(iVar2 + 0x12) >> 8);
    param_2[10] = (char)*(undefined2 *)(iVar2 + 0x12);
    uVar3 = 10;
  }
  *param_2 = uVar3;
  return;
}

