
void FUN_0e08ca4c(void)

{
  char *pcVar1;
  int iVar2;
  char cVar3;
  
  pcVar1 = DAT_0e08ca6c;
  if (*DAT_0e08ca6c == '\0') {
    cVar3 = '\x03';
    do {
      iVar2 = FUN_0e08d790(cVar3);
      if (iVar2 != 0) {
        *pcVar1 = cVar3;
        return;
      }
      cVar3 = cVar3 + '\x01';
    } while (cVar3 != '\a');
  }
  return;
}

