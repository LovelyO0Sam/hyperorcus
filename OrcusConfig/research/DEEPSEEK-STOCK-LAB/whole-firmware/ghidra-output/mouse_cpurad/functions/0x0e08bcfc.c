
undefined4 FUN_0e08bcfc(void)

{
  char *pcVar1;
  undefined1 *puVar2;
  undefined4 extraout_r1;
  undefined4 uVar3;
  
  pcVar1 = DAT_0e08bd38;
  if (*DAT_0e08bd38 == '\0') {
    uVar3 = 3;
  }
  else {
    FUN_0e08bc6c();
    uVar3 = DAT_0e08bd40;
    *DAT_0e08bd3c = 0;
    puVar2 = DAT_0e08bd44;
    pcVar1[2] = '\0';
    *puVar2 = 0;
    pcVar1[3] = '\x01';
    pcVar1[4] = '\0';
    pcVar1[0x186] = '\0';
    pcVar1[1] = '\0';
    FUN_0e08892e(uVar3);
    FUN_0e08892e(DAT_0e08bd48,1);
    uVar3 = extraout_r1;
  }
  return uVar3;
}

