
undefined1 FUN_0e06f0ac(uint param_1,uint param_2)

{
  char *pcVar1;
  int iVar2;
  
  iVar2 = 0;
  pcVar1 = DAT_0e06f0dc;
  while (((*pcVar1 != '\x01' || ((byte)pcVar1[1] != param_1)) || ((byte)pcVar1[2] != param_2))) {
    iVar2 = iVar2 + 1;
    FUN_0e06e704();
    pcVar1 = pcVar1 + 0x1a;
    if (iVar2 == 0x1e) {
      return 0;
    }
  }
  return 1;
}

