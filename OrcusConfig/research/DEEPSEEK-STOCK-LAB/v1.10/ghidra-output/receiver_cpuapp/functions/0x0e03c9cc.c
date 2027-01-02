
undefined4 FUN_0e03c9cc(uint param_1,undefined4 *param_2)

{
  undefined4 uVar1;
  int iVar2;
  byte *pbVar3;
  
  if ((byte *)*DAT_0e03ca10 == (byte *)0x0) {
    uVar1 = 0xfffffff3;
  }
  else {
    pbVar3 = (byte *)*DAT_0e03ca10;
    for (iVar2 = 0; iVar2 < *DAT_0e03ca14; iVar2 = iVar2 + 1) {
      if (*pbVar3 == param_1) {
        iVar2 = FUN_0e042a66(*(undefined4 *)(pbVar3 + 0xc));
        if (iVar2 == 0) {
          return 0xffffffed;
        }
        *param_2 = pbVar3;
        return 0;
      }
      pbVar3 = pbVar3 + 0x10;
    }
    uVar1 = 0xfffffffe;
  }
  return uVar1;
}

