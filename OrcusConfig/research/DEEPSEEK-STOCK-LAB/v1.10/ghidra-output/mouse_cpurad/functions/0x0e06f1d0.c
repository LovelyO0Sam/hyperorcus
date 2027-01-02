
undefined1 FUN_0e06f1d0(uint param_1,uint param_2)

{
  char *pcVar1;
  char *pcVar2;
  int iVar3;
  
  pcVar1 = DAT_0e06f214;
  iVar3 = 0;
  pcVar2 = DAT_0e06f214;
  while (((*pcVar2 != '\x01' || ((byte)pcVar2[1] != param_1)) || ((byte)pcVar2[2] != param_2))) {
    iVar3 = iVar3 + 1;
    FUN_0e06e704();
    pcVar2 = pcVar2 + 0x1a;
    if (iVar3 == 0x1e) {
      return 0;
    }
  }
  pcVar1[iVar3 * 0x1a + 2] = '\x01';
  pcVar1[iVar3 * 0x1a + 3] = '\0';
  return 1;
}

