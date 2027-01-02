
undefined4 FUN_0e08d574(byte param_1)

{
  byte bVar1;
  byte bVar2;
  byte *pbVar3;
  undefined4 *puVar4;
  int iVar5;
  
  puVar4 = DAT_0e08d630;
  pbVar3 = DAT_0e08d62c;
  *DAT_0e08d62c = param_1;
  iVar5 = DAT_0e08d634;
  *(undefined4 *)(DAT_0e08d634 + 0x5c) = 1;
  if ((puVar4[0x148] == 0) && (0x55 < ((uint)*DAT_0e08d638 - *(int *)(iVar5 + 0x55c)) - 10)) {
    *puVar4 = 1;
    puVar4[0x100] = puVar4[0x100] | 0x20000;
    puVar4[0x100] = puVar4[0x100] & 0xfffffffb;
    *(undefined4 *)(DAT_0e08d63c + 0x508) = 8;
    *(undefined4 *)(iVar5 + 0x308) = 0x100000;
    iVar5 = DAT_0e08d640;
    puVar4[0x3b4] = DAT_0e08d640;
    bVar1 = *DAT_0e08d644;
    bVar2 = *pbVar3;
    *(undefined1 *)(iVar5 + -0x80) = 2;
    *(undefined1 *)(iVar5 + -0x7e) = 2;
    *(byte *)(iVar5 + -0x7d) = (bVar1 | bVar2) & 0x1f;
    *(char *)(iVar5 + -0x80) = *(char *)(iVar5 + -0x80) + '\x01';
    *DAT_0e08d648 = 0;
    *(byte *)(iVar5 + -0x7f) = *DAT_0e08d654 | *DAT_0e08d650 << 1 | (byte)(*DAT_0e08d64c << 2);
    thunk_FUN_0e088668(iVar5,(byte *)(iVar5 + -0x80),*(byte *)(iVar5 + -0x80) + 1);
    *(undefined1 *)(iVar5 + 0x40) = 4;
    *DAT_0e08d658 = 1;
  }
  return 1;
}

