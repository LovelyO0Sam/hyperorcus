
undefined4 FUN_0e0b9bf8(int param_1,undefined4 param_2,byte *param_3)

{
  byte bVar1;
  int iVar2;
  undefined4 uVar3;
  undefined8 uVar4;
  
  bVar1 = *(byte *)(param_1 + 4);
  uVar4 = FUN_0e0b9564((uint)bVar1);
  if ((int)uVar4 == 0) {
    uVar3 = DAT_0e0b9c30;
  }
  else {
    iVar2 = FUN_0e0b9430((int)((ulonglong)uVar4 >> 0x20));
    uVar3 = DAT_0e0b9c2c;
    *param_3 = (byte)((ushort)*(undefined2 *)(DAT_0e0b9c28 + ((uint)bVar1 * 0x58 + iVar2 + 8) * 2)
                     >> 0xd);
  }
  return uVar3;
}

