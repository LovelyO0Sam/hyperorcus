
undefined4 FUN_230033e4(void)

{
  char *pcVar1;
  undefined1 *puVar2;
  undefined4 extraout_r1;
  undefined4 uVar3;
  
  pcVar1 = DAT_23003420;
  if (*DAT_23003420 == '\0') {
    uVar3 = 3;
  }
  else {
    FUN_23003354();
    uVar3 = DAT_23003428;
    *DAT_23003424 = 0;
    puVar2 = DAT_2300342c;
    pcVar1[2] = '\0';
    *puVar2 = 0;
    pcVar1[3] = '\x01';
    pcVar1[4] = '\0';
    pcVar1[0x186] = '\0';
    pcVar1[1] = '\0';
    func_0x23000016(uVar3);
    func_0x23000016(DAT_23003430,1);
    uVar3 = extraout_r1;
  }
  return uVar3;
}

