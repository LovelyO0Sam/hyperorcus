
void FUN_0e06c814(void)

{
  char *pcVar1;
  char *pcVar2;
  uint *puVar3;
  char cVar4;
  uint uVar5;
  
  puVar3 = DAT_0e06c88c;
  pcVar1 = DAT_0e06c888;
  if (*DAT_0e06c888 != '\x05') {
    return;
  }
  uVar5 = *DAT_0e06c88c;
  *DAT_0e06c88c = uVar5 + 1;
  pcVar2 = DAT_0e06c890;
  if (uVar5 + 1 < (uint)*(ushort *)(pcVar1 + 2) << 1) {
    return;
  }
  *puVar3 = 0;
  cVar4 = *pcVar2;
  puVar3 = DAT_0e06c894;
  if (cVar4 == '\x04') {
    if (0x8c < 0xffff - *DAT_0e06c894) {
      uVar5 = *DAT_0e06c894 + 0x8c;
      goto LAB_0e06c85e;
    }
    cVar4 = '\x03';
    *DAT_0e06c894 = 0xffff;
  }
  else {
    if (cVar4 == '\x05') {
      if (*DAT_0e06c898 != 0) {
        uVar5 = *DAT_0e06c898 - 1;
        puVar3 = DAT_0e06c898;
        goto LAB_0e06c85e;
      }
      *DAT_0e06c894 = 1;
    }
    else {
      if (cVar4 != '\x03') {
        *pcVar2 = '\x05';
        return;
      }
      if (0x75 < *DAT_0e06c894) {
        uVar5 = *DAT_0e06c894 - 0x75;
LAB_0e06c85e:
        *puVar3 = uVar5;
        return;
      }
      *DAT_0e06c894 = 0;
    }
    cVar4 = '\x04';
  }
  *pcVar2 = cVar4;
  return;
}

