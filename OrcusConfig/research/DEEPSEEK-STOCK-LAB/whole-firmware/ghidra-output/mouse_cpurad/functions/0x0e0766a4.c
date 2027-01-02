
undefined4 FUN_0e0766a4(void)

{
  char *pcVar1;
  char cVar2;
  int iVar3;
  
  cVar2 = FUN_0e07ce18(0xffffffff,0xffffffff);
  if ((cVar2 == '\0') && (iVar3 = FUN_0e07cb20(DAT_0e0766dc), pcVar1 = DAT_0e0766e0, iVar3 == 0)) {
    FUN_0e0858fe(DAT_0e0766e4,DAT_0e0766e8);
    if (*pcVar1 == '\x01') {
      FUN_0e076658();
    }
    *pcVar1 = '\x02';
  }
  return 0xfffffffb;
}

