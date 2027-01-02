
char FUN_0e06bf84(uint param_1,int param_2,undefined4 param_3,undefined4 param_4)

{
  char *pcVar1;
  int iVar2;
  int iVar3;
  char cVar4;
  
  if ((*DAT_0e06bfe8 == param_1) &&
     (cVar4 = *(char *)((uint)*(byte *)(DAT_0e06bfec + 4) * 0xe9 + DAT_0e06bfec + 0xf),
     cVar4 != '\0')) {
    iVar3 = FUN_0e06fff0();
    iVar2 = DAT_0e06bff4;
    pcVar1 = DAT_0e06bff0;
    if ((iVar3 == 1) && (param_2 == 1)) {
      if (*DAT_0e06bff0 == '\0') {
        DAT_0e06bff0[1] = '\x04';
        *pcVar1 = '\x01';
        FUN_0e07dba0(iVar2 + -0xb0,iVar2,DAT_0e06bff8,0,param_4);
      }
      else {
        cVar4 = '\0';
      }
      FUN_0e06d69c();
      return cVar4;
    }
  }
  else if (*DAT_0e06bff0 != '\0') {
    *DAT_0e06bff0 = '\0';
    FUN_0e06bf68();
  }
  return '\0';
}

