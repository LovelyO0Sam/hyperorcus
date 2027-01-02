
void FUN_230033fc(void)

{
  ushort uVar1;
  char *pcVar2;
  int iVar3;
  undefined1 *puVar4;
  char *pcVar5;
  char cVar6;
  undefined4 uVar7;
  
  puVar4 = DAT_230034b8;
  iVar3 = DAT_230034b4;
  pcVar2 = DAT_230034b0;
  if (*DAT_230034ac == '\0') {
    return;
  }
  if (*DAT_230034b0 == '\x03') {
    *(undefined4 *)(DAT_230034b4 + 0x40) = 1;
    *DAT_230034bc = *puVar4;
    *puVar4 = (char)*(undefined4 *)(iVar3 + 0x540);
  }
  pcVar5 = DAT_230034c0;
  if (*DAT_230034c0 == '\0') {
    return;
  }
  uVar1 = *DAT_230034c4;
  *DAT_230034c4 = uVar1 + 1;
  iVar3 = DAT_230034b4;
  if ((ushort)(uVar1 + 1) < 0x41) {
    return;
  }
  if (*pcVar2 == '\x01') {
    *(undefined4 *)(DAT_230034b4 + 0xc) = 1;
    cVar6 = '\x02';
LAB_23003448:
    *pcVar2 = cVar6;
  }
  else {
    if (*pcVar2 != '\x02') {
      return;
    }
    *(undefined4 *)(DAT_230034b4 + 0x40) = 1;
    if ((*(uint *)(iVar3 + 0x540) < 0x7b) || (0x7f < *(uint *)(iVar3 + 0x540))) {
      if ((*(uint *)(iVar3 + 0x540) < 0x3e6) || (0x3ea < *(uint *)(iVar3 + 0x540))) {
        cVar6 = '\x01';
        goto LAB_23003448;
      }
      uVar7 = 1000;
      *(undefined4 *)(iVar3 + 0xc) = 1;
    }
    else {
      uVar7 = 0xfa;
      *(undefined4 *)(iVar3 + 0xc) = 1;
    }
    *(undefined4 *)(iVar3 + 0x54c) = uVar7;
    *(undefined4 *)(iVar3 + 0x200) = 8;
    *pcVar2 = '\x03';
    *pcVar5 = '\0';
    *DAT_230034c8 = 1;
  }
  return;
}

