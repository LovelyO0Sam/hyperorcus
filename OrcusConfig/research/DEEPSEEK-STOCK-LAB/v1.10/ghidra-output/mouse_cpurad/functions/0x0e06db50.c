
undefined4 FUN_0e06db50(byte param_1,undefined1 *param_2)

{
  undefined4 *puVar1;
  undefined4 *puVar2;
  int iVar3;
  undefined4 uVar4;
  
  iVar3 = FUN_0e0804d4(DAT_0e06dbc8);
  if ((iVar3 == 0) || (iVar3 = FUN_0e0804d4(DAT_0e06dbcc), puVar1 = DAT_0e06dbd0, iVar3 == 0)) {
    return 0;
  }
  FUN_0e080496(7);
  FUN_0e0804da(DAT_0e06dbcc,0);
  *(byte *)*puVar1 = param_1 & 0x7f;
  puVar2 = DAT_0e06dbd4;
  iVar3 = FUN_0e06daa0(*puVar1,1,*DAT_0e06dbd4);
  if (iVar3 != 0) {
    *(undefined1 *)*puVar1 = 0;
    iVar3 = FUN_0e06daa0(*puVar1,1,*puVar2);
    if (iVar3 != 0) {
      uVar4 = 1;
      *param_2 = *(undefined1 *)*puVar2;
      goto LAB_0e06db98;
    }
  }
  uVar4 = 0;
LAB_0e06db98:
  FUN_0e08047e(7);
  FUN_0e0804da(DAT_0e06dbcc,1);
  return uVar4;
}

