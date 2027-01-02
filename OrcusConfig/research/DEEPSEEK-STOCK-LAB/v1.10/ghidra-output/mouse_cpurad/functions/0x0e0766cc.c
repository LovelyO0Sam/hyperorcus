
undefined4 FUN_0e0766cc(void)

{
  char *pcVar1;
  char cVar2;
  int iVar3;
  
  cVar2 = FUN_0e07ce50(0xffffffff,0xffffffff);
  if ((cVar2 == '\0') && (iVar3 = FUN_0e07cb58(DAT_0e076704), pcVar1 = DAT_0e076708, iVar3 == 0)) {
    FUN_0e08596a(DAT_0e07670c,DAT_0e076710);
    if (*pcVar1 == '\x01') {
      FUN_0e076680();
    }
    *pcVar1 = '\x02';
  }
  return 0xfffffffb;
}

