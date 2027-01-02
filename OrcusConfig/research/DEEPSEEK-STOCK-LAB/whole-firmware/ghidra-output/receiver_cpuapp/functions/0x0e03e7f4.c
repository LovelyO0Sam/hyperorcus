
undefined4 FUN_0e03e7f4(undefined4 param_1,undefined4 param_2,byte *param_3)

{
  int iVar1;
  undefined4 uVar2;
  undefined8 uVar3;
  
  uVar3 = FUN_0e03e3a0(param_2);
  if ((int)uVar3 == 0) {
    uVar2 = DAT_0e03e824;
  }
  else {
    iVar1 = FUN_0e03e31c((int)((ulonglong)uVar3 >> 0x20));
    uVar2 = DAT_0e03e820;
    *param_3 = (byte)((ushort)*(undefined2 *)(DAT_0e03e81c + (iVar1 + 8) * 2) >> 0xd);
  }
  return uVar2;
}

