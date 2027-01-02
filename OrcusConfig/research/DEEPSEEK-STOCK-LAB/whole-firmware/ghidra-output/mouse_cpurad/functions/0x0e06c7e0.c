
void FUN_0e06c7e0(void)

{
  char *pcVar1;
  char *pcVar2;
  uint *puVar3;
  char cVar4;
  uint uVar5;
  
  puVar3 = DAT_0e06c858;
  pcVar1 = DAT_0e06c854;
  if (*DAT_0e06c854 != '\x05') {
    return;
  }
  uVar5 = *DAT_0e06c858;
  *DAT_0e06c858 = uVar5 + 1;
  pcVar2 = DAT_0e06c85c;
  if (uVar5 + 1 < (uint)*(ushort *)(pcVar1 + 2) << 1) {
    return;
  }
  *puVar3 = 0;
  cVar4 = *pcVar2;
  puVar3 = DAT_0e06c860;
  if (cVar4 == '\x04') {
    if (0x8c < 0xffff - *DAT_0e06c860) {
      uVar5 = *DAT_0e06c860 + 0x8c;
      goto LAB_0e06c82a;
    }
    cVar4 = '\x03';
    *DAT_0e06c860 = 0xffff;
  }
  else {
    if (cVar4 == '\x05') {
      if (*DAT_0e06c864 != 0) {
        uVar5 = *DAT_0e06c864 - 1;
        puVar3 = DAT_0e06c864;
        goto LAB_0e06c82a;
      }
      *DAT_0e06c860 = 1;
    }
    else {
      if (cVar4 != '\x03') {
        *pcVar2 = '\x05';
        return;
      }
      if (0x75 < *DAT_0e06c860) {
        uVar5 = *DAT_0e06c860 - 0x75;
LAB_0e06c82a:
        *puVar3 = uVar5;
        return;
      }
      *DAT_0e06c860 = 0;
    }
    cVar4 = '\x04';
  }
  *pcVar2 = cVar4;
  return;
}

