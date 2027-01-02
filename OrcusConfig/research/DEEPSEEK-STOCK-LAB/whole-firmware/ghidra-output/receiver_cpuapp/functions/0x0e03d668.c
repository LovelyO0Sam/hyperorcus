
undefined4 FUN_0e03d668(undefined4 param_1)

{
  char *pcVar1;
  int iVar2;
  int iVar3;
  undefined1 local_11;
  
  pcVar1 = DAT_0e03d6ac;
  iVar3 = 3;
  while( true ) {
    iVar2 = FUN_0e03f57c(0,&local_11,1);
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
    iVar2 = FUN_0e042c52();
    if (iVar2 == 0) {
      FUN_0e040598(0x3f,0);
    }
  }
  return param_1;
}

