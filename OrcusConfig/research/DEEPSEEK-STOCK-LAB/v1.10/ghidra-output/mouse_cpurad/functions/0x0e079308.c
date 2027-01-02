
undefined4 FUN_0e079308(int param_1,undefined4 param_2,undefined4 *param_3)

{
  uint uVar1;
  undefined4 uVar2;
  undefined4 *puVar3;
  
  puVar3 = *(undefined4 **)(param_1 + 4);
  uVar1 = FUN_0e084508(puVar3);
  if ((int)uVar1 < 0) {
    uVar2 = 0xffffffea;
  }
  else {
    *param_3 = *puVar3;
    uVar2 = 0;
    *(ushort *)(param_3 + 1) = *(ushort *)(DAT_0e079334 + (uVar1 & 0xff) * 4) & 0x7fff;
  }
  return uVar2;
}

