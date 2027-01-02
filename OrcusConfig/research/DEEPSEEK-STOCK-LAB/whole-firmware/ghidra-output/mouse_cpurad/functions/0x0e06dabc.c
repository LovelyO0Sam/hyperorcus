
bool FUN_0e06dabc(byte param_1,undefined1 param_2,undefined4 param_3,undefined4 param_4)

{
  int *piVar1;
  undefined4 *puVar2;
  int iVar3;
  bool bVar4;
  
  iVar3 = FUN_0e080468(DAT_0e06db1c);
  if ((iVar3 == 0) || (iVar3 = FUN_0e080468(DAT_0e06db20), iVar3 == 0)) {
    bVar4 = false;
  }
  else {
    FUN_0e08046e(DAT_0e06db20,0);
    FUN_0e08042a(7);
    puVar2 = DAT_0e06db28;
    piVar1 = DAT_0e06db24;
    *(byte *)*DAT_0e06db24 = param_1 | 0x80;
    *(undefined1 *)(*piVar1 + 1) = param_2;
    iVar3 = FUN_0e06da7c(*piVar1,2,*puVar2,2,param_4);
    bVar4 = iVar3 != 0;
    FUN_0e080412(7,1);
    FUN_0e08046e(DAT_0e06db20);
  }
  return bVar4;
}

