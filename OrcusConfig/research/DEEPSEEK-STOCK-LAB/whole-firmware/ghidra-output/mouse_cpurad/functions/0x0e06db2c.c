
undefined4 FUN_0e06db2c(byte param_1,undefined1 *param_2)

{
  undefined4 *puVar1;
  undefined4 *puVar2;
  int iVar3;
  undefined4 uVar4;
  
  iVar3 = FUN_0e080468(DAT_0e06dba4);
  if ((iVar3 == 0) || (iVar3 = FUN_0e080468(DAT_0e06dba8), puVar1 = DAT_0e06dbac, iVar3 == 0)) {
    return 0;
  }
  FUN_0e08042a(7);
  FUN_0e08046e(DAT_0e06dba8,0);
  *(byte *)*puVar1 = param_1 & 0x7f;
  puVar2 = DAT_0e06dbb0;
  iVar3 = FUN_0e06da7c(*puVar1,1,*DAT_0e06dbb0);
  if (iVar3 != 0) {
    *(undefined1 *)*puVar1 = 0;
    iVar3 = FUN_0e06da7c(*puVar1,1,*puVar2);
    if (iVar3 != 0) {
      uVar4 = 1;
      *param_2 = *(undefined1 *)*puVar2;
      goto LAB_0e06db74;
    }
  }
  uVar4 = 0;
LAB_0e06db74:
  FUN_0e080412(7);
  FUN_0e08046e(DAT_0e06dba8,1);
  return uVar4;
}

