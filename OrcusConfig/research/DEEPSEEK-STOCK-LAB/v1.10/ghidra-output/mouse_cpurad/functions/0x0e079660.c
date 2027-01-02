
undefined4 FUN_0e079660(undefined4 param_1)

{
  char *pcVar1;
  int iVar2;
  int iVar3;
  undefined1 local_11;
  
  pcVar1 = DAT_0e0796a4;
  iVar3 = 3;
  while( true ) {
    iVar2 = FUN_0e07cfc4(0,&local_11,1);
    if (iVar2 != 0) {
      *pcVar1 = '\x01';
      return param_1;
    }
    if (*pcVar1 == '\0') break;
    iVar3 = iVar3 + -1;
    if (iVar3 == 0) {
      *pcVar1 = '\0';
      return param_1;
    }
    iVar2 = FUN_0e085a4c();
    if (iVar2 == 0) {
      FUN_0e07e2f8(0x3f,0);
    }
  }
  return param_1;
}

