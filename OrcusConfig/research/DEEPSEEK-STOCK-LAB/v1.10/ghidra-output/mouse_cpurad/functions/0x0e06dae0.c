
bool FUN_0e06dae0(byte param_1,undefined1 param_2,undefined4 param_3,undefined4 param_4)

{
  int *piVar1;
  undefined4 *puVar2;
  int iVar3;
  bool bVar4;
  
  iVar3 = FUN_0e0804d4(DAT_0e06db40);
  if ((iVar3 == 0) || (iVar3 = FUN_0e0804d4(DAT_0e06db44), iVar3 == 0)) {
    bVar4 = false;
  }
  else {
    FUN_0e0804da(DAT_0e06db44,0);
    FUN_0e080496(7);
    puVar2 = DAT_0e06db4c;
    piVar1 = DAT_0e06db48;
    *(byte *)*DAT_0e06db48 = param_1 | 0x80;
    *(undefined1 *)(*piVar1 + 1) = param_2;
    iVar3 = FUN_0e06daa0(*piVar1,2,*puVar2,2,param_4);
    bVar4 = iVar3 != 0;
    FUN_0e08047e(7,1);
    FUN_0e0804da(DAT_0e06db44);
  }
  return bVar4;
}

