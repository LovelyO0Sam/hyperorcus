
void FUN_0e0b1a80(void)

{
  int iVar1;
  int iVar2;
  undefined4 uVar3;
  undefined4 *puVar4;
  
  thunk_FUN_0e0b4a00();
  iVar2 = DAT_0e0b1adc;
  iVar1 = DAT_0e0b1ad8;
  *(undefined4 *)(DAT_0e0b1ad8 + 0x1c8) = 0x80000000;
  uVar3 = DAT_0e0b1ae0;
  *(undefined4 *)(iVar2 + 0x10c) = 0x80000000;
  puVar4 = DAT_0e0b1ae4;
  DAT_0e0b1ae4[0x142] = 1;
  *(undefined4 *)(iVar1 + 0x1cc) = uVar3;
  *(undefined4 *)(iVar2 + 0x108) = uVar3;
  uVar3 = DAT_0e0b1ae8;
  puVar4[0x142] = 2;
  puVar4[0x200] = 4;
  *puVar4 = 1;
  *(undefined4 *)(iVar2 + 0x30c) = uVar3;
  *(undefined4 *)(iVar1 + 0xc0) = uVar3;
  *(undefined4 *)(iVar1 + 0x8c) = uVar3;
  puVar4[0x142] = 4;
  puVar4[0x142] = 1;
  puVar4[0x142] = 2;
  puVar4[0x142] = 4;
  return;
}

