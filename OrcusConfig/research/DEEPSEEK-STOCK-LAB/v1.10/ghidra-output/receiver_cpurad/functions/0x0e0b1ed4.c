
char FUN_0e0b1ed4(void)

{
  char cVar1;
  int iVar2;
  int extraout_r3;
  
  iVar2 = FUN_0e0b17a8(DAT_0e0b1eec);
  if (iVar2 == 0) {
    cVar1 = '\x03';
  }
  else {
    cVar1 = *(char *)(extraout_r3 + 4) + '\a';
  }
  return cVar1;
}

