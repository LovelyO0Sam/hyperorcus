
undefined1 * FUN_0e03c0a0(void)

{
  char cVar1;
  char *pcVar2;
  undefined1 *puVar3;
  char cVar4;
  bool bVar5;
  undefined1 uStack00000000;
  
  if (*(int *)(DAT_0e03c108 + 0x108) != 0) {
    *(undefined4 *)(DAT_0e03c108 + 0x108) = 0;
    *DAT_0e03c10c = 0;
    FUN_0e03fb6c(DAT_0e03c110);
    puVar3 = DAT_0e03c120;
    pcVar2 = DAT_0e03c118;
    if (*DAT_0e03c114 == '\x01') {
      cVar1 = *DAT_0e03c11c;
      cVar4 = *DAT_0e03c118 + '\x01';
      *DAT_0e03c120 = 0;
      *pcVar2 = cVar4;
      if ((cVar1 == '\x01') || (*DAT_0e03c124 == -6)) {
        bVar5 = cVar4 == '\x10';
      }
      else {
        if (cVar1 != '\x04') goto LAB_0e03c0f4;
        bVar5 = cVar4 == '\r';
      }
      if (bVar5) {
        *pcVar2 = '\0';
        *puVar3 = 1;
      }
    }
  }
LAB_0e03c0f4:
  FUN_0e03ca7c();
  return &uStack00000000;
}

