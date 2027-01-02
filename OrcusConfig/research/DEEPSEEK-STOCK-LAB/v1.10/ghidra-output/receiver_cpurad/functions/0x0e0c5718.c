
void FUN_0e0c5718(void)

{
  ushort uVar1;
  char *pcVar2;
  int iVar3;
  undefined1 *puVar4;
  char *pcVar5;
  char cVar6;
  undefined4 uVar7;
  
  puVar4 = DAT_0e0c57d4;
  iVar3 = DAT_0e0c57d0;
  pcVar2 = DAT_0e0c57cc;
  if (*DAT_0e0c57c8 == '\0') {
    return;
  }
  if (*DAT_0e0c57cc == '\x03') {
    *(undefined4 *)(DAT_0e0c57d0 + 0x40) = 1;
    *DAT_0e0c57d8 = *puVar4;
    *puVar4 = (char)*(undefined4 *)(iVar3 + 0x540);
  }
  pcVar5 = DAT_0e0c57dc;
  if (*DAT_0e0c57dc == '\0') {
    return;
  }
  uVar1 = *DAT_0e0c57e0;
  *DAT_0e0c57e0 = uVar1 + 1;
  iVar3 = DAT_0e0c57d0;
  if ((ushort)(uVar1 + 1) < 0x41) {
    return;
  }
  if (*pcVar2 == '\x01') {
    *(undefined4 *)(DAT_0e0c57d0 + 0xc) = 1;
    cVar6 = '\x02';
LAB_0e0c5764:
    *pcVar2 = cVar6;
  }
  else {
    if (*pcVar2 != '\x02') {
      return;
    }
    *(undefined4 *)(DAT_0e0c57d0 + 0x40) = 1;
    if ((*(uint *)(iVar3 + 0x540) < 0x7b) || (0x7f < *(uint *)(iVar3 + 0x540))) {
      if ((*(uint *)(iVar3 + 0x540) < 0x3e6) || (0x3ea < *(uint *)(iVar3 + 0x540))) {
        cVar6 = '\x01';
        goto LAB_0e0c5764;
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
    *DAT_0e0c57e4 = 1;
  }
  return;
}

