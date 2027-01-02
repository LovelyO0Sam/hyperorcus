
undefined4 FUN_23004b6c(byte param_1)

{
  byte bVar1;
  byte bVar2;
  byte *pbVar3;
  undefined4 *puVar4;
  int iVar5;
  
  puVar4 = DAT_23004c28;
  pbVar3 = DAT_23004c24;
  *DAT_23004c24 = param_1;
  iVar5 = DAT_23004c2c;
  *(undefined4 *)(DAT_23004c2c + 0x5c) = 1;
  if ((puVar4[0x148] == 0) && (0x55 < ((uint)*DAT_23004c30 - *(int *)(iVar5 + 0x55c)) - 10)) {
    *puVar4 = 1;
    puVar4[0x100] = puVar4[0x100] | 0x20000;
    puVar4[0x100] = puVar4[0x100] & 0xfffffffb;
    *(undefined4 *)(DAT_23004c34 + 0x508) = 8;
    *(undefined4 *)(iVar5 + 0x308) = 0x100000;
    iVar5 = DAT_23004c38;
    puVar4[0x3b4] = DAT_23004c38;
    bVar1 = *DAT_23004c3c;
    bVar2 = *pbVar3;
    *(undefined1 *)(iVar5 + -0x80) = 2;
    *(undefined1 *)(iVar5 + -0x7e) = 2;
    *(byte *)(iVar5 + -0x7d) = (bVar1 | bVar2) & 0x1f;
    *(char *)(iVar5 + -0x80) = *(char *)(iVar5 + -0x80) + '\x01';
    *DAT_23004c40 = 0;
    *(byte *)(iVar5 + -0x7f) = *DAT_23004c4c | *DAT_23004c48 << 1 | (byte)(*DAT_23004c44 << 2);
    thunk_FUN_0e0885fc(iVar5,(byte *)(iVar5 + -0x80),*(byte *)(iVar5 + -0x80) + 1);
    *(undefined1 *)(iVar5 + 0x40) = 4;
    *DAT_23004c50 = 1;
  }
  return 1;
}

