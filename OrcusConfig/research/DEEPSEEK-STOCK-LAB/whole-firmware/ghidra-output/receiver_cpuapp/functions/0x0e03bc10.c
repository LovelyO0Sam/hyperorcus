
undefined1 * FUN_0e03bc10(void)

{
  char cVar1;
  int iVar2;
  char *pcVar3;
  undefined1 uStack00000000;
  
  iVar2 = *DAT_0e03bc70;
  if (*(int *)(iVar2 + 0x168) == 0) {
    if (*(int *)(iVar2 + 0x14c) == 0) goto LAB_0e03bc4a;
    *(undefined4 *)(iVar2 + 0x14c) = 0;
    FUN_0e042ec0(DAT_0e03bc78);
    cVar1 = '\x01';
    pcVar3 = DAT_0e03bc7c;
  }
  else {
    cVar1 = '\0';
    *(undefined4 *)(iVar2 + 0x168) = 0;
    pcVar3 = DAT_0e03bc74;
    if (*DAT_0e03bc74 == '\0') {
      FUN_0e040c34(DAT_0e03bc78,0,0xb71b,0,0,0);
      goto LAB_0e03bc4a;
    }
  }
  *pcVar3 = cVar1;
LAB_0e03bc4a:
  FUN_0e03ca7c();
  return &uStack00000000;
}

